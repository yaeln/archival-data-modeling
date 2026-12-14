#!/usr/bin/env python3
"""Check that the linked tables form a graph with no dangling references.

Every column ending in _ref or _refs is treated as a link. Its values must be
identifiers that exist in some table. _refs columns may hold several,
separated by '|'. Empty cells are allowed and are not links.
"""

import csv
import glob
import os
import sys

MULTI = "|"
HERE = os.path.dirname(os.path.abspath(__file__))


def load():
    rows_by_file = {}
    ids = {}
    for path in sorted(glob.glob(os.path.join(HERE, "*.csv"))):
        name = os.path.basename(path)
        with open(path, encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        rows_by_file[name] = rows
        for row in rows:
            rid = row.get("id", "").strip()
            if not rid:
                continue
            if rid in ids:
                print(f"duplicate id {rid}: {ids[rid]} and {name}")
            ids[rid] = name
    return rows_by_file, ids


def main():
    rows_by_file, ids = load()
    if not ids:
        print("no tables found")
        return 1

    dangling = []
    links = 0
    for name, rows in rows_by_file.items():
        for n, row in enumerate(rows, start=2):
            for col, raw in row.items():
                if not col.endswith(("_ref", "_refs")) or not raw:
                    continue
                targets = raw.split(MULTI) if col.endswith("_refs") else [raw]
                for target in targets:
                    target = target.strip()
                    if not target:
                        continue
                    links += 1
                    if target not in ids:
                        dangling.append(f"{name}:{n} {col} -> {target}")

    entities = len(ids)
    print(f"{len(rows_by_file)} tables, {entities} entities, {links} links")

    if dangling:
        print(f"\n{len(dangling)} dangling reference(s):")
        for d in dangling:
            print(f"  {d}")
        return 1

    print("all references resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
