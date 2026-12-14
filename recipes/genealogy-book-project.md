# A to Z: turning a multi-volume genealogy into a linked archive

A complete walkthrough for *Intertwining Generations* — four volumes of genealogical research, full family trees, built on four family GEDCOMs. Everything here generalises to any multi-volume work with people in it.

**Read this first, do nothing else, then come back.** The order matters more than the tooling.

---

## What you are actually building

The stated goal is an index. The index is the small half.

What the four GEDCOMs plus four volumes contain, once modelled, is a **knowledge graph of a family across generations** — who existed, who was related to whom, where they were, when, and where in the printed work each of them is discussed. An index is one view of that. So are a kinship network, a migration map, a timeline, and the question no index can answer: *who is in the family but barely in the book.*

The reason to do it in this order — model first, index second — is that the index falls out of the model for free, while a model cannot be recovered from an index.

---

## Before you start: three decisions

**1. Are the volumes available as text?** PDF with a text layer, Word, LaTeX, anything searchable. This single fact changes the effort by an order of magnitude: with text you can generate candidate mentions by matching the GEDCOM name list against the pages and have a human confirm them; without it, every mention is read and typed. Find out before planning anything.

**2. Who adjudicates?** Some questions have no answer in any file — *is the Riva on page 63 the same Riva as in the Weiss tree?* Only your grandmother knows, and that knowledge is not written down anywhere. Her time is the scarce resource; design the work so her attention goes only to questions nobody else can answer.

**3. What counts as "mentioned"?** Decide once, write it down, never revisit. A suggested vocabulary is below. The commonest failure in a project like this is a halfway change of convention in volume 3.

---

## Phase 0 — Setup

```bash
git clone https://github.com/yaeln/archival-data-modeling
cd archival-data-modeling
mkdir -p ~/gen/tables ~/gen/gedcoms          # put the four .ged files in gedcoms/
```

If you use Claude Code, also install the method as a skill so it is present in every session:

```bash
git clone https://github.com/yaeln/archival-data-modeling ~/.claude/skills/archival-data-modeling
```

Read [`SKILL.md`](../SKILL.md) once. It is short. The rest of this guide assumes the three directives.

---

## Phase 1 — Parse the GEDCOMs

```bash
python3 recipes/gedcom_to_tables.py ~/gen/gedcoms/*.ged --project Gen --out ~/gen/tables
```

You now have, without having read a page:

| File | What it holds |
|---|---|
| `persons.csv` | every individual, with name variants, dates, places, `source_file`, `source_xref` |
| `relations.csv` | `married_to` and `child_of`, from the FAM records |
| `places.csv` | every distinct `PLAC` string, deduplicated |
| `candidates.csv` | people who may be the same human in two different GEDCOMs |

**Sanity-check the counts against what your grandmother expects.** If a GEDCOM has 400 individuals and the converter reports 60, something is wrong with the file, not with her research.

> ⚠️ **The converter overwrites its output directory.** Once you begin hand-editing these tables, never re-run it over them. Re-run into a *fresh* directory and diff.

---

## Phase 2 — Reconcile the four families

This is the intellectual centre of the whole project, and it is the one thing four separate genealogies structurally cannot do for themselves.

Four family trees overlap: families marry. The same human appears in two researchers' GEDCOMs under two xrefs, with slightly different dates and spellings. **GEDCOM has no way to say *this `@I45@` and that `@I203@` are one person.*** Only a human does.

So the converter never merges. It reports:

```
id,person_a_ref,person_b_ref,name,a_source,b_source,a_birth,b_birth,signal,decision
Gen.Cand.0001,Gen.Per.0003,Gen.Per.0004,Ilse Hollander,hollander.ged,weiss.ged,4 SEP 1928,4 SEP 1928,same birth year,
```

Fill the `decision` column with `same`, `different`, or `unsure`. Then:

```bash
python3 recipes/apply_concordance.py --dir ~/gen/tables --dry-run   # look first
python3 recipes/apply_concordance.py --dir ~/gen/tables
```

This writes a `same_as` column pointing duplicates at one canonical row. **Nothing is deleted.** Both rows survive, each keeping its own source, so the fact that two researchers documented the same person independently stays visible — and the decision is reversible: clear the `decision`, run again, the links disappear.

Everything downstream resolves through `same_as`, so a mention recorded against either duplicate lands under one heading in the index.

**Do this before recording a single mention.** Every mention attached to the wrong one of two duplicates is a thing you will have to find again later.

Leave `unsure` as `unsure`. An honest unresolved identity is a finding; a guessed one is a fabrication that will be cited.

---

## Phase 3 — Clean the places

GEDCOM `PLAC` strings are free text and genealogists are inconsistent. Expect `Brno, Moravia, Czechoslovakia` and `Brno, Czechoslovakia` as two rows, plus literal junk like `Unknown`.

The converter deduplicates exact strings only, because merging them is a judgement. Fix `places.csv` by hand: set a canonical `name`, keep `source_string` untouched, delete nothing. Then reconcile against GeoNames or Wikidata — fill `wikidata_qid`, `latitude`, `longitude` — and the map is free later.

For a family that moved across the collapse of empires, note that place *names* changed under the people standing still. The `source_string` is historical evidence; the coordinate is the modern handle. Keep both.

---

## Phase 4 — Record the mentions

The only substantial manual work, and the thing that turns four books into an archive.

### The table

```
mentions.csv
id, subject_ref, volume, page, mention_type, chapter_ref, confidence, note
```

- **`subject_ref`** points at a person, a place *or* an event — one table serves all three, because identifiers carry their class (`Gen.Per.0003` vs `Gen.Pla.0002`).
- **`volume` is separate from `page`.** Locators print as `2:47–49`, and page runs never collapse across a volume boundary.
- **`mention_type`** — fix this list now and do not change it:

  `named` · `discussed` · `speaks` · `quoted` · `depicted` · `authored`

- **`confidence`** — `confirmed` / `reported` / `uncertain`. When unsure *which* person the text means, record the mention anyway with `uncertain` and put the literal words in `note`. Resolving it later is a query; recovering a mention you skipped means re-reading the volume.

### If the volumes are text

Generate candidates, do not type them. For each person in `persons.csv`, search every page for the surname and for each `name_variants` entry, and emit a provisional mention with `confidence: uncertain`. Then a human promotes, corrects or deletes.

Two things make this work far better than naive matching: GEDCOM usually carries **maiden names alongside married ones**, so you catch *Margarete Steiner* in volume 1 and *Margarete Hollander* in volume 3 as the same person; and the family is **closed and known**, so you are matching against a few hundred known names rather than doing open-world entity recognition.

Expect it to be wrong often. The value is that confirming a proposed mention takes seconds while finding one takes minutes.

### If the volumes are not text

One volume at a time, one entity type at a time. People first — they are the spine, and places tend to arrive attached to them.

### Working with your grandmother

Her irreplaceable contribution is **not** typing page numbers. It is the implicit knowledge: which Riva, whether these two Josefs are one man, why a name changed, who the unnamed woman in the photograph is.

Batch those questions. Keep a running list from the `note` column of uncertain mentions, and go through twenty at a time rather than interrupting per page.

---

## Phase 5 — Generate the index

```bash
python3 recipes/make_index.py --dir ~/gen/tables --out ~/gen/index.md
```

```
## People

Hollander, Ilse  **1:47–49**, 1:50, *3:112*, 3:113
Hollander, Josef  **2:12**
```

Bold is a main discussion, italic an illustration, plain a passing mention — conventional index typography, driven entirely by `mention_type`.

**Nobody maintains this file.** Regenerate it whenever the tables change; it cannot drift.

If your grandmother wants someone kept out of the printed index — living relatives, a sensitive branch — set `access` on their row in `persons.csv` and:

```bash
python3 recipes/make_index.py --dir ~/gen/tables --exclude-access family,restricted --out index-public.md
```

They stay in the model. The restriction travels with the record instead of depending on anyone remembering it.

### Check the graph holds

```bash
cp example/validate.py ~/gen/tables/ && (cd ~/gen/tables && python3 validate.py)
```

Every `_ref` resolves, or it names the ones that dangle.

---

## Phase 6 — What else the same tables give you

None of this needs new data collection:

- **Kinship network** — `relations.csv` is already an edge list. Feed it to NetworkX, Gephi or D3.
- **Co-occurrence network** — who appears on the same pages. For a book about *intertwining* generations this is close to the thesis, and it is a group-by over `mentions.csv`.
- **Migration map** — `places.csv` once reconciled, joined to birth and death places.
- **Timeline** — births, marriages, deaths, from dates already parsed. Mind the approximate ones; they are flagged by an empty `*_year` beside a populated `*_date`.
- **Coverage analysis** — people in the GEDCOM with no mentions at all, or one. *Who is in the family but barely in the book.* A three-line query, and probably the most interesting output of the whole exercise.
- **Cross-volume threads** — people who appear in three of the four volumes are, structurally, the connective tissue the title refers to.

---

## Dividing the work

| Who | What |
|---|---|
| **You** | Phases 0–3 and 5 entirely. The tooling, the parse, the place cleanup, the index generation, and anything in phase 6. |
| **Your grandmother** | The `decision` column in `candidates.csv`, and the batched `uncertain` questions from phase 4. Nothing else. |
| **Both** | The `mention_type` vocabulary, and what `access` means for living people. Decide these once, together, in writing. |

If the four volumes map roughly onto the four families, phase 4 splits cleanly and you can pilot a single volume end to end before committing to all four. **Do that.** A full pass over one volume will teach you more about the conventions than any amount of planning.

---

## What not to do

- **Do not make pages into documents.** A page is a locator. Mentions are relationships with their own properties; that is why `mentions.csv` exists. This is the one modelling decision that is expensive to undo.
- **Do not normalise dates.** `ABT 1943` stays `ABT 1943`. An approximate date silently rounded to a precise one is a fabricated fact, and in genealogy it propagates into other people's research.
- **Do not merge identities to tidy up.** Use `same_as` and keep both rows.
- **Do not re-run the converter over edited tables.** Fresh directory, then diff.
- **Do not retype a name, ever.** A mention points at an identifier. The name lives in exactly one cell.
- **Do not change the `mention_type` vocabulary mid-project.** If you must, re-pass the volumes already done.
- **Do not skip an uncertain mention.** Record it with `confidence: uncertain` and the literal text in `note`.

---

## Command reference

```bash
# 1. parse
python3 recipes/gedcom_to_tables.py ~/gen/gedcoms/*.ged --project Gen --out ~/gen/tables

# 2. reconcile  (after filling the `decision` column in candidates.csv)
python3 recipes/apply_concordance.py --dir ~/gen/tables --dry-run
python3 recipes/apply_concordance.py --dir ~/gen/tables

# 3. check
cp example/validate.py ~/gen/tables/ && (cd ~/gen/tables && python3 validate.py)

# 4. index
python3 recipes/make_index.py --dir ~/gen/tables --out ~/gen/index.md
python3 recipes/make_index.py --dir ~/gen/tables --exclude-access family,restricted --out ~/gen/index-public.md
```

---

## The one-paragraph version

Parse the four GEDCOMs into tables. Decide which people across the four families are the same human, and record that as `same_as` without deleting anything. Clean the place names. Then read the volumes and record one row per mention — person, volume, page, what kind of mention, how sure you are. The printed index is generated from that table and never maintained by hand. Everything else — the networks, the maps, the timeline, the question of who was left out — comes from the same four files, for free, because the model was built before the index rather than extracted from it.
