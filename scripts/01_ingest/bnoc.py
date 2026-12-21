import html
import json
import os
import re
import subprocess
import sys
import pandas as pd

sys.path.append(os.getcwd())
from scripts.utils.identity import resolver

# --- Configuration ---
ARCHIVE_REPO_URL = "https://github.com/bitcoin-data/bnoc.xyz-mirror"
ARCHIVE_PATH = "data/sources/bnoc"
OUTPUT_PARQUET = "data/raw/social_bnoc.parquet"
# Bump to force a full re-parse when parsing logic changes.
PARSER_VERSION = 1
IDENTITY_CURATED_PATH = "metadata/identity_curated.json"
STATE_PATH = "data/state.json"


def load_state():
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_state(state):
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def _load_bots():
    """Return a lowercase set of bot/system usernames from identity_curated.json."""
    bots = {"admin", "system"}
    if os.path.exists(IDENTITY_CURATED_PATH):
        with open(IDENTITY_CURATED_PATH, encoding="utf-8") as f:
            curated = json.load(f)
        bots.update(b.lower() for b in curated.get("special_nodes", {}).get("bots", []))
    return bots


def setup_archive():
    """Clones or pulls the b-NoC (bnoc.xyz) Discourse archive repository."""
    if not os.path.isdir(os.path.join(ARCHIVE_PATH, ".git")):
        if os.path.exists(ARCHIVE_PATH):
            print(f"Warning: {ARCHIVE_PATH} exists but has no .git — removing and re-cloning...")
            import shutil
            shutil.rmtree(ARCHIVE_PATH)
        print(f"Cloning b-NoC archive to {ARCHIVE_PATH}...")
        subprocess.run(["git", "clone", "--depth", "1", ARCHIVE_REPO_URL, ARCHIVE_PATH], check=True)
    else:
        print(f"Updating b-NoC archive in {ARCHIVE_PATH}...")
        subprocess.run(["git", "-C", ARCHIVE_PATH, "pull"], check=True)


def map_author(username):
    return resolver.resolve_bnoc(username)


def process_archive():
    print("Processing b-NoC archive files...")
    BOTS = _load_bots()
    posts_root = os.path.join(ARCHIVE_PATH, "archive", "posts")

    if not os.path.exists(posts_root):
        print(f"Error: Posts directory not found at {posts_root}")
        return []

    raw_posts = []
    failed = []
    for root, dirs, files in os.walk(posts_root):
        for file in sorted(files):
            if not file.endswith(".json"):
                continue
            path = os.path.join(root, file)
            if sys.platform == "win32":
                abs_p = os.path.abspath(path)
                if not abs_p.startswith("\\\\?\\"):
                    path = "\\\\?\\" + abs_p
            try:
                with open(path, "r", encoding="utf-8") as f:
                    post = json.load(f)
                # Validate essential keys up front so malformed files fail fast
                _ = post["id"], post["topic_id"], post["created_at"], post["post_number"]
                raw_posts.append(post)
            except Exception as e:
                failed.append((path, e))

    if failed:
        for path, err in failed[:10]:
            print(f"  ✗ {path}: {err}")
        raise RuntimeError(
            f"{len(failed)} b-NoC post file(s) failed to parse; refusing to write an incomplete dataset."
        )

    # Pass 1: Build (topic_id, post_number) -> global post_id lookup so reply_to
    # resolves to the exact prefixed bnoc_post_{target_id} message_id.
    post_lookup = {
        (post["topic_id"], post["post_number"]): post["id"]
        for post in raw_posts
    }

    all_records = []
    skipped_bots = 0
    skipped_non_regular = 0

    # Pass 2: Build normalized records matching social_delving.parquet schema,
    # with bnoc_-prefixed message_id/thread_id to guarantee zero collision with Delving.
    for post in raw_posts:
        # Discourse post_type == 1 is a regular post (3 = small moderation action, etc.)
        if post.get("post_type", 1) != 1:
            skipped_non_regular += 1
            continue

        post_id = post["id"]
        topic_id = post["topic_id"]
        topic_title = post.get("topic_title", "Unknown Topic")
        topic_slug = post.get("topic_slug", "unknown")
        created_at = post["created_at"]
        post_number = post["post_number"]
        reply_to_post_number = post.get("reply_to_post_number")
        cooked = post.get("cooked", "") or ""

        author_username = post.get("username")
        author_name = post.get("name") or author_username

        # Skip known bot/system accounts at ingest time
        if (author_username and author_username.lower() in BOTS) or (
            author_name and author_name.lower() in BOTS
        ):
            skipped_bots += 1
            continue

        canonical_id = map_author(author_username)

        is_reply = post_number > 1
        target_post_id = None
        if reply_to_post_number is not None:
            target_post_id = post_lookup.get((topic_id, reply_to_post_number))
        elif is_reply:
            # General reply to topic (no specific post quoted): link to topic opener
            target_post_id = post_lookup.get((topic_id, 1))

        body_snippet = html.unescape(re.sub(r"<[^>]+>", "", cooked))[:200].strip()

        all_records.append({
            "source": "bnoc",
            "message_id": f"bnoc_post_{post_id}",
            "date": pd.to_datetime(created_at).tz_localize(None),
            "author_name": author_name,
            "author_username": author_username,
            "author_email": None,
            "canonical_id": canonical_id,
            "subject": topic_title if post_number == 1 else f"Re: {topic_title}",
            "body_snippet": body_snippet,
            "thread_id": f"bnoc_topic_{topic_id}",
            "reply_to": f"bnoc_post_{target_post_id}" if target_post_id is not None else None,
            "is_reply": is_reply,
            "link": f"https://bnoc.xyz/t/{topic_slug}/{topic_id}/{post_number}",
        })

    if skipped_bots:
        print(f"  Skipped {skipped_bots} post(s) from bot/system accounts.")
    if skipped_non_regular:
        print(f"  Skipped {skipped_non_regular} non-regular Discourse action post(s).")
    return all_records


def main():
    setup_archive()

    # State checkpoint: skip if archive HEAD hasn't changed since last build.
    latest_commit = subprocess.run(
        ["git", "-C", ARCHIVE_PATH, "rev-parse", "HEAD"], capture_output=True, text=True
    ).stdout.strip()
    state = load_state()
    if (
        state.get("bnoc", {}).get("latest_commit") == latest_commit
        and state.get("bnoc", {}).get("parser_version") == PARSER_VERSION
        and os.path.exists(OUTPUT_PARQUET)
    ):
        print(f"b-NoC archive is up to date at commit {latest_commit[:12]}. Skipping re-parse.")
        return

    records = process_archive()

    if records:
        df = pd.DataFrame(records)
        df = df.sort_values("date", ascending=False)
        df = df.drop_duplicates(subset=["message_id"])

        os.makedirs(os.path.dirname(OUTPUT_PARQUET), exist_ok=True)
        df.to_parquet(OUTPUT_PARQUET, index=False)
        print(f"\nSaved {len(df)} b-NoC posts to {OUTPUT_PARQUET}")

        # Persist state checkpoint
        state = load_state()
        state.setdefault("bnoc", {})["latest_commit"] = latest_commit
        state["bnoc"]["parser_version"] = PARSER_VERSION
        state["bnoc"]["max_topic_id"] = max(
            (
                int(r["thread_id"].replace("bnoc_topic_", ""))
                for r in records
                if (r.get("thread_id") or "").startswith("bnoc_topic_")
            ),
            default=state.get("bnoc", {}).get("max_topic_id", 0),
        )
        state["bnoc"]["total_posts"] = len(df)
        save_state(state)

        print("\nTop 5 b-NoC Contributors:")
        print(df["canonical_id"].value_counts().head(5))
    else:
        print("No b-NoC records found in archive.")


if __name__ == "__main__":
    main()
