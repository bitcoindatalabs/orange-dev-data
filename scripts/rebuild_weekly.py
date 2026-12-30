import argparse
import os
import subprocess
import sys
import json
import pandas as pd

# Force UTF-8 and unbuffered stdout so tee/pipe sees output in real time without Windows cp1252 crashes
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
    sys.stderr.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
except Exception:
    pass

# Run every pipeline subprocess in Python UTF-8 mode. Without this, Windows defaults bare
# open() calls to cp1252, and ingest scripts silently dropped PR/post JSON files containing
# non-cp1252 bytes (e.g. 27 of 136 bitcoin/bitcoin merges in Sep 2026).
os.environ["PYTHONUTF8"] = "1"

# Secrets live in one place on the automation host: python/automation/.env (outside this public
# repo). A repo-local .env, if present, still wins so a one-off checkout can be run on its own.
_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ENV_CANDIDATES = [
    os.path.join(_REPO_ROOT, ".env"),
    os.path.abspath(os.path.join(_REPO_ROOT, "..", "..", "python", "automation", ".env")),
]


def load_env():
    """Load KEY=VALUE pairs from the first .env found; never overrides variables already set."""
    for env_path in ENV_CANDIDATES:
        if not os.path.exists(env_path):
            continue
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                if line.startswith("export "):
                    line = line[len("export "):]
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip("'\""))
        print(f"✅ Loaded {env_path}")
        return
    print("⚠️  No .env found (looked in: " + ", ".join(ENV_CANDIDATES) + ")")

def run(command, cwd=None):
    """Execute a system command and check for errors"""
    if command.startswith("cp "):
        parts = command.split()
        if len(parts) == 3:
            import shutil
            src = os.path.join(cwd or ".", parts[1])
            dst = os.path.join(cwd or ".", parts[2])
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.exists(src):
                shutil.copy(src, dst)
                print(f"✅ Copied {src} -> {dst}")
                return True
            else:
                print(f"⚠️ Source file not found: {src}")
                return False

    if command.startswith("python3 "):
        command = command.replace("python3 ", f'"{sys.executable}" ', 1)
        
    print(f"\n--- Running: {command} ---")
    result = subprocess.run(command, shell=True, cwd=cwd)
    if result.returncode != 0:
        if "git pull" in command:
             print("⚠️  Git pull failed. Continuing with current local data.")
             return True
        print(f"⚠️  Command failed with exit code {result.returncode}")
        return False
    return True

def count_step(label, root_dir):
    """Print a dev-count snapshot after a pipeline step. Reads from relevant output files."""
    sep = "─" * 60
    print(f"\n{sep}")
    print(f"  📊  DEV COUNT SNAPSHOT — {label}")
    print(sep)

    # ── Raw parquets (Phase 1) ─────────────────────────────────────────────────
    raw_files = {
        "core_commits.parquet":        ("author_email",   "Commit authors (unique emails)"),
        "github_pr_metadata.parquet":  ("github_id",      "GitHub PR authors (unique IDs)"),
        "github_review_events.parquet":("github_id",      "GitHub reviewers (unique IDs)"),
        "bips_pr_metadata.parquet":    ("github_id",      "BIPs PR authors (unique IDs)"),
        "bips_review_events.parquet":  ("github_id",      "BIPs reviewers (unique IDs)"),
        "social_mailing_list.parquet": ("author_email",   "Mailing list (unique emails)"),
        "social_delving.parquet":      ("author_username","Delving (unique usernames)"),
        "social_bnoc.parquet":         ("author_username","b-NoC (unique usernames)"),
    }
    any_raw = False
    for fname, (col, desc) in raw_files.items():
        fpath = os.path.join(root_dir, "data", "raw", fname)
        if os.path.exists(fpath):
            try:
                df = pd.read_parquet(fpath, columns=[col])
                n = df[col].dropna().nunique()
                print(f"    {desc:<45} {n:>7,}")
                any_raw = True
            except Exception:
                pass
    if any_raw:
        print()

    # ── identities.json ────────────────────────────────────────────────────────
    id_path = os.path.join(root_dir, "metadata", "identities.json")
    if os.path.exists(id_path):
        with open(id_path) as f:
            id_data = json.load(f)
        ids = id_data.get("identities", [])
        can_count  = sum(1 for r in ids if r["uuid"].startswith("can_"))
        auto_count = sum(1 for r in ids if r["uuid"].startswith("auto_"))
        multi_src  = sum(1 for r in ids if len(r.get("sources", [])) >= 2)

        # per-source
        from collections import Counter
        src_counts = Counter()
        for r in ids:
            for s in r.get("sources", []):
                src_counts[s] += 1

        print(f"    {'identities.json — total':<45} {len(ids):>7,}")
        print(f"    {'  can_ (hand-curated multi-alias)':<45} {can_count:>7,}")
        print(f"    {'  auto_ (everyone else)':<45} {auto_count:>7,}")
        print(f"    {'  merged across 2+ sources':<45} {multi_src:>7,}")
        for src, cnt in sorted(src_counts.items(), key=lambda x: -x[1]):
            label_src = f"  origin: {src}"
            print(f"    {label_src:<45} {cnt:>7,}")
        print()

    # ── audit_potential_matches.json summary ───────────────────────────────────
    audit_path = os.path.join(root_dir, "metadata", "audit_potential_matches.json")
    if os.path.exists(audit_path):
        with open(audit_path) as f:
            audit = json.load(f)
        s = audit.get("summary", {})
        print(f"    {'audit — Delving users mapped':<45} {s.get('delving_mapped_to_identity',0):>7,} / {s.get('delving_raw_users',0):,}")
        print(f"    {'audit — Delving candidates to curate':<45} {len(audit.get('delving_github_candidates',[])):>7,}")
        print(f"    {'audit — ML emails mapped':<45} {s.get('ml_mapped_to_identity',0):>7,} / {s.get('ml_raw_emails',0):,}")
        print(f"    {'audit — fuzzy name pairs to review':<45} {len(audit.get('fuzzy_name_matches',[])):>7,}")
        print()

    # ── contributor_review_metrics.parquet ───────────────────────────────────
    eff_path = os.path.join(root_dir, "data", "enriched", "contributor_review_metrics.parquet")
    if os.path.exists(eff_path):
        df_eff = pd.read_parquet(eff_path)
        if "canonical_id" in df_eff.columns:
            n = df_eff["canonical_id"].dropna().nunique()
            print(f"    {'contributor_review_metrics — unique UUIDs':<45} {n:>7,}")
            print()

    # ── social_stats.json ─────────────────────────────────────────────────────
    soc_path = os.path.join(root_dir, "data", "enriched", "social_stats.json")
    if os.path.exists(soc_path):
        with open(soc_path) as f:
            soc = json.load(f)
        contribs = soc.get("contributors", [])
        n_ml   = sum(1 for c in contribs if (c.get("ml_threads") or 0) > 0)
        n_dlv  = sum(1 for c in contribs if (c.get("delving_threads") or 0) > 0)
        n_bnoc = sum(1 for c in contribs if ((c.get("bnoc_threads") or 0) + (c.get("bnoc_responses") or 0)) > 0)
        print(f"    {'social_stats — unique UUIDs':<45} {len(contribs):>7,}")
        print(f"    {'  with mailing list activity':<45} {n_ml:>7,}")
        print(f"    {'  with Delving activity':<45} {n_dlv:>7,}")
        print(f"    {'  with b-NoC activity':<45} {n_bnoc:>7,}")
        print()

    # ── contributors_unified.parquet ──────────────────────────────────────────
    uni_path = os.path.join(root_dir, "data", "enriched", "contributors_unified.parquet")
    if os.path.exists(uni_path):
        df_uni = pd.read_parquet(uni_path)
        n_total   = len(df_uni)
        n_commits = int((df_uni.get("total_commits", 0) > 0).sum()) if "total_commits" in df_uni.columns else 0
        n_review  = int(((df_uni.get("reviews_count", 0) > 0) | (df_uni.get("prs_authored", 0) > 0)).sum()) if "reviews_count" in df_uni.columns else 0
        n_social  = int(((df_uni.get("ml_threads", 0) > 0) | (df_uni.get("delving_threads", 0) > 0) | ((df_uni.get("bnoc_threads", 0) + df_uni.get("bnoc_responses", 0)) > 0)).sum()) if "ml_threads" in df_uni.columns else 0
        n_bips    = int((df_uni.get("bips_authored", 0) > 0).sum()) if "bips_authored" in df_uni.columns else 0
        # multi-source: has at least 2 of the signal types
        signals = (
            ((df_uni.get("total_commits", pd.Series(0)) > 0).astype(int)
             if "total_commits" in df_uni.columns else pd.Series(0, index=df_uni.index))
            + ((df_uni.get("reviews_count", pd.Series(0)) > 0).astype(int)
               if "reviews_count" in df_uni.columns else pd.Series(0, index=df_uni.index))
            + ((df_uni.get("ml_threads", pd.Series(0)) > 0).astype(int)
               if "ml_threads" in df_uni.columns else pd.Series(0, index=df_uni.index))
            + ((df_uni.get("delving_threads", pd.Series(0)) > 0).astype(int)
               if "delving_threads" in df_uni.columns else pd.Series(0, index=df_uni.index))
            + (((df_uni.get("bnoc_threads", pd.Series(0)) + df_uni.get("bnoc_responses", pd.Series(0))) > 0).astype(int)
               if "bnoc_threads" in df_uni.columns else pd.Series(0, index=df_uni.index))
        )
        n_cross = int((signals >= 2).sum())
        print(f"    {'contributors_unified — ONE ROW PER DEV':<45} {n_total:>7,}")
        print(f"    {'  commit activity (total_commits > 0)':<45} {n_commits:>7,}")
        print(f"    {'  review activity (reviews > 0)':<45} {n_review:>7,}")
        print(f"    {'  social activity (ML, Delving, or b-NoC > 0)':<45} {n_social:>7,}")
        print(f"    {'  BIP authorship (bips_authored > 0)':<45} {n_bips:>7,}")
        print(f"    {'  cross-source (2+ signal types)':<45} {n_cross:>7,}")
        print()

    # ── enriched_prs.parquet ──────────────────────────────────────────────────
    prs_path = os.path.join(root_dir, "data", "enriched", "enriched_prs.parquet")
    if os.path.exists(prs_path):
        df_prs = pd.read_parquet(prs_path)
        n_total_prs = len(df_prs)
        n_matched = df_prs['uuid'].notna().sum()
        pct = (n_matched / n_total_prs * 100) if n_total_prs > 0 else 0
        print(f"    {'enriched_prs — total PRs':<45} {n_total_prs:>7,}")
        print(f"    {'  matched to unified UUID':<45} {n_matched:>7,} ({pct:.1f}%)")
        print()

    # ── ecosystem_summary.json ────────────────────────────────────────────────
    eco_path = os.path.join(root_dir, "output", "shared", "ecosystem_summary.json")
    if os.path.exists(eco_path):
        with open(eco_path) as f:
            eco = json.load(f)
        grp = eco.get("groups", eco)  # support both flat and nested formats
        print(f"    {'ecosystem_summary — total_registry':<45} {grp.get('total_registry',0):>7,}")
        print(f"    {'ecosystem_summary — total_active':<45} {grp.get('total_active',0):>7,}")
        print(f"    {'ecosystem_summary — committers':<45} {grp.get('committers',0):>7,}")
        print(f"    {'ecosystem_summary — reviewers':<45} {grp.get('reviewers',0):>7,}")
        print(f"    {'ecosystem_summary — research':<45} {grp.get('research',0):>7,}")
        print(f"    {'ecosystem_summary — standards':<45} {grp.get('standards',0):>7,}")
        print()

    print(sep)

def main():
    parser = argparse.ArgumentParser(description="Weekly rebuild pipeline")
    parser.add_argument(
        "--audit",
        action="store_true",
        help="Also regenerate audit_potential_matches.json for identity curation review",
    )
    parser.add_argument(
        "--background",
        action="store_true",
        help="Run the pipeline in the background (detached process). Output is written to logs/rebuild_weekly_<date>.log",
    )
    args = parser.parse_args()

    if args.background:
        from datetime import datetime
        import shlex
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        log_path  = os.path.join(root_dir, "logs", f"rebuild_weekly_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.log")
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
        # Build the same command without --background to avoid recursion
        cmd = [sys.executable, __file__]
        if args.audit:
            cmd.append("--audit")
        with open(log_path, "w") as log_f:
            proc = subprocess.Popen(cmd, stdout=log_f, stderr=subprocess.STDOUT,
                                    cwd=root_dir, start_new_session=True)
        print(f"🚀 Pipeline started in background (PID {proc.pid})")
        print(f"   Log: {log_path}")
        print(f"   Monitor: tail -f {log_path}")
        return

    run_audit = args.audit

    print("🚀 Starting WEEKLY Automated Pipeline (Deep Analytics)...")
    if run_audit:
        print("   (--audit mode: will regenerate audit_potential_matches.json)")

    load_env()
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    
    for folder in ["enriched", "cache", "network", "raw", "sources"]:
        os.makedirs(os.path.join(root_dir, "data", folder), exist_ok=True)

    # PHASE 0: Fresh Sync
    print("\n--- PHASE 0: Raw Data Sync ---")

    # Health check & fresh sync: clone if missing, pull if present
    sources = {
        "bitcoin (Core git)":              ("data/sources/bitcoin",                  "https://github.com/bitcoin/bitcoin.git",                                      "master", False),
        "bips (BIPs git)":                 ("data/sources/bips",                     "https://github.com/bitcoin/bips.git",                                         "master", False),
        "delving (archive)":               ("data/sources/delving",                  "https://github.com/bitcoin-data/delvingbitcoin.org-mirror.git",               "master", False),
        "bnoc (archive)":                  ("data/sources/bnoc",                     "https://github.com/bitcoin-data/bnoc.xyz-mirror.git",                         "master", False),
        "bitcoin-github-metadata (PRs)":   ("data/sources/bitcoin-github-metadata",   "https://github.com/bitcoin-data/github-metadata-backup-bitcoin-bitcoin.git",    "master", False),
        "bips-github-metadata (PRs)":      ("data/sources/bips-github-metadata",      "https://github.com/bitcoin-data/github-metadata-backup-bitcoin-bips.git",       "master", False),
        "secp256k1-github-metadata (PRs)": ("data/sources/secp256k1-github-metadata", "https://github.com/bitcoin-data/github-metadata-backup-bitcoin-core-secp256k1.git",  "master", False),
        "gui-github-metadata (PRs)":       ("data/sources/gui-github-metadata",      "https://github.com/bitcoin-data/github-metadata-backup-bitcoin-core-gui.git",  "master", False),
        "mailing_list/shard_0":            ("data/sources/mailing_list/shard_0",     "https://gnusha.org/pi/bitcoindev/",                                          "master", True),
        "secp256k1":                       ("data/sources/secp256k1",                "https://github.com/bitcoin-core/secp256k1.git",                               "master", False),
        "gui":                             ("data/sources/gui",                      "https://github.com/bitcoin-core/gui.git",                                     "master", False),
        "guix.sigs":                       ("data/sources/guix.sigs",                "https://github.com/bitcoin-core/guix.sigs.git",                               "main",   False),
        "qa-assets":                       ("data/sources/qa-assets",                "https://github.com/bitcoin-core/qa-assets.git",                               "main",   False),
        "HWI":                             ("data/sources/HWI",                      "https://github.com/bitcoin-core/HWI.git",                                     "master", False),
        "opensats (Website)":              ("data/sources/opensats",                 "https://github.com/OpenSats/website.git",                                     "master", False),
        "brink (Website)":                 ("data/sources/brink",                    "https://github.com/bitcoinbrink/website.git",                                 "master", False),
    }
    print("  Source repo sync (clone if missing, pull if present):")
    for label, (rel_path, remote_url, branch, is_bare) in sources.items():
        full = os.path.join(root_dir, rel_path)
        os.makedirs(full, exist_ok=True)
        sentinel = os.path.join(full, "HEAD") if is_bare else os.path.join(full, ".git")
        if not os.path.exists(sentinel):
            print(f"    {label:<40} ⚠️ missing — cloning from {remote_url}...")
            if is_bare:
                if not os.listdir(full):
                    os.rmdir(full)
                run(f"git clone --bare {remote_url} {rel_path}", cwd=root_dir)
            else:
                run(f"git -C {rel_path} init", cwd=root_dir)
                run(f"git -C {rel_path} remote add origin {remote_url}", cwd=root_dir)
                run(f"git -C {rel_path} fetch origin {branch}", cwd=root_dir)
                run(f"git -C {rel_path} reset --hard FETCH_HEAD", cwd=root_dir)
                run(f"git -C {rel_path} branch -u origin/{branch} {branch}", cwd=root_dir)
        else:
            if is_bare:
                run(f"git -C {rel_path} fetch origin", cwd=root_dir)
            else:
                run(f"git -C {rel_path} pull origin {branch}", cwd=root_dir)
        if rel_path == "data/sources/bitcoin":
            # releases.py reads release tags. Pulling one branch does not bring them, and point
            # releases are tagged on release branches that master never contains.
            run(f"git -C {rel_path} fetch --tags origin", cwd=root_dir)
    print()

    # PHASE 1: Extraction (Source -> Raw)
    print("\n--- PHASE 1: Extraction (Raw Staging) ---")
    if not run("python3 scripts/01_ingest/core.py", cwd=root_dir):
        sys.exit("❌ core ingest failed; aborting rebuild.")
    if not run("python3 scripts/01_ingest/bips.py", cwd=root_dir):
        sys.exit("❌ bips ingest failed; aborting rebuild.")
    # These three parse thousands of JSON files and refuse to write partial output on any
    # parse error; abort the rebuild rather than enriching stale or incomplete data.
    if not run("python3 scripts/01_ingest/bips_metadata.py", cwd=root_dir):  # BIPs GitHub PR + review events
        sys.exit("❌ bips_metadata ingest failed; aborting rebuild.")
    if not run("python3 scripts/01_ingest/delving.py", cwd=root_dir):
        sys.exit("❌ Delving ingest failed; aborting rebuild.")
    if not run("python3 scripts/01_ingest/bnoc.py", cwd=root_dir):
        sys.exit("❌ b-NoC ingest failed; aborting rebuild.")
    run("python3 scripts/01_ingest/mailing_list.py", cwd=root_dir)
    if not run("python3 scripts/01_ingest/github_metadata.py", cwd=root_dir):
        sys.exit("❌ GitHub PR metadata ingest failed; aborting rebuild.")
    run("python3 scripts/01_ingest/tracking_issues.py", cwd=root_dir)
    run("python3 scripts/01_ingest/optech.py", cwd=root_dir)
    run("python3 scripts/01_ingest/irc_meetings.py", cwd=root_dir)
    run("python3 scripts/01_ingest/automated_sponsors.py", cwd=root_dir)
    # GitHub profiles (location, company, display name, public email) for every active account:
    # never-fetched and >90-day-old profiles, within a per-run API budget. Needs GITHUB_TOKEN.
    run("python3 scripts/enrichment/fetch_github_profiles.py", cwd=root_dir)
    count_step("After Phase 1 — raw source files extracted", root_dir)

    # PHASE 2: Convergence (Raw -> Enriched)
    print("\n--- PHASE 2: Convergence (Enrichment) ---")
    run("python3 scripts/identity/build_github_id_map.py", cwd=root_dir)  # pre-compute github_id → email anchors
    run("python3 scripts/identity/build_identities.py", cwd=root_dir)
    # Re-stamp raw social parquets against the freshly rebuilt identities.json.
    # Both must run after build_identities.py and before merge_social.py.
    run("python3 scripts/identity/restamp_social_ids.py", cwd=root_dir)
    run("python3 scripts/identity/restamp_delving_ids.py", cwd=root_dir)
    run("python3 scripts/identity/restamp_bnoc_ids.py", cwd=root_dir)
    
    # Resolve commits with canonical identities and classify sponsors
    run("python3 scripts/02_process/resolve_commits.py", cwd=root_dir)
    # Audit report: only run on demand (--audit flag) — it writes metadata/audit_potential_matches.json
    # for human curation review but is not consumed by any downstream pipeline step.
    if run_audit:
        run("python3 scripts/maintenance/generate_audit_potential_matches.py", cwd=root_dir)
    count_step("After build_identities — identity graph built", root_dir)

    run("python3 scripts/02_process/reviews.py", cwd=root_dir)
    run("python3 scripts/02_process/github_social.py", cwd=root_dir)
    run("python3 scripts/02_process/enrich_prs.py", cwd=root_dir)
    run("python3 scripts/02_process/enrich_reviews.py", cwd=root_dir)
    run("python3 scripts/02_process/merge_social.py", cwd=root_dir)
    run("python3 scripts/02_process/governance.py", cwd=root_dir)
    
    run("python3 scripts/04_deliver/badges.py", cwd=root_dir)

    # PHASE 3: Intelligence (Heavy Analytics & Graphs)
    print("\n--- PHASE 3: Intelligence (NLP & Graphs) ---")
    run("python3 scripts/02_process/categorize.py", cwd=root_dir)
    run("python3 scripts/03_analyze/twib_nlp.py", cwd=root_dir)
    run("python3 scripts/03_analyze/review_metrics.py", cwd=root_dir)
    count_step("After review_metrics — reviewer metrics computed", root_dir)
    run("python3 scripts/03_analyze/influence.py", cwd=root_dir)
    count_step("After influence — social stats computed", root_dir)
    run("python3 scripts/03_analyze/expertise.py", cwd=root_dir)
    run("python3 scripts/03_analyze/self_merges.py", cwd=root_dir)
    run("python3 scripts/02_process/merge_sponsors.py", cwd=root_dir)
    run("python3 scripts/03_analyze/unify_contributors.py", cwd=root_dir)
    # Activity events + location per year (needs the geo_* columns written by unify_contributors)
    run("python3 scripts/03_analyze/build_geo_history.py", cwd=root_dir)
    count_step("After unify_contributors — grand join complete", root_dir)

    print("\n--- PHASE 3.5: LLM Summarization & Cross-Referencing ---")
    run("python3 scripts/03_analyze/generate_pr_summaries.py", cwd=root_dir)
    run("python3 scripts/03_analyze/generate_thread_summaries.py", cwd=root_dir)
    run("python3 scripts/03_analyze/generate_release_highlights.py", cwd=root_dir)
    run("python3 scripts/03_analyze/generate_pulse_summary.py", cwd=root_dir)
    run("python3 scripts/03_analyze/generate_meeting_summary.py", cwd=root_dir)
    run("python3 scripts/03_analyze/optech_crossref.py", cwd=root_dir)

    # PHASE 4: Delivery (Enriched -> Output)
    print("\n--- PHASE 4: Artifact Generation ---")
    run("python3 scripts/03_analyze/releases.py", cwd=root_dir)
    run("python3 scripts/04_deliver/geo_artifacts.py", cwd=root_dir)  # every geographic artifact
    run("python3 scripts/04_deliver/registry.py", cwd=root_dir)
    run("python3 scripts/04_deliver/tracker_artifacts.py", cwd=root_dir)
    run("python3 scripts/04_deliver/maintainers.py", cwd=root_dir)
    run("python3 scripts/calc_bus_factor.py", cwd=root_dir)  # was never scheduled, so stats_bus_factor.json went stale
    run("python3 scripts/04_deliver/ui_artifacts.py", cwd=root_dir)
    run("python3 scripts/04_deliver/ecosystem_summary.py", cwd=root_dir)
    run("python3 scripts/04_deliver/discussions_pulse.py", cwd=root_dir)
    run("python3 scripts/04_deliver/ecosystem_home_snapshot.py", cwd=root_dir)
    run("python3 scripts/04_deliver/self_merge_receipts.py", cwd=root_dir)
    run("cp data/raw/tracking_issues.json output/tracker/tracking_issues.json", cwd=root_dir)
    run("cp data/raw/meeting_summaries.json output/shared/meeting_summaries.json", cwd=root_dir)
    run("python3 scripts/04_deliver/twib_artifacts.py", cwd=root_dir)
    count_step("FINAL — ecosystem summary", root_dir)

    print("\n✨ WEEKLY PIPELINE COMPLETE!")
    print("Everything is up to date and all NLP/Graphs have been recalculated.")

if __name__ == "__main__":
    main()
