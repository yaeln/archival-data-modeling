# A to Z: *Intertwining Generations* as a linked archive

Four volumes, eleven families, one genealogical database of 19,051 people. This guide describes the actual project; it generalises to any multi-volume genealogical work.

**Read it through once before doing anything.** The order matters more than the tooling, and one phase can make another unnecessary.

---

## What you are actually building

The stated goal is an index. The index is the small half.

What the database plus the four volumes contain, once modelled, is a **knowledge graph of eleven intertwined families across four centuries** — who existed, who married whom, where they were, when, and where in the printed work each is discussed. An index is one view of it. So are the kinship network, the migration map, the timeline, and the question no index can answer: *who is in the family but barely in the book.*

Model first, index second — because the index falls out of the model for free, and a model cannot be recovered from an index.

---

## What you have

**`hacohen20261214.ged`** — despite the filename, this is the whole database, not one family. Exported from Legacy 9.0.

| | |
|---|---|
| Individuals | 19,051 |
| Families (FAM records) | 6,929 |
| Distinct surnames | 4,123 |
| Births spanning | 1570 – 2026 |
| Connected components | 83 — but **18,262 people sit in one**; 48 are unconnected singletons |

That last row matters: this is **one tree**, already reconciled. The eleven families are branches of a single identity space, not four separate files to be merged. Whatever cross-family identity work exists was done inside Legacy over many years.

### The eleven families, by volume

| Volume | Families | Starts at page |
|---|---|---|
| **I** | HaCohen · Pappe · Kachurin/Katzurin | 1 · 141 · 289 |
| **II** | Stawski · Wulf Yitschak Pappe branch · Rosenman | 3 · 65 · 193 |
| **III** | Himmelfarb · Kupperman/Finzi · Teperberg · Feder | 3 · 97 · 149 · 253 |
| **IV** | Shwartz/Schwartz, then Glossary and Bibliography | 3 · 345 · 353 |

**Page numbers restart in every volume.** Page 193 is Rosenman in Volume II and something else in Volume I. `volume` is therefore a required column, not a convenience — locators print as `2:193`.

Each family also has its own Appendix section.

---

## Phase 0 — Find the index that may already exist

Volume I's acknowledgements record that *"Gilboa, my niece Rachel Sasson's husband, created a comprehensive digital index for both versions of the book."*

**Chase this before recording a single mention.** If it exists in any structured form — a spreadsheet, an InDesign index, a Word concordance — it may already be most of `mentions.csv`, turning phase 4 from months of reading into a conversion. Ask also what *"both versions"* means; if there is a Hebrew edition, its page numbers differ and the mentions table needs an edition column too.

---

## Phase 1 — Parse the GEDCOM

```bash
python3 recipes/gedcom_to_tables.py hacohen20261214.ged --project IG --out ~/ig/tables
```

Verified on the real file:

```
19051 individuals, 6929 families
persons.csv    19051 rows
relations.csv  30963 rows   (25,010 child_of + 5,953 married_to)
places.csv      1400 rows
```

`validate.py` over the result: **51,414 entities, 71,846 links, all references resolve.**

No `candidates.csv` is produced, because there is only one source file — the cross-file reconciliation phase does not apply here.

### What the converter keeps, and why

- **`source_uid`** — Legacy writes a stable `_UID` on every individual, and all 19,051 are distinct. Unlike the `@I…@` xref, this survives re-export after your grandmother edits her database. **It is the durable join key between her working file and these tables.**
- **`source_xref`** — the xref as exported, for tracing a row back to this specific export.
- **`source_ppexclude`** — 12,328 individuals carry Legacy's `_PPEXCLUDE` tag. The converter records its presence and assumes *nothing* about its meaning. It is most likely "exclude from the Potential Problems report", which is about data checking, not privacy — but confirm with her before anyone treats it as either.
- **Dates verbatim.** 12,124 people have a birth date; 536 of those are too approximate for an unambiguous year (`ABT 1861`, `BET 1903 AND 1906`). Those keep the raw string and leave `birth_year` empty. An approximate date silently rounded into a precise one is a fabricated fact, and in genealogy it propagates into other people's research.

> ⚠️ **The converter overwrites its output directory.** Once you edit these tables by hand, re-run only into a fresh directory, then diff.

---

## Phase 2 — Connect the book to the database

This replaces cross-file reconciliation, and it is the intellectual centre of the project.

The book and the GEDCOM are two descriptions of the same people, with **no identifier in common**.

**The book uses d'Aboville descendant numbering.** From the Reader's Guide: `1.2.1.1` is the first child of `1.2.1`. Crucially — *"individuals in different chapters may have been assigned the same number, but duplications never occur within the same chapter."* The numbers are unique **per family, not per book**.

**So the project identifier should be the family prefix plus the printed number:**

```
Schwartz.4.2.5        HaCohen.1.3        Rosenman.2.1.4
```

Globally unique, already in print, and readable in both directions — a reader goes from page to data and back. Your grandmother arrived at the method's informative-identifier rule independently, decades ago; use hers rather than inventing one.

That gives `persons.csv` a `book_id` column, and the work of phase 2 is filling it. Suggested approach:

1. **Chapter by chapter**, because d'Aboville numbers are scoped to a chapter anyway.
2. Match on **surname + given name + birth year**, which will resolve the large majority automatically.
3. Leave the rest for a human. Name spellings differ deliberately (below), and many early people have no dates at all.
4. A person in the book with no GEDCOM row, or vice versa, is itself a finding worth reporting back to her.

**Do this before recording mentions.** A mention attached to the wrong person is a thing you have to find again later.

---

## Phase 3 — Clean the places

1,400 distinct `PLAC` strings. Legacy also emits 1,635 `_PLAC_DEFN` records, which may carry her own place definitions — worth examining before hand-editing.

Expect variants of one town, and literal junk. Set a canonical `name`, never touch `source_string`, delete nothing. Then reconcile against GeoNames or Wikidata to fill `wikidata_qid`, `latitude`, `longitude`, and the map comes free.

For families who moved across the collapse of empires, note that place *names* changed under people standing still. The `source_string` is historical evidence; the coordinate is the modern handle. Keep both.

---

## Phase 4 — Record the mentions

The substantial manual work — unless phase 0 found an existing index.

```
mentions.csv
id, subject_ref, volume, page, mention_type, chapter_ref, confidence, note
```

- **`subject_ref`** points at a person, place *or* event — one table serves all three, because identifiers carry their class.
- **`volume` separate from `page`**, for the reasons above.
- **`mention_type`** — fix this list now and never change it mid-project:

  `named` · `discussed` · `speaks` · `quoted` · `depicted` · `authored`

- **`confidence`** — `confirmed` / `reported` / `uncertain`. When unsure *which* person the text means, record it anyway as `uncertain` with the literal words in `note`. Resolving later is a query; recovering a skipped mention means re-reading the volume.

### The typography already encodes some of this

The Reader's Guide specifies that **bold** marks a genetically related family member or a child adopted by both parents; **regular type** marks a child adopted by a relative whose biological parents are not family; **bold on first appearance** marks someone cited as a source; **brackets** add a spouse's surname where no definitive surname exists, *"to facilitate indexing"*.

If the PDFs carry formatting through extraction, some of `mention_type` can be derived rather than judged. Worth testing on one chapter before committing to a method — Volume I is 450 pages and 194 MB, so the text layer is there but image-heavy.

### Working with your grandmother

Her irreplaceable contribution is **not** typing page numbers. It is the knowledge written down nowhere: which Riva, whether these two Josefs are one man, why a name changed, who is unnamed in a photograph.

Batch those questions from the `note` column of uncertain mentions and work through twenty at a time, rather than interrupting per page.

---

## Phase 5 — Generate the index

```bash
python3 recipes/make_index.py --dir ~/ig/tables --out ~/ig/index.md
```

```
Schwartz, Meshulam Feivish   **4:60–82**, 4:84, *4:179*
```

Bold is a main discussion, italic an illustration, plain a passing mention — conventional index typography, driven entirely by `mention_type`. Runs collapse within a volume and never across one.

**Nobody maintains this file.** Regenerate it whenever the tables change; it cannot drift.

---

## Phase 6 — What the same tables give you for free

- **Kinship network** — `relations.csv` is already a 30,963-edge list. NetworkX, Gephi, D3.
- **Co-occurrence network** — who shares pages. For a book called *Intertwining Generations*, this is close to the thesis, and it is a group-by over `mentions.csv`. The family-connections chart in the front matter is the hand-drawn version of exactly this.
- **Migration map** — places reconciled, joined to birth and death places, across the Pale of Settlement and out of it.
- **Timeline** — 1570 to 2026, with approximate dates honestly flagged.
- **Coverage analysis** — people in the database with no mentions, or one. *Who is in the family but barely in the book.* Three lines of SQL, and probably the most interesting output of the whole exercise.
- **Cross-volume threads** — people appearing in three or four volumes are, structurally, the connective tissue the title names.

---

## Data-quality findings, for her

Worth passing to your grandmother; none are urgent, all are easy while she still has Legacy open.

- **424 placeholder surnames**: 244 `Unknown`, 146 `Not Known`, 30 `?`, 4 `Not known`. These are literal strings in the surname field, so they sort together and get counted as a family. They should be empty. The case difference between `Not Known` and `Not known` shows the convention drifted over time.
- **48 individuals connected to nobody** — deliberate placeholders, or data loss?
- **Spelling variants are deliberate, not errors.** The Reader's Guide is explicit: *"we have adhered to the spelling preference provided to us by the individual or his/her relatives."* Shvartz / Shwartz / Schwartz, Kachurin / Katzurin, Kupperman / Finzi. Link them as variants of one family name for indexing; **never normalise them away.**
- **~7,649 individuals born 1935 or later with no death record** — probably living. Before anything is published, she needs to decide what `access` means for them. The `access` column is deliberately left empty by the converter rather than guessed.

---

## Dividing the work

| Who | What |
|---|---|
| **You** | Phases 1, 3, 5 and 6 entirely; the matching pass in phase 2. |
| **Your grandmother** | Adjudicating phase 2 matches the machine could not resolve; the batched `uncertain` questions from phase 4; the `access` decision for living people. |
| **Both, once, in writing** | The `mention_type` vocabulary, and what `access` means. |

**Pilot one family end to end before committing to eleven.** Katzurin is a good candidate — 86 GEDCOM records, Volume I, bounded. A full pass over one family will teach you more about the conventions than any amount of planning.

---

## What not to do

- **Do not make pages into documents.** A page is a locator; mentions are relationships with their own properties. This is the one modelling decision that is expensive to undo.
- **Do not normalise dates.** 536 of them are deliberately approximate.
- **Do not normalise the spelling variants.** They are her research findings.
- **Do not invent an identifier scheme.** The d'Aboville numbers are already in print.
- **Do not interpret `_PPEXCLUDE`** until someone confirms what Legacy means by it.
- **Do not re-run the converter over edited tables.** Fresh directory, then diff.
- **Do not retype a name, ever.** A mention points at an identifier; the name lives in exactly one cell.
- **Do not change `mention_type` mid-project.**
- **Do not skip an uncertain mention.** Record it with `confidence: uncertain` and the literal text in `note`.

---

## Command reference

```bash
# parse
python3 recipes/gedcom_to_tables.py hacohen20261214.ged --project IG --out ~/ig/tables

# check
cp example/validate.py ~/ig/tables/ && (cd ~/ig/tables && python3 validate.py)

# index
python3 recipes/make_index.py --dir ~/ig/tables --out ~/ig/index.md
python3 recipes/make_index.py --dir ~/ig/tables --exclude-access family,restricted --out ~/ig/index-public.md
```

`apply_concordance.py` is not needed for this project — it exists for the multi-GEDCOM case, where identities must be reconciled across files.

---

## The one-paragraph version

Find out whether the digital index already exists. Parse the GEDCOM into tables — that part is done and verified. Then connect the book to the database by filling in each person's printed d'Aboville number, family by family, since that is the identifier your grandmother already uses and it is already in print. Clean the place names. Then record one row per mention: person, volume, page, what kind of mention, how sure you are. The printed index is generated from that table and never maintained by hand. Everything else — the networks, the maps, the timeline, the question of who was left out — comes from the same files for free, because the model was built before the index rather than extracted from it.
