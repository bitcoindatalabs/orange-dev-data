# orange-dev-data

The open dataset repository for **[Bitcoin Data Labs](https://bitcoindatalabs.org)** Bitcoin Core engineering, governance, code review, BIP lifecycle, and protocol discussion telemetry.

Powers:
- **[Bitcoin Core Dev Tracker](https://tracker.bitcoindatalabs.org)** — commits, PR review rigor, releases, BIPs, subsystems, and longitudinal health metrics
- **[Bitcoin Dev Network](https://network.bitcoindatalabs.org)** — collaboration graph, contributor directory, maintainer footprints, and sponsorship flows
- **[This Week in Bitcoin Core](https://twib.bitcoindatalabs.org)** — weekly engineering digest and Core Dev IRC meeting archive

Datasets are refreshed **weekly (Sundays)** and at **month-end**, plus **Thursdays** for Core Dev IRC meeting summaries.

---

## Directory Layout

```text
orange-dev-data/
├── output/                              # Published datasets (CC BY 4.0)
│   ├── tracker/                         # Longitudinal KPIs, review stats, BIPs, releases, roadmap
│   ├── shared/                          # Cross-app summaries, meetings, Optech cross-refs
│   │   ├── contributors/                # Parquet registry, index, and sharded public profiles
│   │   └── maintainers/                 # Maintainer activity and commit-access metrics
│   ├── network/                         # Collaboration graph, sponsorship Sankeys, self-merge stats
│   ├── twib/                            # Weekly digest JSON/Markdown archive & IRC meetings
│   └── lab/                             # Special-study outputs (e.g., Core vs. Knots comparison)
├── metadata/                            # Curated public reference tables (CC BY 4.0)
│   ├── maintainers.json                 # Historical & active Bitcoin Core maintainers
│   ├── sponsors.json                    # Curated developer sponsorship registry
│   ├── projects.json                    # Tracked roadmap projects & tracking issues
│   ├── subsystems.json                  # File-path to subsystem taxonomy
│   ├── expertise_domains.json           # Technical domain definitions
│   ├── social_profiles.json             # Public developer forum/GitHub handles
│   └── geo/                             # Public ISO/gazetteer reference tables (CSVs)
├── scripts/                             # Numbered ETL & analytics pipeline (BSD-2-Clause)
├── tests/                               # Publish-policy & geographic taxonomy test suites
├── docs/METHODOLOGY.md                  # Core vs. Ecosystem rules, T-1 cutoffs, privacy policy
├── CITATION.cff                         # Machine-readable citation metadata
├── LICENSE                              # Code license (BSD-2-Clause)
└── LICENSE-DATA                         # Dataset license (CC BY 4.0)
```

---

## Datasets Overview

| Path | Format | Refresh | Contents |
|---|---|---|---|
| `output/tracker/dashboard_vital_signs.json` | JSON | Weekly | Top-level Core & Ecosystem commit, contributor, and maintainer KPIs |
| `output/tracker/stats_*.json` | JSON | Weekly | Bus factor, review latency, retention, churn, codebase snapshots, corporate share, engagement tiers, weekend activity, and k-anonymized geography trends |
| `output/tracker/bips_ui.json` | JSON | Weekly | Complete BIP lifecycle table (status, authors, layer, timeline) |
| `output/tracker/releases.json` | JSON | Weekly | Bitcoin Core release history, highlights, and PR counts |
| `output/tracker/tracking_issues.json` | JSON | Weekly | Active roadmap project progress from Bitcoin Core tracking issues |
| `output/tracker/contributors_rich.json` | JSON | Weekly | Rich contributor table powering leaderboard & cohort charts |
| `output/shared/contributors/registry_contributors.parquet` | Parquet | Weekly | Canonical tabular contributor registry (7,600+ profiles; DuckDB/pandas ready) |
| `output/shared/contributors/profiles/*.json` | JSON | Weekly | Sharded per-contributor public activity profiles |
| `output/shared/ecosystem_summary.json` | JSON | Weekly | 7d/30d/90d rolling engineering & discussion pulse summary |
| `output/shared/discussions_pulse.json` | JSON | Weekly | Aggregated topics across Bitcoin-Dev Mailing List, Delving Bitcoin, and b-NoC |
| `output/shared/maintainers/stats_maintainers.json` | JSON | Weekly | Maintainer merge volumes, tenure, and subsystem footprints |
| `output/shared/meeting_summaries.json` | JSON | Weekly (Thu) | Structured summaries of weekly `#bitcoin-core-dev` IRC meetings |
| `output/shared/optech_crossref.json` | JSON | Weekly | Cross-references between Bitcoin Optech newsletters and PRs/BIPs |
| `output/network/network_graph.json` | JSON | Weekly | Precomputed collaboration & review network graph (nodes, edges, layout, communities) |
| `output/network/sankey_*.json` | JSON | Weekly | Maintainer and ecosystem developer funding flow Sankey payloads |
| `output/network/stats_self_merges.json` | JSON | Weekly | Maintainer self-merge audit statistics |
| `output/twib/data/latest.json` & `newsletter_*.json` | JSON | Weekly | Structured weekly digest payloads (`output/twib/archive/*.md` for Markdown) |
| `output/twib/data/meetings.json` | JSON | Weekly (Thu) | Full historical Core Dev meeting archive |
| `output/lab/knots_comparison.json` | JSON | Ad-hoc | Bitcoin Core vs. Bitcoin Knots commit provenance comparison |

---

## Quick Start

### Fetch JSON directly via GitHub Raw

```python
import requests

BASE = "https://raw.githubusercontent.com/bitcoindatalabs/orange-dev-data/main/output"
vitals = requests.get(f"{BASE}/tracker/dashboard_vital_signs.json", timeout=15).json()
print(vitals)
```

### Query the contributor registry with DuckDB

```python
import duckdb

url = "https://raw.githubusercontent.com/bitcoindatalabs/orange-dev-data/main/output/shared/contributors/registry_contributors.parquet"
duckdb.sql(f"""
    SELECT display_name, authored_commits, reviews_count, bips_authored
    FROM '{url}'
    ORDER BY authored_commits DESC
    LIMIT 10
""").show()
```

---

## Methodology & Privacy

- **Core vs. Ecosystem**: "Core" is strictly the set-union of commit hashes across `bitcoin/bitcoin`, `bitcoin-core/gui`, and `bitcoin-core/secp256k1` (preventing double-counting across forks).
- **T-1 Time Boundary**: All rolling windows end at `23:59:59` of the previous full day so partial-day data never skews recent trends.
- **Privacy Guarantee**: Per-person artifacts publish only public activity metrics and self-declared public GitHub profile fields. Inferred geographic signals appear strictly in aggregate, k-anonymized charts (enforced by `tests/test_publish_policy.py`).

See [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) for full details.

---

## Verification Tests

```bash
python3 tests/test_publish_policy.py
python3 tests/geo/test_geography.py
python3 tests/geo/test_geo_history.py
```

---

## Citation & License

- **Datasets (`output/`, `metadata/`)**: [CC BY 4.0](LICENSE-DATA). Free to share and adapt, including commercially, with attribution:
  > Source: Bitcoin Data Labs (bitcoindatalabs.org)
- **Pipeline code (`scripts/`, `tests/`)**: [BSD 2-Clause](LICENSE).
- **Citation**: Use GitHub's *"Cite this repository"* button or [`CITATION.cff`](CITATION.cff).
