"""
Every published maintainer flag must match metadata/maintainers.json, and no automation
account may appear as a contributor in contributors_rich.json. Exits 1 on any mismatch.

    python3 scripts/maintenance/verify_maintainers.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.utils.bots import BOT_UUIDS
from scripts.utils.identity import IdentityResolver


def load(rel):
    with open(ROOT / rel, encoding="utf-8") as f:
        return json.load(f)


def compare(source, published, expected):
    """published/expected: {canonical_id: status}, maintainers only."""
    errors = []
    for cid in sorted(set(published) | set(expected)):
        got, want = published.get(cid, "not a maintainer"), expected.get(cid, "not a maintainer")
        if got != want:
            errors.append(f"{source}: {cid} is '{got}', maintainers.json says '{want}'")
    return errors


def main():
    maintainers = load("metadata/maintainers.json")["maintainers"]
    resolver = IdentityResolver()
    expected = {resolver.resolve_git(m["name"], None): m["status"] for m in maintainers}
    errors = []
    if len(expected) != len(maintainers):
        errors.append(f"{len(maintainers)} maintainers resolve to only {len(expected)} people")

    # Cross-check name resolution against each record's own GitHub login and emails.
    people = {i["uuid"]: i for i in load("metadata/identities.json")["identities"]}
    for m in maintainers:
        cid = resolver.resolve_git(m["name"], None)
        person = people.get(cid, {})
        known = {e.lower() for e in person.get("git_signatures", {}).get("emails", [])}
        if not known & {e.lower() for e in m["emails"]}:
            errors.append(f"maintainers.json '{m['id']}' resolves to {cid}, which has none of its emails")

    rich = load("output/tracker/contributors_rich.json")
    errors += compare("contributors_rich.json",
                      {c["id"]: c["maintainer_status"] for c in rich if c["is_maintainer"]}, expected)
    errors += [f"contributors_rich.json: {c['id']} has a status but is_maintainer is false"
               for c in rich if c["maintainer_status"] and not c["is_maintainer"]]
    errors += [f"contributors_rich.json: automation account {c['id']}" for c in rich if c["id"] in BOT_UUIDS]

    badges = load("metadata/badges.json")
    errors += compare("badges.json",
                      {k: b["maintainer_status"] for k, b in badges.items() if b["is_maintainer"]}, expected)

    for e in errors:
        print("ERROR", e)
    active = sum(s == "active" for s in expected.values())
    print(f"{len(errors)} errors; {len(expected)} maintainers expected ({active} active, "
          f"{len(expected) - active} emeritus), {len(rich)} contributors checked")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
