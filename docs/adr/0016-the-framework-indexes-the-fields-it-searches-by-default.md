# ADR 0016 — The framework indexes the fields it searches by default

**Status:** accepted

## Decision

A registration declares which of its type's fields search covers. Where it declares none, search
covers the fields every record of its kind is searched by (`fairdm.core.searching.SearchFields`).

The framework indexes the text fields of its own models that it searches by default, and no
further. A field a model author names in `search_fields` is the author's to index, and the
documentation says so, with an example.

A declared path that names no field, or that resolves to a field a substring match cannot read, is
refused when the server starts rather than on the first search a visitor types.

## What is indexed

PostgreSQL runs a case-insensitive substring match (`icontains`) as
`UPPER(column::text) LIKE UPPER('%word%')`. An index on the bare column is never used for it. The
framework therefore adds a GIN index with trigram operators (`pg_trgm`) on exactly that expression,
through `fairdm.db.indexes.trigram_index`:

- the name of a sample, measurement, person and organisation;
- the local ID of a sample and of a measurement;
- the UUID of a sample and measurement, read as text;
- the alternative names of a person and an organisation, read as text;
- the value of a sample identifier.

A project's visibility and status carry ordinary B-tree indexes, because lists and permission
checks filter on them.

The extension is installed by the first of these migrations. It is a trusted extension from
PostgreSQL 13, so the database owner can create it; a database user who cannot must create it
beforehand.

A search matches a record when any one of its fields matches, so one field without an index makes
PostgreSQL read the whole table for the search however many of the others have one. That is why the
UUID and the alternative names are indexed although nobody types most of them. A project's and a
dataset's search is the exception named below.

## What is not indexed

- **The long description text** of a dataset (`descriptions__value`). A trigram index over free
  text is large and slow to maintain, so the dataset list's search reads the table.
- **Keywords** (`keywords__search_text`), which belong to another package's model.
- **Projects and datasets.** Their search matches the record's own name and UUID together with the
  value of its identifiers, which are on a table of their own. PostgreSQL cannot combine an index on
  one table with a match on a joined table in the same condition, so it uses no index on either
  table and reads the rows. Indexing those columns would cost every write and speed up nothing, so
  there are none. Ranked search (issue 881) is where that is changed. A project's visibility and
  status are the exceptions: they carry B-tree indexes.
- **A registration's own `search_fields`.** They are the author's to index.

## Why

**The declaration and the schema are the parts that cannot be retrofitted.** A better search
mechanism can be dropped in later over types that have already said what searching them means. It
cannot be dropped in over types that have not, and adding indexes to a populated portal is a
migration nobody wants to run.

**The matching itself is one mechanism serving every listing.** Ranking, tolerance of partial or
misspelled words, and search spanning more than one record type belong to that mechanism when it is
built. Building a lesser version of it per listing is how a portal ends up with two.

**Enforcing the index obligation would fire on correct code.** Refusing a registration over a
performance property means the framework rejecting a model that works. Stating the obligation in
the documentation puts it where the author making the decision will read it.

**Refusing a bad declaration at start-up rather than at search time** is the difference between a
misconfiguration the developer sees immediately and one a visitor finds. Searchability is a
question about a field's type: a substring match reads text, so a number, a boolean, a date or a
geometry is refused. It cannot be asked as a question about lookups, because Django registers
`icontains` on every field type there is.

## Consequences

Search behaviour is a property of a registration, readable from it without running anything.

A portal that adds a searchable field and no index gets a sequential scan, and that is the portal's
call to make. The framework does not prevent it.

A portal's database needs the `pg_trgm` extension, and the user that runs the migrations must be
able to create it.

Writing a record updates its trigram indexes, which costs more than a B-tree index does.
