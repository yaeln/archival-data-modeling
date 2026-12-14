#!/usr/bin/env python3
"""Apply the decisions in candidates.csv to persons.csv, without deleting anything.

    python3 apply_concordance.py --dir ./tables

Reads every candidate pair whose `decision` column says `same`, groups them,
picks one canonical row per group, and writes a `same_as` column on persons.csv
pointing the others at it.

Nothing is merged or removed. Both rows stay, each keeping its own
source_file and source_xref, so the fact that two researchers recorded the same
person independently remains visible — and the decision stays reversible: clear
the decision, run again, and the same_as values disappear.

Downstream tools resolve through same_as; make_index.py does.
"""

import argparse
import csv
import os
import sys
from collections import defaultdict


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        r = csv.DictReader(fh)
        return list(r), list(r.fieldnames or [])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=".", help="directory holding the tables")
    ap.add_argument("--canonical", choices=["first", "most-complete"], default="most-complete",
                    help="which row of a group becomes canonical (default: most-complete)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    ppath = os.path.join(args.dir, "persons.csv")
    cpath = os.path.join(args.dir, "candidates.csv")
    for p in (ppath, cpath):
        if not os.path.exists(p):
            sys.exit(f"missing {p}")

    persons, pfields = load(ppath)
    cands, _ = load(cpath)
    by_id = {r["id"]: r for r in persons}

    # union-find over pairs marked `same`
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    decided = unknown = 0
    for c in cands:
        if (c.get("decision") or "").strip().lower() != "same":
            continue
        a, b = c.get("person_a_ref", "").strip(), c.get("person_b_ref", "").strip()
        if a not in by_id or b not in by_id:
            unknown += 1
            continue
        union(a, b)
        decided += 1

    groups = defaultdict(list)
    for pid in list(parent):
        groups[find(pid)].append(pid)

    def completeness(pid):
        row = by_id[pid]
        return sum(1 for k, v in row.items() if k not in ("id", "entity_type") and (v or "").strip())

    same_as = {}
    for members in groups.values():
        if len(members) < 2:
            continue
        members = sorted(members)
        canon = members[0] if args.canonical == "first" else max(members, key=lambda m: (completeness(m), m))
        for m in members:
            same_as[m] = "" if m == canon else canon

    if "same_as" not in pfields:
        pfields = pfields + ["same_as"]
    for row in persons:
        row["same_as"] = same_as.get(row["id"], "")

    merged_groups = sum(1 for m in groups.values() if len(m) > 1)
    pointing = sum(1 for v in same_as.values() if v)
    print(f"{decided} pair(s) marked same -> {merged_groups} identity group(s); "
          f"{pointing} row(s) now point at a canonical person", file=sys.stderr)
    if unknown:
        print(f"warning: {unknown} decided pair(s) referenced unknown ids, skipped", file=sys.stderr)
    undecided = sum(1 for c in cands if not (c.get("decision") or "").strip())
    if undecided:
        print(f"note: {undecided} candidate pair(s) still have no decision", file=sys.stderr)

    if args.dry_run:
        for pid, canon in sorted(same_as.items()):
            if canon:
                a, b = by_id[pid], by_id[canon]
                print(f"  {pid} ({a['source_file']}) -> {canon} ({b['source_file']})  "
                      f"{b.get('given_name','')} {b.get('family_name','')}".rstrip())
        return

    with open(ppath, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=pfields)
        w.writeheader()
        w.writerows(persons)
    print(f"wrote {ppath}", file=sys.stderr)


if __name__ == "__main__":
    main()
