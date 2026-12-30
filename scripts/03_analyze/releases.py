import os
import json
import pandas as pd
import re

import sys
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

INPUT_PR_PARQUET = os.path.join(ROOT_DIR, "data", "raw", "github_pr_metadata.parquet")
OUTPUT_JSON = os.path.join(ROOT_DIR, "output", "tracker", "releases.json")
CACHE_FILE = os.path.join(ROOT_DIR, "data", "raw", "pr_summaries_cache.json")
HIGHLIGHTS_CACHE_FILE = os.path.join(ROOT_DIR, "data", "raw", "release_highlights_cache.json")
BITCOIN_SRC_DIR = os.path.join(ROOT_DIR, "data", "sources", "bitcoin")

def parse_version(v_str):
    matches = re.findall(r'\d+', str(v_str))
    if not matches:
        return (0, 0, 0)
    ints = [int(m) for m in matches]
    while len(ints) < 3:
        ints.append(0)
    return tuple(ints[:3])

def load_cache(path):
    if os.path.exists(path):
        with open(path, 'r') as f:
            try:
                return json.load(f)
            except:
                return {}
    return {}

import subprocess

FINAL_TAG_RE = re.compile(r'v(\d+(?:\.\d+)+)')  # v32.1, v0.19.0.1; not v32.1rc1, v22-final, v0.3.20.2_closest

def load_release_tags(repo_path):
    """version -> UTC date of its final release tag, read from the local bitcoin/bitcoin clone.

    Tags are the only complete record of what shipped: point releases are cut on release branches,
    and their notes reach master late or not at all.
    """
    result = subprocess.run(
        ['git', 'for-each-ref', '--format=%(refname:strip=2) %(creatordate:iso-strict)', 'refs/tags/v*'],
        cwd=repo_path, capture_output=True, text=True, check=True
    )
    tags = {}
    for line in result.stdout.splitlines():
        name, _, date = line.partition(' ')
        match = FINAL_TAG_RE.fullmatch(name)
        if match and date:
            tags[match.group(1)] = pd.to_datetime(date, utc=True)
    return tags

def count_prs_in_notes(repo_path, version):
    """PRs listed in a release's notes: the archived copy on master, else the copy at the tag."""
    path = os.path.join(repo_path, "doc", "release-notes", f"release-notes-{version}.md")
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
    else:
        content = subprocess.run(
            ['git', 'show', f'v{version}:doc/release-notes.md'],
            cwd=repo_path, capture_output=True, text=True, encoding='utf-8', errors='replace'
        ).stdout
    return len(re.findall(r'^-\s+#\d+', content, re.MULTILINE))

def is_high_signal(labels_str, is_recent, review_count=0):
    labels = str(labels_str).lower() if pd.notna(labels_str) else ""
    
    tier_1 = ['consensus', 'validation', 'cryptography', 'p2p', 'wallet', 'mempool', 'policy']
    tier_3 = ['test', 'doc', 'refactor', 'build', 'ci']
    
    if not is_recent:
        # Tier 2 (old): strict "super super high signal"
        return any(keep in labels for keep in ['consensus', 'cryptography', 'p2p'])
        
    # Check Tier 1 (Threshold 0)
    if any(keep in labels for keep in tier_1):
        return True
        
    # Check Tier 3 (Typically dropped, Threshold 50)
    if any(drop in labels for drop in tier_3):
        return review_count >= 50
        
    # Check Tier 2 (Everything else, e.g. 'rpc', 'gui', or no labels, Threshold 25)
    return review_count >= 25

def process_releases():
    if not os.path.exists(INPUT_PR_PARQUET):
        print(f"{INPUT_PR_PARQUET} does not exist. Run github_metadata.py first.")
        return

    release_tags = load_release_tags(BITCOIN_SRC_DIR)
    if not release_tags:
        sys.exit(f"❌ No release tags in {BITCOIN_SRC_DIR}. Run: git -C {BITCOIN_SRC_DIR} fetch --tags origin")

    df = pd.read_parquet(INPUT_PR_PARQUET)
    
    # Calculate milestone progress using all PRs (open and closed) before filtering
    df_all = df[df['repository_name'] == 'bitcoin/bitcoin'].copy()
    milestone_stats = {}
    for ms, group in df_all.groupby('milestone'):
        if pd.isna(ms): continue
        open_count = len(group[group['merged_at'].isna() & group['closed_at'].isna()])
        closed_count = len(group[group['merged_at'].notna() | group['closed_at'].notna()])
        milestone_stats[ms] = {
            "open_prs": open_count,
            "closed_prs": closed_count
        }
        
    df = df[(df['repository_name'] == 'bitcoin/bitcoin') & (df['merged_at'].notna())].copy()
    
    # NEW STEP: Load review counts
    events_path = os.path.join(ROOT_DIR, "data", "raw", "github_review_events.parquet")
    if os.path.exists(events_path):
        df_rev = pd.read_parquet(events_path)
        review_counts = df_rev.groupby('pr_number').size().to_dict()
        df['review_count'] = df['pr_number'].map(review_counts).fillna(0)
    else:
        df['review_count'] = 0
    
    # NEW STEP: Override milestones from official release notes
    pr_to_milestone = {}
    release_notes_dir = os.path.join(BITCOIN_SRC_DIR, "doc", "release-notes")
    if os.path.exists(release_notes_dir):
        for filename in os.listdir(release_notes_dir):
            if filename.startswith("release-notes-") and filename.endswith(".md"):
                version = filename[len("release-notes-"):-3]
                filepath = os.path.join(release_notes_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        pr_nums = re.findall(r'^-\s+#(\d+)', content, re.MULTILINE)
                        for pr_num in pr_nums:
                            pr_to_milestone[int(pr_num)] = version
                except Exception as e:
                    pass
                    
    def override_milestone(row):
        pr_id = row['pr_number']
        if pd.notna(pr_id) and int(pr_id) in pr_to_milestone:
            return pr_to_milestone[int(pr_id)]
        return row['milestone']
        
    df['milestone'] = df.apply(override_milestone, axis=1)

    # 1. Compute Release Cutoff Dates from explicitly tagged PRs
    tagged_df = df[df['milestone'].notna()]
    cutoff_dates = {}
    for ms, group in tagged_df.groupby('milestone'):
        max_date = pd.to_datetime(group['merged_at'], utc=True).max()
        cutoff_dates[ms] = max_date
        
    # Sort cutoffs by version
    def is_major_release(ms):
        pv = parse_version(ms)
        if pv[0] >= 22:
            return pv[1] == 0 and pv[2] == 0
        else:
            return pv[2] == 0

    sorted_cutoffs = sorted([(ms, date) for ms, date in cutoff_dates.items() if pd.notna(date) and is_major_release(ms)], key=lambda x: parse_version(x[0]))
    
    def infer_milestone_only(row):
        if pd.notna(row['milestone']):
            return row['milestone']
            
        # For untagged, find the earliest milestone whose cutoff is AFTER the merge date
        merged = pd.to_datetime(row['merged_at'], utc=True)
        if pd.isna(merged):
            return None
            
        inferred_ms = None
        for ms, cutoff in sorted_cutoffs:
            if merged <= cutoff:
                inferred_ms = ms
                break
        
        # If merged after the latest known cutoff, assign to the "next" / latest milestone
        if not inferred_ms and sorted_cutoffs:
            inferred_ms = sorted_cutoffs[-1][0]
                
        return inferred_ms

    df['inferred_milestone'] = df.apply(infer_milestone_only, axis=1)
    df = df[df['inferred_milestone'].notna()]
    
    # Calculate total PRs for the milestone BEFORE applying high-signal filter
    total_prs_per_milestone = df.groupby('inferred_milestone').size().to_dict()

    def filter_high_signal(row):
        inferred_ms = row['inferred_milestone']
        ms_version = parse_version(inferred_ms)
        is_recent = ms_version >= (24, 0, 0)
        rc = row.get('review_count', 0)
        if not is_high_signal(row['labels'], is_recent, rc):
            return None
        return inferred_ms

    df['milestone'] = df.apply(filter_high_signal, axis=1)
    df = df[df['milestone'].notna()]
    
    pr_cache = load_cache(CACHE_FILE)
    highlights_cache = load_cache(HIGHLIGHTS_CACHE_FILE)
    
    # Load identities to map author to UUID and real name
    github_to_uuid = {}
    github_to_name = {}
    identities_path = os.path.join(ROOT_DIR, "metadata", "identities.json")
    if os.path.exists(identities_path):
        with open(identities_path, "r", encoding="utf-8") as f:
            identities_data = json.load(f).get('identities', [])
            for identity in identities_data:
                gh_logins = identity.get('platforms', {}).get('github')
                display_name = identity.get('display_name')
                if gh_logins:
                    if isinstance(gh_logins, list):
                        for login in gh_logins:
                            github_to_uuid[login.lower()] = identity['uuid']
                            if display_name: github_to_name[login.lower()] = display_name
                    else:
                        github_to_uuid[gh_logins.lower()] = identity['uuid']
                        if display_name: github_to_name[gh_logins.lower()] = display_name
                        
    # Load expertise domains for canonical mapping
    expertise_domains = {}
    domains_path = os.path.join(ROOT_DIR, "metadata", "expertise_domains.json")
    if os.path.exists(domains_path):
        with open(domains_path, "r", encoding="utf-8") as f:
            domains_data = json.load(f).get('domains', [])
            for d in domains_data:
                expertise_domains[d['id']] = d['name']
                
    def map_label_to_domain(label):
        label_lower = label.lower()
        if 'consensus' in label_lower or 'validation' in label_lower:
            return expertise_domains.get('Consensus', 'Consensus')
        if 'p2p' in label_lower or 'network' in label_lower:
            return expertise_domains.get('Network', 'P2P Network')
        if 'wallet' in label_lower:
            return expertise_domains.get('Wallet', 'Wallet & Keys')
        if 'tx fees and policy' in label_lower or 'mempool' in label_lower or 'policy' in label_lower:
            return expertise_domains.get('Mempool', 'Mempool & Fees')
        if any(x in label_lower for x in ['rpc', 'rest', 'zmq', 'refactoring', 'utils', 'log', 'libs', 'build system', 'tests', 'ci failed', 'docs', 'windows']):
            return expertise_domains.get('Infrastructure', 'Core Infrastructure')
        if 'script' in label_lower or 'covenant' in label_lower:
            return expertise_domains.get('Script', 'Script & Covenants')
        if 'crypto' in label_lower:
            return expertise_domains.get('Cryptography', 'Cryptography')
        if 'gui' in label_lower:
            return expertise_domains.get('Infrastructure', 'Core Infrastructure')
            
        return expertise_domains.get('Ecosystem', 'Ecosystem')

    releases_data = []
    groups = dict(list(df.groupby('milestone')))

    # A tagged release belongs in the list even when none of its PRs are high-signal (most point
    # releases are backports). Start at the oldest release the PR data covers.
    oldest = min((parse_version(ms) for ms in groups if ms in release_tags), default=None)
    if oldest:
        for version in release_tags:
            if version not in groups and parse_version(version) >= oldest:
                groups[version] = df.iloc[0:0]
    
    for milestone, group in groups.items():
        merged_dates = group['merged_at'].dropna()
        prs_in_notes = 0
        
        if milestone in release_tags:
            status = "released"
            last_active_date = release_tags[milestone].strftime("%b %d, %Y")
            prs_in_notes = count_prs_in_notes(BITCOIN_SRC_DIR, milestone)
        else:
            status = "upcoming"
            if not merged_dates.empty:
                last_active_date = pd.to_datetime(merged_dates, utc=True).max().strftime("%b %d, %Y")
            else:
                last_active_date = "TBD"
             
        release_obj = {
            "version": milestone,
            "status": status,
            "last_active_date": last_active_date,
            "summary": f"Release notes and changes for Bitcoin Core {milestone}.",
            "release_summary": None,
            "total_prs_in_release": int(max(total_prs_per_milestone.get(milestone, 0), prs_in_notes)),
            "highlights": [],
            "prs": []
        }
        
        if milestone in milestone_stats:
            release_obj["milestone_progress"] = milestone_stats[milestone]
        
        # Inject AI highlights if available
        if str(milestone) in highlights_cache:
            release_obj["release_summary"] = highlights_cache[str(milestone)].get("release_summary")
            release_obj["highlights"] = highlights_cache[str(milestone)].get("highlights", [])
        
        for _, pr in group.iterrows():
            pr_num = str(pr['pr_number'])
            title = pr['title']
            labels_str = pr['labels']
            author = str(pr.get('author', ''))
            author_uuid = github_to_uuid.get(author.lower(), None) if author else None
            author_name = github_to_name.get(author.lower(), None) if author else None
            
            # Calculate merge time
            merge_time_days = None
            if pd.notna(pr.get('created_at')) and pd.notna(pr.get('merged_at')):
                created_at = pd.to_datetime(pr['created_at'], utc=True)
                merged_at = pd.to_datetime(pr['merged_at'], utc=True)
                merge_time_days = (merged_at - created_at).days
            
            categories = []
            if pd.notna(labels_str):
                labels = labels_str.split('|')
                mapped_categories = set()
                for label in labels:
                    mapped_cat = map_label_to_domain(label)
                    mapped_categories.add(mapped_cat)
                categories = list(mapped_categories)
            if not categories:
                categories = [expertise_domains.get('Ecosystem', 'Ecosystem')]
                
            pub_summary = title
            tech_summary = "Technical details pending."
            impact_category = "Maintenance & Tech Debt"
            
            if pr_num in pr_cache:
                pub_summary = pr_cache[pr_num].get("public_summary", title)
                tech_summary = pr_cache[pr_num].get("technical_summary", "Technical details pending.")
                impact_category = pr_cache[pr_num].get("impact_category", "Maintenance & Tech Debt")
                
            pr_data = {
                "pr": f"#{pr_num}",
                "description": title,
                "author": author,
                "author_uuid": author_uuid,
                "author_name": author_name,
                "merge_time_days": merge_time_days,
                "review_count": int(pr.get('review_count', 0)),
                "categories": categories,
                "impact_category": impact_category,
                "public_summary": pub_summary,
                "technical_summary": tech_summary
            }
            release_obj["prs"].append(pr_data)
            
        releases_data.append(release_obj)

    releases_data.sort(key=lambda x: parse_version(x["version"]), reverse=True)

    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(releases_data, f, indent=2)
        
    print(f"Exported {len(releases_data)} releases to {OUTPUT_JSON}")

if __name__ == "__main__":
    process_releases()
