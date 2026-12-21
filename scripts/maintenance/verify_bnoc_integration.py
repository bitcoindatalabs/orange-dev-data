#!/usr/bin/env python3
"""
verify_bnoc_integration.py — End-to-end invariant & regression verifier for b-NoC integration.

Exits 0 only if every data, identity, schema, downstream, and browser check passes.
"""

import http.server
import json
import os
import re
import socketserver
import sys
import threading
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent.parent
DEV_ROOT = ROOT.parent.parent
BASELINE_PATH = DEV_ROOT / "scratch" / "bnoc_baseline_20261220.json"

sys.path.insert(0, str(ROOT))
from scripts.utils.publish_policy import PUBLIC_PROFILE_COLUMNS, is_private

FAILURES = []


def check(cond: bool, msg: str):
    if cond:
        print(f"  ✅ PASS: {msg}")
    else:
        print(f"  ❌ FAIL: {msg}")
        FAILURES.append(msg)


def verify_parquets_and_ids(baseline: dict):
    print("\n=== 1. Raw & Enriched Social Parquets (Zero Collisions, Zero Regressions) ===")
    df_bnoc = pd.read_parquet(ROOT / "data/raw/social_bnoc.parquet")
    df_comb = pd.read_parquet(ROOT / "data/raw/social_combined.parquet")
    df_thr = pd.read_parquet(ROOT / "data/enriched/social_threads.parquet")

    check(len(df_bnoc) >= 500, f"social_bnoc.parquet has {len(df_bnoc):,} posts (>= 500)")
    check((df_bnoc["source"] == "bnoc").all(), "all rows in social_bnoc have source == 'bnoc'")
    check(
        df_bnoc["message_id"].str.startswith("bnoc_post_").all(),
        "all b-NoC message_ids are prefixed with 'bnoc_post_'",
    )
    check(
        df_bnoc["thread_id"].str.startswith("bnoc_topic_").all(),
        "all b-NoC thread_ids are prefixed with 'bnoc_topic_'",
    )

    # Zero bot leakage
    bnoc_users_lower = set(df_bnoc["author_username"].dropna().str.lower())
    check(
        "admin" not in bnoc_users_lower and "system" not in bnoc_users_lower,
        f"zero admin/system bot rows in social_bnoc.parquet (unique users: {len(bnoc_users_lower)})",
    )

    # Reply graph integrity
    mids_bnoc = set(df_bnoc["message_id"].dropna())
    rt_bnoc = df_bnoc["reply_to"].dropna()
    valid_rt = int(rt_bnoc.isin(mids_bnoc).sum())
    check(
        len(rt_bnoc) > 0 and valid_rt >= int(len(rt_bnoc) * 0.90),
        f"b-NoC reply_to links resolve internally: {valid_rt}/{len(rt_bnoc)} ({100*valid_rt/max(len(rt_bnoc),1):.1f}%)",
    )

    # Disjoint message_id and thread_id across sources
    for label, df in [("social_combined", df_comb), ("social_threads", df_thr)]:
        by_src_mid = {s: set(g["message_id"].dropna()) for s, g in df.groupby("source")}
        by_src_tid = {s: set(g["thread_id"].dropna()) for s, g in df.groupby("source")}
        srcs = sorted(by_src_mid.keys())
        check(
            set(srcs) == {"bnoc", "delving", "mailing_list"},
            f"{label} contains exactly 3 sources: {srcs}",
        )
        mid_overlap = (
            (by_src_mid["bnoc"] & by_src_mid["delving"])
            | (by_src_mid["bnoc"] & by_src_mid["mailing_list"])
        )
        tid_overlap = (
            (by_src_tid["bnoc"] & by_src_tid["delving"])
            | (by_src_tid["bnoc"] & by_src_tid["mailing_list"])
        )
        check(len(mid_overlap) == 0, f"{label} has 0 message_id collisions with b-NoC")
        check(len(tid_overlap) == 0, f"{label} has 0 thread_id collisions with b-NoC")

    # Zero regression in Delving / Mailing List row counts
    comb_counts = df_comb["source"].value_counts().to_dict()
    if baseline:
        df_dlv_raw = pd.read_parquet(ROOT / "data/raw/social_delving.parquet")
        dlv_sys_bots = int(df_dlv_raw["author_username"].fillna("").str.lower().isin({"admin", "system"}).sum())
        min_expected_dlv = baseline["delving_rows"] - dlv_sys_bots
        check(
            (comb_counts.get("delving") or 0) >= min_expected_dlv,
            f"Delving human row count intact/grown ({comb_counts.get('delving')} >= baseline {min_expected_dlv})",
        )
        check(
            comb_counts.get("mailing_list") == baseline["mailing_list_rows"],
            f"Mailing List row count unchanged ({comb_counts.get('mailing_list')} == baseline {baseline['mailing_list_rows']})",
        )


def verify_identities(baseline: dict):
    print("\n=== 2. Identity Graph Stability & b-NoC Resolution ===")
    with open(ROOT / "metadata/identities.json", encoding="utf-8") as f:
        ids = json.load(f)["identities"]
    by_uuid = {r["uuid"]: r for r in ids}

    if baseline:
        missing_can = [u for u in baseline["can_uuids"] if u not in by_uuid]
        check(
            len(missing_can) == 0,
            f"all {len(baseline['can_uuids'])} baseline can_* UUIDs preserved (missing: {missing_can[:5]})",
        )
        changed_handles = []
        for u, old in baseline["can_map"].items():
            rec = by_uuid.get(u)
            if not rec:
                continue
            p = rec.get("platforms", {})
            # Github handles must never regress; delving handles may be newly discovered
            # (None -> handle) or purged if a moderated impersonator account (e.g. fake satoshi) was removed.
            gh_changed = p.get("github") != old["github"]
            dlv_regressed = (
                old["delving"] is not None
                and p.get("delving") != old["delving"]
                and u != "can_satoshi_nakamoto"
            )
            if gh_changed or dlv_regressed:
                changed_handles.append((u, old, p))
        check(
            len(changed_handles) == 0,
            f"zero baseline can_* github/delving handle regressions (changed: {changed_handles[:3]})",
        )

    # Specific known curated checks
    for uid, expected_bnoc in [
        ("can_0xb10c", "b10c"),
        ("can_mark_erhardt", "murchandamus"),
        ("can_antoine_poinsot", "antoine"),
        ("can_anthony_towns", "ajtowns"),
        ("can_saurabh_kumar", "sorukumar"),
        ("can_pieter_wuille", "sipa"),
    ]:
        actual = (by_uuid.get(uid, {}).get("platforms", {}) or {}).get("bnoc")
        check(actual == expected_bnoc, f"{uid} platforms.bnoc == '{expected_bnoc}' (got {actual!r})")

    # Report ALL b-NoC posters and check linkage rate
    df_bnoc = pd.read_parquet(ROOT / "data/raw/social_bnoc.parquet")
    poster_summary = (
        df_bnoc.groupby(["author_username", "canonical_id"])
        .size()
        .reset_index(name="posts")
        .sort_values("posts", ascending=False)
    )
    linked_existing = 0
    total_posters = len(poster_summary)
    print("\n  --- All b-NoC Posters -> Resolved Identity ---")
    for row in poster_summary.itertuples(index=False):
        rec = by_uuid.get(row.canonical_id, {})
        srcs = set(rec.get("sources", []))
        is_existing = bool(srcs - {"bnoc"})
        if is_existing:
            linked_existing += 1
        tag = "LINKED" if is_existing else "BNOC-ONLY"
        print(
            f"    [{tag:9s}] {str(row.author_username):22s} ({row.posts:3d} posts) "
            f"-> {row.canonical_id:34s} | {rec.get('display_name', '?')} | sources={sorted(srcs)}"
        )

    pct_linked = 100.0 * linked_existing / max(total_posters, 1)
    check(
        pct_linked >= 75.0,
        f"b-NoC posters linked to existing ecosystem identities: {linked_existing}/{total_posters} ({pct_linked:.1f}% >= 75%)",
    )


def verify_unified_and_delivery():
    print("\n=== 3. Unified Table, Publish Policy & Delivery Artifacts ===")
    df_uni = pd.read_parquet(ROOT / "data/enriched/contributors_unified.parquet")

    expected_cols = [
        "bnoc_username_final",
        "bnoc_threads",
        "bnoc_responses",
        "p2016_bnoc_posts",
        "modern_bnoc_posts",
    ]
    for col in expected_cols:
        check(col in df_uni.columns, f"contributors_unified.parquet has column '{col}'")

    unclassified = [c for c in df_uni.columns if c not in PUBLIC_PROFILE_COLUMNS and not is_private(c)]
    check(len(unclassified) == 0, f"publish_policy classifies 100% of columns (unclassified: {unclassified})")

    # Check 0xB10C profile shard
    p_path = ROOT / "output/shared/contributors/profiles/can_0xb10c.json"
    check(p_path.exists(), "can_0xb10c.json profile shard exists")
    if p_path.exists():
        prof = json.loads(p_path.read_text(encoding="utf-8"))
        check(prof.get("bnoc_url") == "https://bnoc.xyz/u/b10c", f"can_0xb10c bnoc_url = {prof.get('bnoc_url')}")
        check((prof.get("bnoc_threads") or 0) > 0, f"can_0xb10c bnoc_threads = {prof.get('bnoc_threads')}")
        check((prof.get("bnoc_responses") or 0) > 0, f"can_0xb10c bnoc_responses = {prof.get('bnoc_responses')}")

    # Registry metadata + parquet
    reg_meta = json.loads((ROOT / "output/shared/contributors/registry_metadata.json").read_text(encoding="utf-8"))
    pq_cols = set(reg_meta.get("metadata", {}).get("parquet_columns", []))
    for col in ("bnoc_threads", "bnoc_responses", "bnoc_url"):
        check(col in pq_cols, f"registry_contributors.parquet exposes '{col}'")

    # Discussions Pulse
    pulse = json.loads((ROOT / "output/shared/discussions_pulse.json").read_text(encoding="utf-8"))
    for wkey in ("30d", "90d"):
        w = pulse.get("windows", {}).get(wkey, {})
        sc = w.get("source_counts", {})
        bnoc_threads = [t for t in w.get("hot_threads", []) if t.get("source") == "bnoc"]
        stc = w.get("source_thread_counts", {})
        sw = w.get("source_weights", {})
        check((sc.get("bnoc") or 0) > 0, f"discussions_pulse {wkey} source_counts.bnoc = {sc.get('bnoc')}")
        check((stc.get("bnoc") or 0) > 0, f"discussions_pulse {wkey} source_thread_counts = {stc}")
        check(
            sw.get("delving") == 1.0 and sw.get("mailing_list") == 1.0 and 0.01 <= (sw.get("bnoc") or 0) < 0.5,
            f"discussions_pulse {wkey} dynamic source_weights valid: {sw}",
        )
        top_v = w.get("top_voices", [])
        check(
            bool(top_v) and top_v[0].get("uuid") != "can_0xb10c",
            f"discussions_pulse {wkey} top_voices not dominated by small-venue concentration (#1={top_v[0].get('name') if top_v else None})",
        )
        check(len(bnoc_threads) > 0, f"discussions_pulse {wkey} hot_threads includes {len(bnoc_threads)} b-NoC thread(s)")
        check(
            all(str(t.get("link", "")).startswith("https://bnoc.xyz/") for t in bnoc_threads),
            f"discussions_pulse {wkey} b-NoC hot_threads all link to https://bnoc.xyz/",
        )

    # TWIB latest.json
    twib_path = ROOT / "output/twib/data/latest.json"
    if twib_path.exists():
        raw_twib = twib_path.read_text(encoding="utf-8")
        check("\"Bnoc\"" not in raw_twib, "output/twib/data/latest.json has zero 'Bnoc' casing typos")


def verify_monthly_state_in_memory():
    print("\n=== 4. Downstream Automation Check (Monthly State in-memory) ===")
    auto_dir = DEV_ROOT / "python" / "automation"
    sys.path.insert(0, str(auto_dir))
    import jobs.orange_dev.monthly_state as ms

    data_dir, tracker_output_dir, _, _ = ms.resolve_paths()
    agg = ms.MonthlyAggregator(data_dir, tracker_output_dir, "2026-11")
    snap = agg.aggregate()
    by_src = snap["frontier"]["volume"]["by_source"]
    check("b-NoC" in by_src and by_src["b-NoC"] > 0, f"MonthlyState 2026-11 frontier by_source includes b-NoC: {by_src}")
    thread_srcs = [t["source"] for t in snap["frontier"]["threads"]]
    bad_src = [s for s in thread_srcs if s not in {"Delving", "Mailing List", "b-NoC"}]
    check(len(bad_src) == 0, f"MonthlyState 2026-11 frontier thread sources valid: {thread_srcs}")
    check(
        "Delving" in thread_srcs and "Mailing List" in thread_srcs,
        f"MonthlyState 2026-11 preserves both Delving & Mailing List alongside b-NoC: {thread_srcs}",
    )
    msgs, _ = ms.compose_messages(snap)
    check("b-NoC" in msgs["linkedin"], "MonthlyState LinkedIn copy mentions b-NoC")


def verify_browser_ui():
    print("\n=== 5. Headless Playwright Browser Smoke Tests (Pulse, Profile, Directory) ===")
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        check(False, f"Playwright unavailable: {e}")
        return

    github_root = DEV_ROOT / "github"

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(github_root), **kwargs)

        def log_message(self, format, *args):
            pass

    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            try:
                # 1. orange-dev-tracker/pulse.html
                page = browser.new_page(viewport={"width": 1440, "height": 900})
                errs = []
                page.on("pageerror", lambda e: errs.append(str(e)))
                page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                page.goto(f"http://127.0.0.1:{port}/orange-dev-tracker/pulse.html", wait_until="networkidle", timeout=30000)
                page.wait_for_selector(".thread-tab[data-source='bnoc'] .tab-count", timeout=10000)
                hero_all = page.locator("#pulse-hero-meta").inner_text()
                bnoc_tab_text = page.locator(".thread-tab[data-source='bnoc']").inner_text()
                voices_sub = page.locator("#top-voices-subtitle").inner_text()
                check("b-NoC" in hero_all and "Delving" in hero_all, f"pulse.html hero meta shows per-venue breakdown: {hero_all}")
                check("×" in voices_sub, f"pulse.html Key R&D Authors subtitle shows live breadth weight: {voices_sub}")
                page.click(".thread-tab[data-source='bnoc']")
                page.wait_for_timeout(400)
                hero_bnoc = page.locator("#pulse-hero-meta").inner_text()
                bnoc_badges = page.locator("#hot-threads-list .source-badge.source-bnoc").count()
                bnoc_links = page.locator("#hot-threads-list a[href^='https://bnoc.xyz/']").count()
                check("b-NoC threads" in hero_bnoc, f"pulse.html hero meta updates on b-NoC tab ({bnoc_tab_text}): {hero_bnoc}")
                check(bnoc_badges > 0, f"pulse.html b-NoC tab renders {bnoc_badges} thread badge(s)")
                check(bnoc_links > 0, f"pulse.html b-NoC tab renders {bnoc_links} link(s) to bnoc.xyz")
                check(len(errs) == 0, f"pulse.html zero console/page errors (errors={errs[:3]})")
                page.close()

                # 2. orange-dev-network/profile.html?uuid=can_0xb10c
                page = browser.new_page(viewport={"width": 1440, "height": 900})
                errs = []
                page.on("pageerror", lambda e: errs.append(str(e)))
                page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                page.goto(f"http://127.0.0.1:{port}/orange-dev-network/profile.html?uuid=can_0xb10c", wait_until="networkidle", timeout=30000)
                page.wait_for_selector(".stat-bar-item", timeout=10000)
                bnoc_profile_link = page.locator("a[href='https://bnoc.xyz/u/b10c']").count()
                stat_labels = page.locator(".stat-bar-label").all_text_contents()
                check(bnoc_profile_link >= 1, "profile.html?uuid=can_0xb10c displays b-NoC profile link")
                check("b-NoC" in stat_labels, f"profile.html?uuid=can_0xb10c stat bar includes b-NoC ({stat_labels})")
                check(len(errs) == 0, f"profile.html zero console/page errors (errors={errs[:3]})")
                page.close()

                # 3. orange-dev-network/directory.html
                page = browser.new_page(viewport={"width": 1440, "height": 900})
                errs = []
                page.on("pageerror", lambda e: errs.append(str(e)))
                page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                page.goto(f"http://127.0.0.1:{port}/orange-dev-network/directory.html", wait_until="networkidle", timeout=30000)
                page.wait_for_selector("#contributor-list tr", timeout=15000)
                row_count = page.locator("#contributor-list tr").count()
                check(row_count > 5, f"directory.html loaded cleanly ({row_count} rows on page 1)")
                check(len(errs) == 0, f"directory.html zero console/page errors (errors={errs[:3]})")
                page.close()
            finally:
                browser.close()
    finally:
        httpd.shutdown()


def verify_no_leaks():
    print("\n=== 6. Private Path & Secret Leak Scan ===")
    targets = [
        ROOT / "scripts/01_ingest/bnoc.py",
        ROOT / "scripts/identity/restamp_bnoc_ids.py",
        ROOT / "output/shared/discussions_pulse.json",
        ROOT / "output/shared/contributors/profiles/can_0xb10c.json",
        ROOT / "output/shared/ecosystem_home_snapshot.json",
        ROOT / "output/shared/ecosystem_summary.json",
    ]
    bad = []
    for p in targets:
        if not p.exists():
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        for needle in ("/home/sorukumar", "strategy/", "AIzaSy", "ghp_", "gho_"):
            if needle in txt:
                bad.append((str(p), needle))
    check(len(bad) == 0, f"zero private paths or secrets in new scripts & public outputs (found: {bad})")


def main():
    baseline = {}
    if BASELINE_PATH.exists():
        baseline = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
        print(f"Loaded baseline from {BASELINE_PATH}")
    else:
        print(f"Warning: baseline not found at {BASELINE_PATH}; skipping baseline diff checks.")

    verify_parquets_and_ids(baseline)
    verify_identities(baseline)
    verify_unified_and_delivery()
    verify_monthly_state_in_memory()
    verify_browser_ui()
    verify_no_leaks()

    print("\n" + "=" * 65)
    if FAILURES:
        print(f"❌ VERIFICATION FAILED: {len(FAILURES)} check(s) failed:")
        for f in FAILURES:
            print(f"   - {f}")
        sys.exit(1)
    print("✅ ALL b-NoC INTEGRATION VERIFICATION CHECKS PASSED!")
    print("=" * 65)


if __name__ == "__main__":
    main()
