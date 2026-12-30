"""Check output/tracker/releases.json against the release tags in data/sources/bitcoin.

Usage: python3 scripts/maintenance/verify_releases.py [path/to/releases.json]
Exits non-zero if a tagged release is missing, misdated or not "released", or if an untagged
milestone is marked "released". Local git only; no network.
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "output", "tracker", "releases.json")

refs = subprocess.run(
    ["git", "-C", os.path.join(ROOT, "data", "sources", "bitcoin"), "tag", "--list",
     "--format=%(refname:strip=2) %(creatordate:unix)"],
    capture_output=True, text=True, check=True).stdout.splitlines()
tags = {}
for ref in refs:
    name, ts = ref.split(" ")
    if re.fullmatch(r"v\d+(\.\d+)+", name):
        tags[name[1:]] = datetime.fromtimestamp(int(ts), timezone.utc).strftime("%b %d, %Y")

with open(path, encoding="utf-8") as f:
    releases = json.load(f)
rows = {r["version"]: r for r in releases}


def key(version):
    return tuple(int(n) for n in re.findall(r"\d+", version))


errors = [] if tags else ["no release tags in data/sources/bitcoin"]
if len(rows) != len(releases):
    errors.append("duplicate versions")
oldest = min((key(v) for v in rows if v in tags), default=())
for version, date in tags.items():
    if key(version) < oldest:
        continue
    row = rows.get(version)
    if row is None:
        errors.append(f"{version}: tagged {date} but missing")
    elif (row["status"], row["last_active_date"]) != ("released", date):
        errors.append(f"{version}: {row['status']} {row['last_active_date']}, expected released {date}")
errors += [f"{v}: released but has no tag" for v, r in rows.items() if r["status"] == "released" and v not in tags]

print("\n".join(errors) or f"OK: {len(rows)} releases match {len(tags)} local tags")
sys.exit(bool(errors))
