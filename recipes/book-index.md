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
id,subject_ref,page,mention_type,chapter_ref,confidence,note
Gen.Men.00001,Gen.Per.0003,47,discussed,Gen.Cha.004,confirmed,
Gen.Men.00002,Gen.Per.0003,48,named,Gen.Cha.004,confirmed,
Gen.Men.00003,Gen.Pla.0002,47,named,Gen.Cha.004,confirmed,
Gen.Men.00004,Gen.Per.0007,112,depicted,Gen.Cha.009,confirmed,in the group photograph
Gen.Men.00005,Gen.Per.0011,63,named,Gen.Cha.005,uncertain,"""Aunt Riva"" — which Riva?"
```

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

- **Build `persons.csv` first, as you read.** Every new name gets a row immediately, even if all you know is the name. Merging duplicates later is easy; splitting a conflated person is not.
- **Record the mention even when the identity is unsure.** Set `confidence: uncertain` and write what the text actually said in `note`. Resolving it later is a query; recovering a mention you skipped means re-reading.
- **One pass per entity type is often easier than one pass for everything** — people first, then places.
- **Never retype a name.** The mention points at an identifier; the name itself lives in exactly one cell, in `persons.csv`.
- **The living have rights.** An `access` column on `persons.csv` — `public` / `family` / `restricted` — lets the author withhold someone from the printed index or the published version without deleting them from the model. The restriction travels; nobody has to remember it.
