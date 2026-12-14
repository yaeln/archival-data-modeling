# Recipe: indexing a book

For building a back-of-book index — and rather more than an index — from a printed or typescript book. Written for a family memoir, but the shape holds for any book with people and places in it.

## The one modeling decision that matters

The tempting move is to make **pages** the documents. Resist it. A page is not an intellectual object; it is a *locator* — a position in the carrier. Model pages as entities and you get several hundred nearly-empty rows whose only property is their own number, while the thing you actually care about has nowhere to live.

What you are recording is a **mention**: *this person is named on this page*. That is a relationship with its own properties, and it gets its own table — the method's standard treatment for exactly this case.

**The mentions table is the index.** The printed index is one view of it.

## The tables

| File | A row is | Notes |
|---|---|---|
| `persons.csv` | a person | the authority file: one row per human being, ever |
| `places.csv` | a place | |
| `events.csv` | an event | weddings, emigrations, closures, moves |
| `chapters.csv` | a chapter or section | `first_page`, `last_page`; gives mentions a structural home |
| `figures.csv` | a photograph or document reproduced in the book | these *are* documents — with their own creators, dates and subjects |
| `mentions.csv` | **one occurrence of one entity on one page** | the index |
| `relations.csv` | one kinship or social tie between two people | what makes generations intertwine |

### `mentions.csv`

```
id,subject_ref,volume,page,mention_type,chapter_ref,confidence,note
Gen.Men.00001,Gen.Per.0003,2,47,discussed,Gen.Cha.004,confirmed,
Gen.Men.00002,Gen.Per.0003,2,48,named,Gen.Cha.004,confirmed,
Gen.Men.00003,Gen.Pla.0002,2,47,named,Gen.Cha.004,confirmed,
Gen.Men.00004,Gen.Per.0007,3,112,depicted,Gen.Cha.009,confirmed,in the group photograph
Gen.Men.00005,Gen.Per.0011,1,63,named,Gen.Cha.005,uncertain,"""Aunt Riva"" — which Riva?"
```

**`volume` is a separate column, not part of the page.** A multi-volume work locates by volume *and* page; keeping them apart means page runs still collapse correctly within a volume and never run across a volume boundary.

**One table serves every entity type.** `subject_ref` points at a person, a place or an event indifferently, because the identifier carries its own class: `Gen.Per.0003` and `Gen.Pla.0002` are self-describing. That is the informative-identifier rule paying for itself — no separate `person_mentions` / `place_mentions` tables, no polymorphic mess.

**`mention_type` is where an index becomes useful.** A controlled list, decided once:

`named` · `discussed` · `speaks` · `quoted` · `depicted` · `authored`

Your mother knows the difference between a name in a list and three pages about someone. An index that encodes it can set the main discussion in bold, the way good indexes do — and you can later ask *who is named often but never discussed*.

**`confidence` carries the uncertainty** that a memoir always produces. `uncertain` with a note in the `note` column, never a question mark inside the name.

### `relations.csv`

```
id,person_a_ref,relation,person_b_ref,source,confidence
Gen.Rel.0001,Gen.Per.0003,child_of,Gen.Per.0001,p.12,confirmed
Gen.Rel.0002,Gen.Per.0003,married_to,Gen.Per.0004,p.31,confirmed
Gen.Rel.0003,Gen.Per.0009,sibling_of,Gen.Per.0003,family account,reported
```

Independent of the mentions table and far more valuable: this is the family graph. Note `source` — a page reference, or "family account", or "told to me by X". Where a claim comes from is part of the claim.

## Starting from GEDCOM

> If the research lives in **one** database rather than several files, identities are already reconciled and the cross-file step below does not apply. See [`genealogy-book-project.md`](genealogy-book-project.md) for that case worked end to end.


If the research already exists as GEDCOM — as genealogical work usually does — **the authority file is not something you build. You already have it.** GEDCOM carries every individual with a stable xref, names, dates, places, and the full parent/child/spouse structure. That is `persons.csv`, `relations.csv` and most of `places.csv`, for free.

This reverses the workflow. Instead of reading the book and typing names as you meet them:

```bash
python3 recipes/gedcom_to_tables.py *.ged --project Gen --out ./tables
```

```
persons.csv     every individual, with name variants, dates and places
relations.csv   married_to and child_of, derived from the FAM records
places.csv      every distinct PLAC string, deduplicated
candidates.csv  people who may be the same human in two files
```

Then the only work left is `mentions.csv` — and even that gets easier, because you now hold every name the book might use. GEDCOM usually records maiden names alongside married ones, which is exactly what you need when the text says *Margarete Steiner* on page 12 and *Margarete Hollander* on page 240.

### What the converter will not do, deliberately

**It does not normalise dates.** `ABT 1943` and `BET 1903 AND 1906` are copied verbatim into `birth_date` / `death_date`; the `*_year` column is filled only when a single unambiguous four-digit year is present. An approximate date silently rounded into a precise one is a fabricated fact.

**It does not merge people across files.** Separate family GEDCOMs will overlap — families marry, and the same human appears in two researchers' files under two xrefs. GEDCOM has no way to say *this `@I45@` and that `@I203@` are one person*; only you do. So the converter assigns each file's individuals their own identifiers and writes `candidates.csv`:

```
id,person_a_ref,person_b_ref,name,a_source,b_source,a_birth,b_birth,signal,decision
Gen.Cand.0001,Gen.Per.0003,Gen.Per.0004,Ilse Hollander,hollander.ged,weiss.ged,4 SEP 1928,4 SEP 1928,same birth year,
```

Fill in `decision` — `same` / `different` / `unsure` — and that file becomes the concordance between the four families. **It is the most valuable thing the method adds to the GEDCOM data**, because it is the one fact four separate genealogies cannot express and the book almost certainly depends on.

**It keeps provenance.** Every row carries `source_file` and `source_xref`, so any value traces back to the GEDCOM it came from, and a correction can be pushed back to the right researcher.

### Expect to clean places

GEDCOM `PLAC` strings are free text, and genealogists are inconsistent. A real run will produce `Brno, Moravia, Czechoslovakia` and `Brno, Czechoslovakia` as two places, and literal junk like `Unknown` as a third. The converter deduplicates exact strings only — merging them is a judgement, so it leaves them for you, with the original in `source_string`. Reconcile against GeoNames or Wikidata and the map comes free.

## Generating the index

`make_index.py` reads `persons.csv` and `mentions.csv` and writes a printable index — alphabetical by family name, page runs collapsed (`47–49`, not `47, 48, 49`), main discussions in bold.

```bash
python3 recipes/make_index.py --dir ./gen-archive --out index.md
```

That the index *falls out* is the point. Nobody maintains it; it is regenerated whenever the mentions table changes, and it can never drift out of step with the data.

## What else falls out of the same tables

- **Co-occurrence** — people appearing on the same pages. For a book about intertwining generations, that network is close to the thesis.
- **The family graph** — from `relations.csv`, independent of who shares a page.
- **A map** — from `places.csv` once reconciled against Wikidata or GeoNames.
- **A timeline** — from `events.csv`.
- **Who is thin** — someone mentioned twice who deserved a chapter. The index cannot ask this; the table can.
- **Figure credits** — from `figures.csv`, with photographers and dates properly attributed.

## Practical notes for working through a book

- **If you have GEDCOM, start there** (above) — `persons.csv` arrives built. Without it, build `persons.csv` as you read: every new name gets a row immediately, even if all you know is the name. Merging duplicates later is easy; splitting a conflated person is not.
- **Adjudicate `candidates.csv` early.** Every mention you record against the wrong one of two duplicate people has to be found again later.
- **Record the mention even when the identity is unsure.** Set `confidence: uncertain` and write what the text actually said in `note`. Resolving it later is a query; recovering a mention you skipped means re-reading.
- **One pass per entity type is often easier than one pass for everything** — people first, then places.
- **Never retype a name.** The mention points at an identifier; the name itself lives in exactly one cell, in `persons.csv`.
- **The living have rights.** An `access` column on `persons.csv` — `public` / `family` / `restricted` — lets the author withhold someone from the printed index or the published version without deleting them from the model. The restriction travels; nobody has to remember it.
