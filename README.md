# archival-data-modeling

A method for registering and modeling archives and collections as linked tables — and a Claude Code skill that applies it.

Developed by **Yael Netzer** and **Keren Shuster**, Center for Digital Humanities, Hebrew University. Applied across personal papers, grassroots collections, manuscript corpora, wall paintings, music collections and testimony archives.

Published in Netzer & Shuster, *Cataloging Personal Digital Archives*, and Netzer, Shuster & Keydar, *Living Archives of the Present* (EADH 2026).

---

## The claim

Institutional archives inherit order and provenance from the institution. Personal, family and grassroots collections have none: piles become archives after a death or when a movement dissolves — exactly when the knowledge needed to organize them is lost.

The available advice splits into two useless halves. One says *use a spreadsheet*, treated as the amateur option. The other says *use linked data and a repository system*, which needs vocabularies, a platform and usually a programmer.

**The split is false.** Three directives turn ordinary tables into a complete linked-data system:

1. **One table per class; a row is an instance of that class.**
2. **A column is either an attribute (a literal) or a property (a relation to another entity).**
3. **A property's value is another row.**

Once a cell can hold another row's identifier, the sheets are a graph — row = subject, column = predicate, linked cell = object resource. No platform, no code, no vocabulary decision up front. When a platform is eventually wanted, the model ports into it rather than being rebuilt.

The full method is in [`SKILL.md`](SKILL.md).

---

## Install as a Claude Code skill

```bash
git clone <this-repo> ~/.claude/skills/archival-data-modeling
```

Or copy the folder there by hand. Claude Code picks it up automatically and loads it whenever a task looks like archive modeling — designing fields, building a registration spreadsheet, preparing Omeka S templates, reasoning about provenance or identifiers. It can also be invoked directly as `/archival-data-modeling`.

For a project-scoped install, use `.claude/skills/` inside the project instead.

**Elsewhere:** skills are a Claude Code mechanism. For claude.ai, paste `SKILL.md` into a Project's custom instructions or attach it to a conversation — the YAML frontmatter is harmless there. For anything else, it is a plain Markdown document.

---

## Worked example

[`example/`](example/) holds six linked CSVs describing an invented family archive, and a validator:

```bash
cd example && python3 validate.py
# 6 tables, 28 entities, 38 links
# all references resolve
```

The validator resolves every `_ref` and `_refs` value and reports any that dangle. That the check is *possible* is the argument: six CSVs in a folder with verifiable referential integrity are a graph, not a pile of lists.

The example also demonstrates the parts that are easy to get wrong — the Document/File split, Class and Type as independent axes, a relationship table with its own properties, confidence as a column, and the difference between an empty cell and the string `unknown`. See [`example/README.md`](example/README.md).

---

## Recipes

Applications of the method to specific shapes of material.

- **[`recipes/genealogy-book-project.md`](recipes/genealogy-book-project.md) — start here for a multi-volume genealogical work.** The complete walkthrough: parse the GEDCOMs, reconcile the families, clean the places, record the mentions, generate the index, and what else the same tables give you.
- [`recipes/book-index.md`](recipes/book-index.md) — indexing a book. Why page numbers are *not* documents, the table shapes for mentions and kinship, and how a printed index falls out of the data.
  - `recipes/gedcom_to_tables.py` — GEDCOM → `persons.csv`, `relations.csv`, `places.csv`, plus a `candidates.csv` of possible cross-file duplicates. Dates are kept verbatim; identities are never merged automatically.
  - `recipes/apply_concordance.py` — applies the adjudicated decisions as a `same_as` column, deleting nothing and staying reversible.
  - `recipes/make_index.py` — generates the printed index from `mentions.csv`, with volume locators, conventional typography, and access-based exclusion.

---

## The three transferable commitments

1. Model the documentation event, not the file.
2. Create unique identifiers for every entity, on creation.
3. Encode rights and consent as metadata that travels with every derivative.

---

## Licence

Not yet chosen. Decide before making the repository public.
