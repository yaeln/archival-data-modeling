#!/usr/bin/env python3
"""Convert one or more GEDCOM files into method-shaped CSV tables.

    python3 gedcom_to_tables.py hollander.ged weiss.ged --project Gen --out ./tables

Writes persons.csv, relations.csv, places.csv — and, when given more than one
GEDCOM, candidates.csv: people who may be the same human appearing in two files.

Design commitments, which are the point rather than incidental:

  * Source values are kept exactly. GEDCOM dates ("ABT 1901", "BET 1900 AND
    1905") are copied verbatim into *_date; a *_year column is filled only when
    a single unambiguous 4-digit year is present. Nothing is silently normalised.
  * Provenance travels. Every row keeps source_file and source_xref, plus
    source_uid when the exporting program supplies a stable _UID (Legacy does),
    which survives re-export even when the @I..@ xrefs are renumbered.
  * Unrecognised custom tags are passed through, not interpreted. _PPEXCLUDE
    becomes a source_ppexclude flag with no assumed meaning: guessing that a
    vendor tag means "private" would be exactly the silent data decision this
    method exists to prevent. Confirm what it means, then act on it.
  * Identity is never merged automatically. Each file's individuals get their
    own project identifiers; cross-file matches are *reported* for a human to
    adjudicate, never collapsed.
"""

import argparse
import csv
import os
import re
import sys
from collections import defaultdict

LINE = re.compile(r"^\s*(\d+)\s+(?:(@[^@]+@)\s+)?(\S+)(?:\s(.*))?$")
YEAR = re.compile(r"\b(\d{4})\b")
APPROX = re.compile(r"\b(ABT|CAL|EST|BET|BEF|AFT|FROM|TO)\b", re.I)


def read_lines(path):
    """GEDCOM files are variously UTF-8, UTF-8-BOM, ANSEL or cp1252."""
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return raw.decode(enc).splitlines(), enc
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1", "replace").splitlines(), "latin-1 (with replacements)"


def parse(path):
    """-> list of top-level records, each {xref, tag, lines:[(level,tag,value)]}"""
    lines, enc = read_lines(path)
    records, cur, skipped = [], None, 0
    for ln in lines:
        if not ln.strip():
            continue
        m = LINE.match(ln)
        if not m:
            skipped += 1
            continue
        level, xref, tag, value = int(m.group(1)), m.group(2), m.group(3), (m.group(4) or "").strip()
        if level == 0:
            cur = {"xref": xref, "tag": tag, "lines": []}
            records.append(cur)
        elif cur is not None:
            cur["lines"].append((level, tag, value))
    return records, enc, skipped


def sub(rec, *path):
    """Value of a nested tag path, e.g. sub(r, 'BIRT', 'DATE')."""
    depth, want = 1, list(path)
    for level, tag, value in rec["lines"]:
        if level == depth and tag == want[depth - 1]:
            if depth == len(want):
                return value
            depth += 1
        elif level < depth:
            depth = 1
            if level == 1 and tag == want[0]:
                depth = 2 if len(want) > 1 else 1
                if len(want) == 1:
                    return value
    return ""


def event(rec, tag):
    """(date, place) for BIRT / DEAT / MARR style structures."""
    date = place = ""
    inside = False
    for level, t, v in rec["lines"]:
        if level == 1:
            inside = (t == tag)
        elif inside and level == 2:
            if t == "DATE":
                date = v
            elif t == "PLAC":
                place = v
    return date, place


def names(rec):
    """(given, surname, [variants]) — first NAME is primary, the rest variants."""
    found, cur = [], None
    for level, tag, value in rec["lines"]:
        if level == 1 and tag == "NAME":
            cur = {"raw": value, "givn": "", "surn": ""}
            found.append(cur)
        elif level == 2 and cur is not None and tag in ("GIVN", "SURN"):
            cur[tag.lower()] = value
        elif level == 1:
            cur = None
    out = []
    for n in found:
        givn, surn = n["givn"], n["surn"]
        if not (givn or surn) and n["raw"]:
            m = re.match(r"^(.*?)\s*/([^/]*)/\s*(.*)$", n["raw"])
            if m:
                givn, surn = m.group(1).strip(), m.group(2).strip()
            else:
                givn = n["raw"].strip()
        out.append((givn, surn, n["raw"]))
    return out or [("", "", "")]


def clean_year(date):
    """A year only when it is unambiguous: one 4-digit number, no range keyword."""
    if not date or APPROX.search(date):
        return ""
    ys = YEAR.findall(date)
    return ys[0] if len(ys) == 1 else ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gedcoms", nargs="+")
    ap.add_argument("--project", default="Gen", help="identifier prefix (default: Gen)")
    ap.add_argument("--out", default=".", help="output directory")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    P = args.project

    persons, relations, place_ids = [], [], {}
    by_file = defaultdict(list)
    pn = rn = 0

    def place_ref(text):
        nonlocal place_ids
        t = (text or "").strip()
        if not t:
            return ""
        if t not in place_ids:
            place_ids[t] = f"{P}.Pla.{len(place_ids) + 1:04d}"
        return place_ids[t]

    for path in args.gedcoms:
        src = os.path.basename(path)
        records, enc, skipped = parse(path)
        indi = {r["xref"]: r for r in records if r["tag"] == "INDI" and r["xref"]}
        fams = [r for r in records if r["tag"] == "FAM"]
        print(f"{src}: {len(indi)} individuals, {len(fams)} families  [{enc}]"
              + (f", {skipped} unparseable line(s)" if skipped else ""), file=sys.stderr)

        xref_to_id = {}
        for xref, rec in indi.items():
            pn += 1
            pid = f"{P}.Per.{pn:04d}"
            xref_to_id[xref] = pid
            nm = names(rec)
            givn, surn, _ = nm[0]
            variants = "|".join(n[2] for n in nm[1:] if n[2])
            bdate, bplace = event(rec, "BIRT")
            ddate, dplace = event(rec, "DEAT")
            row = {
                "id": pid, "entity_type": "person",
                "given_name": givn, "family_name": surn, "name_variants": variants,
                "sex": sub(rec, "SEX"),
                "birth_date": bdate, "birth_year": clean_year(bdate), "birth_place_ref": place_ref(bplace),
                "death_date": ddate, "death_year": clean_year(ddate), "death_place_ref": place_ref(dplace),
                "access": "",
                "source_file": src, "source_xref": xref,
                "source_uid": sub(rec, "_UID"),
                "source_ppexclude": "y" if any(t == "_PPEXCLUDE" for _, t, _ in rec["lines"]) else "",
            }
            persons.append(row)
            by_file[src].append(row)

        for fam in fams:
            husb = wife = ""
            kids = []
            for level, tag, value in fam["lines"]:
                if level != 1:
                    continue
                if tag == "HUSB":
                    husb = value
                elif tag == "WIFE":
                    wife = value
                elif tag == "CHIL":
                    kids.append(value)
            mdate, _ = event(fam, "MARR")
            h, w = xref_to_id.get(husb, ""), xref_to_id.get(wife, "")
            if h and w:
                rn += 1
                relations.append({"id": f"{P}.Rel.{rn:04d}", "entity_type": "relation",
                                  "person_a_ref": h, "relation": "married_to", "person_b_ref": w,
                                  "date": mdate, "source_file": src, "source_xref": fam["xref"],
                                  "confidence": "confirmed"})
            for kid in kids:
                c = xref_to_id.get(kid, "")
                for parent in (h, w):
                    if c and parent:
                        rn += 1
                        relations.append({"id": f"{P}.Rel.{rn:04d}", "entity_type": "relation",
                                          "person_a_ref": c, "relation": "child_of", "person_b_ref": parent,
                                          "date": "", "source_file": src, "source_xref": fam["xref"],
                                          "confidence": "confirmed"})

    def write(name, rows, fields):
        path = os.path.join(args.out, name)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {path}: {len(rows)} rows", file=sys.stderr)

    write("persons.csv", persons,
          ["id", "entity_type", "given_name", "family_name", "name_variants", "sex",
           "birth_date", "birth_year", "birth_place_ref", "death_date", "death_year",
           "death_place_ref", "access", "source_file", "source_xref", "source_uid",
           "source_ppexclude"])
    write("relations.csv", relations,
          ["id", "entity_type", "person_a_ref", "relation", "person_b_ref", "date",
           "confidence", "source_file", "source_xref"])
    write("places.csv",
          [{"id": pid, "entity_type": "place", "name": text, "wikidata_qid": "",
            "latitude": "", "longitude": "", "source_string": text}
           for text, pid in sorted(place_ids.items(), key=lambda kv: kv[1])],
          ["id", "entity_type", "name", "wikidata_qid", "latitude", "longitude", "source_string"])

    # Cross-file identity candidates — reported, never merged.
    if len(by_file) > 1:
        def key(r):
            return ((r["family_name"] or "").strip().casefold(),
                    (r["given_name"] or "").strip().casefold())

        buckets = defaultdict(list)
        for r in persons:
            if any(key(r)):
                buckets[key(r)].append(r)

        cands, cn = [], 0
        for (surn, givn), rows in sorted(buckets.items()):
            if len({r["source_file"] for r in rows}) < 2:
                continue
            for i, a in enumerate(rows):
                for b in rows[i + 1:]:
                    if a["source_file"] == b["source_file"]:
                        continue
                    ya, yb = a["birth_year"], b["birth_year"]
                    if ya and yb:
                        verdict = "same birth year" if ya == yb else f"birth years differ ({ya} vs {yb})"
                    else:
                        verdict = "no comparable birth year"
                    cn += 1
                    cands.append({"id": f"{P}.Cand.{cn:04d}", "person_a_ref": a["id"], "person_b_ref": b["id"],
                                  "name": f"{givn} {surn}".strip(),
                                  "a_source": a["source_file"], "b_source": b["source_file"],
                                  "a_birth": a["birth_date"], "b_birth": b["birth_date"],
                                  "signal": verdict, "decision": ""})
        write("candidates.csv", cands,
              ["id", "person_a_ref", "person_b_ref", "name", "a_source", "b_source",
               "a_birth", "b_birth", "signal", "decision"])
        if cands:
            print(f"\n{len(cands)} cross-file candidate pair(s) to adjudicate by hand.\n"
                  f"Fill the `decision` column with same / different / unsure.", file=sys.stderr)


if __name__ == "__main__":
    main()
