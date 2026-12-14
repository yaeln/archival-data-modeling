#!/usr/bin/env python3
"""Generate a printable back-of-book index from mentions.csv plus the authority tables.

The index is a *view* of the data, never a maintained document: run this again
whenever mentions.csv changes and it cannot drift out of step.

Expects, in one directory:
  mentions.csv   id, subject_ref, page, mention_type, [chapter_ref, confidence, note]
  persons.csv / places.csv / events.csv ...  any table with an `id` column

`subject_ref` may point at any authority table — the identifier carries its own
class (Gen.Per.0003 vs Gen.Pla.0002), so one mentions table serves them all.

Typographic conventions, as in conventional indexes:
  **bold**    main discussion   (discussed, speaks, quoted, authored)
  *italic*    illustration      (depicted)
  plain       passing mention   (named)
"""

import argparse
import csv
import glob
import os
import sys
from collections import defaultdict

MAJOR = {"discussed", "speaks", "quoted", "authored"}
FIGURE = {"depicted"}

# id prefix segment -> section heading, in the order sections should print
SECTIONS = [("Per", "People"), ("Pla", "Places"), ("Org", "Organizations"), ("Evt", "Events")]


def display_name(row):
    """Best human-readable label for an authority row, by convention not schema."""
    fam = (row.get("family_name") or "").strip()
    giv = (row.get("given_name") or "").strip()
    if fam or giv:
        return f"{fam}, {giv}".strip(", ") if fam else giv
    for key in ("name", "label", "title", "name_he"):
        if (row.get(key) or "").strip():
            return row[key].strip()
    return row.get("id", "")


def load_authorities(directory):
    """id -> (class_segment, display_name, access) from every CSV but mentions."""
    out = {}
    for path in sorted(glob.glob(os.path.join(directory, "*.csv"))):
        if os.path.basename(path) == "mentions.csv":
            continue
        with open(path, encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                rid = (row.get("id") or "").strip()
                if not rid:
                    continue
                parts = rid.split(".")
                cls = parts[1] if len(parts) >= 3 else ""
                out[rid] = (cls, display_name(row), (row.get("access") or "").strip())
    return out


def rank(mention_type):
    t = (mention_type or "").strip().lower()
    return 2 if t in MAJOR else 1 if t in FIGURE else 0


def collapse(pages):
    """[(page, rank)] -> formatted locator string, runs collapsed, marks preserved.

    Consecutive pages are merged only when they carry the same mark, so a
    main discussion never gets flattened into a run of passing mentions.
    """
    best = {}
    for page, r in pages:
        best[page] = max(r, best.get(page, 0))

    runs = []
    for page in sorted(best):
        r = best[page]
        if runs and runs[-1][2] == r and page == runs[-1][1] + 1:
            runs[-1][1] = page
        else:
            runs.append([page, page, r])

    out = []
    for start, end, r in runs:
        span = str(start) if start == end else f"{start}–{end}"
        out.append(f"**{span}**" if r == 2 else f"*{span}*" if r == 1 else span)
    return ", ".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=".", help="directory holding the CSVs (default: .)")
    ap.add_argument("--out", help="write here instead of stdout")
    ap.add_argument("--exclude-access", default="", help="comma-separated access values to omit, e.g. restricted,family")
    args = ap.parse_args()

    mentions_path = os.path.join(args.dir, "mentions.csv")
    if not os.path.exists(mentions_path):
        sys.exit(f"no mentions.csv in {args.dir}")

    auth = load_authorities(args.dir)
    excluded = {v.strip() for v in args.exclude_access.split(",") if v.strip()}

    by_subject = defaultdict(list)
    unknown, withheld, bad_page = set(), set(), 0

    with open(mentions_path, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            ref = (row.get("subject_ref") or "").strip()
            if not ref:
                continue
            if ref not in auth:
                unknown.add(ref)
                continue
            if excluded and auth[ref][2] in excluded:
                withheld.add(ref)
                continue
            raw = (row.get("page") or "").strip()
            try:
                page = int(raw)
            except ValueError:
                bad_page += 1
                continue
            by_subject[ref].append((page, rank(row.get("mention_type"))))

    lines = ["# Index", ""]
    seen_classes = {auth[r][0] for r in by_subject}

    for seg, heading in SECTIONS + [(c, c) for c in sorted(seen_classes) if c not in dict(SECTIONS)]:
        entries = [(auth[r][1], collapse(p)) for r, p in by_subject.items() if auth[r][0] == seg]
        if not entries:
            continue
        lines += [f"## {heading}", ""]
        lines += [f"{name}  {loc}  " for name, loc in sorted(entries, key=lambda e: e[0].casefold())]
        lines.append("")

    lines += ["---", "", "**bold** main discussion · *italic* illustration · plain passing mention"]
    if withheld:
        lines.append(f"\n{len(withheld)} entr{'y' if len(withheld) == 1 else 'ies'} withheld by access restriction.")

    text = "\n".join(lines) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"wrote {args.out}: {len(by_subject)} entries")
    else:
        print(text)

    for ref in sorted(unknown):
        print(f"warning: mention of unknown entity {ref}", file=sys.stderr)
    if bad_page:
        print(f"warning: {bad_page} mention(s) with an unparseable page, skipped", file=sys.stderr)


if __name__ == "__main__":
    main()
