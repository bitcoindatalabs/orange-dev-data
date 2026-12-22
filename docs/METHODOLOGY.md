# Methodology & Data Definitions

This document defines the boundaries, data sources, pipeline stages, and privacy policy behind the datasets published in `orange-dev-data`.

---

## 1. Repository Scope: Core vs. Ecosystem

All engineering metrics (commits, contributors, pull requests, reviews) separate **Core** from **Ecosystem**:

- **Core** consists strictly of three foundational repositories:
  1. `bitcoin/bitcoin` (Bitcoin Core)
  2. `bitcoin-core/gui` (Bitcoin Core GUI)
  3. `bitcoin-core/secp256k1` (libsecp256k1)

  Because `bitcoin-core/gui` shares commit history with `bitcoin/bitcoin`, all Core commit metrics compute a **set-based union of commit hashes** across the three repositories to prevent double-counting.

- **Ecosystem** covers companion Bitcoin Core / protocol infrastructure repositories tracked alongside Core (including `bitcoin-core/guix.sigs`, `bitcoin-core/HWI`, `bitcoin-core/qa-assets`, and `bitcoin/bips`).

---

## 2. Time Boundary Standardization (T-1)

To prevent partial-day skew in rolling 7-day, 30-day, and 90-day windows:

- All time-window cutoffs are anchored to the end of the **previous full day (T-1, `23:59:59`)**.
- Exported `generated_at` dates reflect the T-1 cutoff date (`YYYY-MM-DD`).
- Downstream dashboards display freshness as **"Data as of: [Date]"**.

---

## 3. Data Sources & Pipeline Architecture

Datasets are built on a scheduled **Sources -> Raw -> Enriched -> Output** pipeline (`scripts/rebuild_weekly.py`):

| Stage | Directory | Responsibility |
|---|---|---|
| **01 Ingest** | `scripts/01_ingest/` | Extract commits, PRs, review events, BIPs, Bitcoin-Dev mailing list archives, Delving Bitcoin mirror, b-NoC archive, Bitcoin Optech, IRC dev meetings, tracking issues, and automated sponsor lists (OpenSats, Brink). |
| **02 Process** | `scripts/02_process/` | Resolve canonical contributor identities, deduplicate merges, categorize PRs and commits by subsystem, merge social discussions, and combine manual + automated sponsorship records. |
| **03 Analyze** | `scripts/03_analyze/` | Compute review rigor, PageRank/collaboration influence graphs, expertise domains, self-merge audits, release summaries, and k-anonymized geographic trends. |
| **04 Deliver** | `scripts/04_deliver/` | Export public JSON and Parquet artifacts under `output/`. |

Raw upstream mirrors (`data/sources/`), intermediate Parquet tables (`data/raw/`, `data/enriched/`), and internal resolution caches stay local to the build host and are excluded from this repository.

---

## 4. Hybrid Sponsorship Architecture

Funding attribution combines automated feeds with human-reviewed overrides:

1. **Automated feeds** (`scripts/01_ingest/automated_sponsors.py`): Parses machine-readable grant rosters from OpenSats (`data/projects/*.mdx`) and Brink (`_data/team.yml`).
2. **Manual registry** (`metadata/sponsors.json`): Curated overrides and sponsors without machine-readable rosters (e.g., Chaincode Labs, Spiral, Btrust).
3. **Merge** (`scripts/02_process/merge_sponsors.py`): Joins both sources by GitHub handle or canonical name while preserving manual notes and grant dates.

---

## 5. Privacy & Public Output Policy

Per-contributor public artifacts (`output/shared/contributors/profiles/*.json` and `output/shared/contributors/registry_contributors.parquet`) are governed by an explicit column allowlist in [`scripts/utils/publish_policy.py`](../scripts/utils/publish_policy.py) and enforced by [`tests/test_publish_policy.py`](../tests/test_publish_policy.py):

- **Published per person**: Only public activity metrics (commits, PRs, reviews, BIPs, forum posts, expertise domains) and fields the contributor wrote themselves on their public GitHub profile (`github_location`, `github_company`, `github_bio`, `github_twitter`, `github_blog`).
- **Never published per person**: Inferred geography, commit timezone signatures, internal join IDs, and private identity-resolution tables. Inferred geographic signals are used solely in aggregate, k-anonymized statistical charts (`output/tracker/stats_geo*.json`, `stats_regional_evolution.json`, `stats_emerging_regions.json`).
