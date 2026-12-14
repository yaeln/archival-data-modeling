# Worked example — a family archive in six tables

Six CSVs, 28 entities, 38 links, no platform. Together they are a graph.

```bash
python3 validate.py
# 6 tables, 28 entities, 38 links
# all references resolve
```

The data is invented. The point is the structure.

## Conventions

- **`id`** — every row carries one. `<project>.<Class>.<nnnn>`. Never reused, never renumbered.
- **`_ref` / `_refs`** — the column's values are identifiers of rows elsewhere. Singular for one link, plural for many. Any column *without* the suffix holds a literal.
- **`|`** — separates multiple identifiers inside one cell. Chosen because it does not occur in names.

That is the whole notation. Everything else is ordinary spreadsheet work.

## What to look at

**Directive 3, doing real work.** Follow a chain: `Fam.Fil.0001` is a scan of document `Fam.Doc.0001`, a letter whose creator is `Fam.Per.0002`, whose birthplace is `Fam.Pla.0001`. Four tables, one path, no duplication — and Josef Hollander's name appears exactly once in the entire archive.

**Document and File are different entities.** `Fam.Doc.0001` is one letter; `Fam.Fil.0001–0003` are its recto scan, verso scan and transcription. Conflating them is the error that makes a collection unmigratable later. Note that the transcription is a *file of the document*, not a separate document.

**Class and Type are independent axes.** Compare `Fam.Doc.0003` (a completed, stamped travel permit — `bibo:LegalDocument`, types `form|stamped`) with `Fam.Doc.0004` (the same blank form — `arkivo:Ephemera`, type `form`). Same physical genre, different act. One axis could not express this.

**Authorities are nodes.** `Fam.Per.0004` (Anna Weiss) has no birthplace and a `reported` confidence: she exists only because someone named her in a family account. She is still an entity, which is why `Fam.Rol.0005` can point at her — and why you could later ask what else mentions her.

**`roles.csv` is the hard case.** A person's involvement in an event is a *relationship with its own properties* — role, status, the date the status was asserted, the source, a confidence. It cannot live as a column in `persons.csv` (one person, many events) or in `events.csv` (one event, many people). It needs its own table, where a row **is** the relationship.

**Uncertainty is a column, not a value.** `confidence` carries `confirmed` / `reported` / `uncertain` from a controlled list. No question marks inside values, no "unknown" written into a name field.

**Empty means empty.** `Fam.Per.0003` has no death year because she is alive; `Fam.Per.0004` has no birthplace because it was never recorded. Neither says `unknown` — that string would be indexed, searched and counted as though it were data.

**Columns awaiting enrichment.** `wikidata_qid`, `latitude`, `longitude` in `places.csv` are empty by design. The columns exist first; reconciliation fills them later.

## Checking that it is really a graph

`validate.py` resolves every `_ref` and `_refs` value against the tables and reports any that dangle. That the check is *possible* is the point: these are not six lists that happen to sit in a folder — they are a graph with referential integrity, and the integrity is mechanically verifiable.

Break one deliberately and run it again:

```bash
sed -i '' 's/Fam.Pla.0002,confirmed/Fam.Pla.9999,confirmed/' persons.csv
python3 validate.py   # exits 1, names the dangling reference
```

## Porting it

| Here | Omeka S |
|---|---|
| one CSV file | one resource template (a class) |
| a row | an item |
| a column | a property from a vocabulary |
| a literal cell | a literal value |
| a `_ref` cell | a value of type **resource** — a link to another item |
| the `id` column | the identifier used to resolve those links on import |

Import in dependency order — `places`, `persons`, then `events`, `documents`, `files`, `roles` — so nothing points at a table that does not yet exist. Map each `_ref` column as a resource-linking property rather than as text, and the graph is rebuilt inside the platform rather than flattened into strings.

Vocabulary decisions happen *there*, at the end, when you already know what your properties are.
