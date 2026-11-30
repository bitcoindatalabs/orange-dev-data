import os
import json
import time
import pandas as pd
import urllib.request
import urllib.error
from dotenv import load_dotenv

import sys
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.append(ROOT_DIR)
from scripts.utils.thread_context import build_thread_context

SOCIAL_THREADS_INPUT = os.path.join(ROOT_DIR, "data", "enriched", "social_threads.parquet")
CACHE_FILE = os.path.join(ROOT_DIR, "data", "cache", "thread_summaries_cache.json")

env_path = os.path.join(ROOT_DIR, ".env")
load_dotenv(env_path)
TARGET_MODEL = os.environ.get('GEMINI_TARGET_MODEL', 'gemini-2.5-flash')
FALLBACK_MODEL = os.environ.get('GEMINI_FALLBACK_MODEL', 'gemini-3.5-flash-lite')  # gemini-2.5-flash-lite returns 404 since 2026-11
api_keys = []
for k, v in sorted(os.environ.items()):
    if k.startswith("GEMINI_API_KEY") and v.strip():
        api_keys.append(v.strip())


def load_cache(path):
    if os.path.exists(path):
        with open(path, 'r') as f:
            try:
                return json.load(f)
            except Exception:
                pass
    return {}


def save_cache(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)


def generate_llm_summary(api_key, context, model=TARGET_MODEL):
    prompt = f"""You are a Bitcoin Core developer writing a newsletter and pulse report.
Below is the original context of a discussion thread and the latest replies.

Input Context:
{context}

You MUST return a valid JSON object with exactly three keys:
1. "public_summary": Exactly 1-2 short lines accessible to the general public. Explain exactly what is being discussed, and focus on the value and benefit rather than just technical details.
2. "technical_summary": A detailed 4-5 line summary explaining the technical arguments, architectural debate, and exactly what needs to be done.
3. "pulse_insight": 1 concise sentence summarizing the core technical question or shift in this thread.

Do NOT wrap in markdown blocks, just raw JSON.
"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2}
    }).encode('utf-8')
    req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.loads(response.read().decode('utf-8'))
        text = result['candidates'][0]['content']['parts'][0]['text'].strip()
        if text.startswith('```json'):
            text = text[7:-3]
        elif text.startswith('```'):
            text = text[3:-3]
        return json.loads(text.strip())


def _summarize_with_rotation(context, keys, start_idx, dead_keys):
    """Try live keys round-robin across target and fallback models, backing off on transient 429s."""
    models = [TARGET_MODEL] if FALLBACK_MODEL == TARGET_MODEL else [TARGET_MODEL, FALLBACK_MODEL]
    n = len(keys)
    max_rounds = 3
    next_idx = start_idx

    for round_num in range(1, max_rounds + 1):
        live_attempted = 0
        for offset in range(n):
            idx = (start_idx + offset) % n
            if idx in dead_keys:
                continue
            live_attempted += 1
            curr_key = keys[idx]
            for m in models:
                try:
                    res = generate_llm_summary(curr_key, context, model=m)
                    if res:
                        return res, (idx + 1) % n
                except urllib.error.HTTPError as e:
                    if e.code in (401, 403):
                        print(f"Key {idx + 1} ({m}) HTTP {e.code} (auth/billing). Disabling key.")
                        dead_keys.add(idx)
                        break
                    if e.code in (404, 429, 503):
                        print(f"Key {idx + 1} ({m}) HTTP {e.code}. Trying next model/key...")
                        continue
                    print(f"Key {idx + 1} ({m}) HTTP {e.code}: {e}")
                except Exception as e:
                    print(f"Key {idx + 1} ({m}) error: {e}")
            next_idx = (idx + 1) % n

        if live_attempted == 0 or len(dead_keys) >= n:
            return None, next_idx
        if round_num < max_rounds:
            wait_s = 15 * round_num
            print(f"All live keys hit transient limits; backing off {wait_s}s (round {round_num}/{max_rounds - 1})...")
            time.sleep(wait_s)

    return None, next_idx


def run_thread_summarizer():
    if not api_keys:
        print("Warning: Gemini API not configured. Skipping thread summaries.")
        return

    if not os.path.exists(SOCIAL_THREADS_INPUT):
        print(f"Error: {SOCIAL_THREADS_INPUT} not found.")
        return

    print("Loading social threads...")
    df = pd.read_parquet(SOCIAL_THREADS_INPUT)
    df['date'] = pd.to_datetime(df['date'])

    # Enforce weekly boundary
    from scripts.utils.twib_data import get_week_close_timestamp
    _anchor = get_week_close_timestamp()
    t1_end = _anchor.tz_localize(None) if _anchor.tzinfo else _anchor
    df = df[df['date'] <= t1_end]

    # Find threads with activity in the last 30 days
    window_start = t1_end - pd.Timedelta(days=30)
    recent_activity = df[df['date'] >= window_start]

    active_thread_ids = recent_activity['thread_id'].unique()
    print(f"Found {len(active_thread_ids)} threads with activity in the last 30 days.")

    cache = load_cache(CACHE_FILE)
    updates_made = 0

    key_cursor = 0
    dead_keys = set()
    consecutive_failures = 0

    for tid in active_thread_ids:
        thread_rows = df[df['thread_id'] == tid]
        if thread_rows.empty:
            continue

        subject = thread_rows.iloc[0]['subject']
        tid_key = f"tid_{tid}"
        legacy_key = f"thread_{subject[:20]}"

        context, context_hash = build_thread_context(df, tid, window_start, t1_end)
        if not context:
            continue

        # Prefer thread_id key so threads sharing a 20-char subject prefix do not collide
        existing_entry = cache.get(tid_key) or cache.get(legacy_key, {})
        if existing_entry.get("context_hash") == context_hash:
            continue

        print(f"Generating summary for thread: {subject[:40]}...")
        result, key_cursor = _summarize_with_rotation(context, api_keys, key_cursor, dead_keys)

        if result:
            result['context_hash'] = context_hash
            cache[tid_key] = result
            cache[legacy_key] = result
            updates_made += 1
            consecutive_failures = 0

            # Save incrementally
            if updates_made % 5 == 0:
                save_cache(CACHE_FILE, cache)
            time.sleep(2)
        else:
            consecutive_failures += 1
            if len(dead_keys) >= len(api_keys):
                print("All API keys disabled/invalid.")
                break
            if consecutive_failures >= 3:
                print("All API keys exhausted across retries.")
                break

    if updates_made > 0:
        save_cache(CACHE_FILE, cache)
        print(f"Updated {updates_made} thread summaries.")
    else:
        print("All thread summaries are up to date.")


if __name__ == "__main__":
    run_thread_summarizer()
