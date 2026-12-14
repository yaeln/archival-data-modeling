---
name: archival-data-modeling
description: A method for registering and modeling archives and collections as linked tables. Apply whenever helping to design, register, catalogue, model, or migrate any archive, collection, personal papers, family material, photo or music collection, research corpus, or documentation project — including choosing fields, building spreadsheets, preparing Omeka S templates, or reasoning about provenance, identifiers, consent, or what a record should contain.
---

# Archival data modeling — the method

Developed by Yael Netzer and Keren Shuster (Center for Digital Humanities, Hebrew University), applied across personal papers, grassroots collections, manuscript corpora, wall paintings, music collections and testimony archives. Published in Netzer & Shuster, *Cataloging Personal Digital Archives*, and Netzer, Shuster & Keydar, *Living Archives of the Present* (EADH 2026).

*(Portable version — the same method, without the project-specific working notes.)*

## The problem it answers

Institutional archives inherit order and provenance from the institution. Personal, family, grassroots and crisis-born collections have no institution: piles become archives after a death or when a movement dissolves — exactly when the knowledge needed to organize them is lost. Provenance and order must therefore be **registered explicitly**, by people who are usually not professional archivists, without a platform, and often while material is still arriving.

## The founding claim

**Digitization produces a model of the world, not a copy.** A model is made of choices; choices are made whether or not consciously; and **what is not given explicit expression will not be findable.** Every field name and every decision to record or not record is an epistemological act. *Data modeling is an ethical practice.*

## Three directives

1. **One table per class; a row is an instance of that class.** A person, a place, an event, a document, a recording, a file — an entity, not a record or a line of a list.
2. **A column is either an attribute or a property.** An *attribute* is descriptive data belonging to the entity itself (date, duration, title). A *property* is a relation to another entity (creator, mentioned-in, part-of). Teach this distinction hardest; beginners collapse it constantly by writing a creator's name as text instead of linking to a person.
3. **A property's value is another row.** A cell may hold the identifier of an entity in another table. Once it can, the sheets are a **graph** — literally linked data (row = subject, column = predicate, linked cell = object resource) — with no platform, no code, and no vocabulary decision up front.

## Identifiers are the mechanism, not hygiene

- Every table has an ID column; every row has one.
- **Informative, not bare sequence numbers**: `<project>.<Class>.<nnnnn>` — e.g. `Smith.Photo.00142`. Readable by eye; collision-free when two datasets meet.
- Never reused, never renumbered.
- **The identifier is the only thing about a record that never changes** (titles get re-edited, names respelled or changed on marriage, files renamed on export). It is what lets a mistake be fixed in one place.
- In practice, data validation shows human-readable **titles** in the cell while the identifier travels underneath — syntactic sugar, not a change to the model.

## Generic core, domain extension

The same classes recur across every collection: **Person · Location · Document · File · Event · Organization**, with relations `creator`, `mentioned`, `partOf`, `hasType`. Everything domain-specific (melody, painting, room, recipe, instrument, letter) is an extension of that core. Keep **Document** (the intellectual object) and **File** (its digital carrier) separate — one document can have many files.

Person, Location and Organization tables **are authority files** — produced as a by-product of modeling, and linkable outward to VIAF, Wikidata, GeoNames. They are **nodes in a network, not dropdown lists**: only then can you ask which items mention the same person, or who was in the same place on the same day.

## Class and Type — two independent axes

**Class** = what the document *is for*, its act or function, drawn from published ontologies (`arkivo:`, `bibo:`, `dctype:`): Certificate, Communication Document, Ego Document, Ephemera, Legal Document… One per document.
**Type** = what it *is* in form, its genre, from genre-form vocabularies (Library of Congress Genre/Form, SAA dictionary, Wikidata): table, serial, printed form, brochure… Several per document.

A blank official form is Ephemera; completed and signed, the same form is a Legal Document. The form did not change — the act did. This is diplomatics, not filing.

## Explicit vs implicit — what registration is for

**Registration supplies what the document cannot supply about itself.** A transcript saying a place name cannot know whether it means the village or the army base of the same name; a person who was there knows; a machine can guess but cannot know. Deciphering and situating are different operations, and only the first is inside the object.

*Let the machine derive what the object contains; register what it does not.*

Provenance is the archival name for what the object doesn't carry; implicit knowledge is the computational name. They are one idea.

## Supporting rules (consequences of the directives)

- One kind of information per cell; separate given name from family name.
- One kind of information per column, consistently down its length.
- Explicit separators for multi-valued cells (`|`), never natural-language "and" or bare commas.
- Standardize dates.
- **Prefer an empty cell to "unknown."** Uncertainty goes in its own confidence column with a controlled vocabulary.
- Distinguish kinds of absence: not yet known / known not to exist / deliberately withheld.
- Controlled vocabularies over free text wherever a value recurs.
- Generate human-readable titles *from* structured fields (`⟨type⟩ by ⟨author⟩ ⟨date⟩`), not the reverse.
- Keep narrative description (abstract, summary) **beside** the structured fields, never instead of them — retrieval rests on fields; the narrative carries the owner's voice.

## Hard cases

- **Categories change and must not be overwritten.** When a status is corrected, the earlier row stays, with its source and date. Recategorization without erasure — what was believed, and when, is part of the record.
- **Relationships with their own properties** (a person's role at an event, with a status and a date) get their own table — a row per relationship.
- **Consent and rights are part of the model.** Access rights are properties on the entity and **propagate to every derivative** — raw, edited, transcript, translation, index — under a tiered scheme (public / restricted-research / closed). Material withheld is recorded along with the reason.
- **Derivations are `part-of` their source.** A translation is not an independent item; it is the work in another language, and it inherits the source's rights and provenance.

## Platform last

Build the model in sheets first; choose vocabulary and platform afterwards, when you already know what your properties are. **Omeka S** is a good realization (resource templates = classes, items = rows, properties from vocabularies, values of type *resource* = links); CSV import in dependency order rebuilds the graph. Platforms churn; the model survives because it was never inside one.

Search over the result must be **faceted**, not only semantic/RAG: a language model answers questions, but only fields tell you what exists — and what is missing.

## Reading existing catalogues

The method runs in both directions. Legacy catalogue exports (MARC authority files, library or museum dumps) parse directly into Person/Location/Organization tables; free-text note fields are promoted into properties with the original prose retained beside them.

**Fill-rate analysis reveals the de facto model** — a standard describes what *may* be recorded; only counting shows what an institution actually records. Value and fill rate are not the same thing: a field filled in 2% of records may be the most important one.

## The three transferable commitments

1. **Model the documentation event, not the file.**
2. **Create unique identifiers for every entity, on creation.**
3. **Encode rights and consent as metadata that travels with every derivative.**

## How to apply this

- **Ask what already exists** before designing anything — old spreadsheets, folder conventions, a shoebox order, someone's memory. The existing arrangement is evidence.
- **Draw the entity types and their relations before opening a spreadsheet.** The test: can every relation be expressed as one table's column holding another table's identifier?
- **Use the person's own material as examples.** Do not invent sample data; invented examples are too clean and teach the wrong lessons.
- **Start with the generic core and extend it** — resist designing a bespoke schema from scratch.
- **Expect the purpose to move.** A new entity type is a new sheet; a new property is a new column; nothing already recorded is invalidated. That tolerance is the point.
