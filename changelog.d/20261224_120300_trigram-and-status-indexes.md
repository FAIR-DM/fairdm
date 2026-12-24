### Changed

- Searching names, local IDs, UUIDs, alternative names and identifier values reads trigram indexes instead of every row, and projects have indexes on `visibility` and `status`. The migrations install PostgreSQL's `pg_trgm` extension, so the database user that runs them must be able to create it (the database owner can, from PostgreSQL 13), or the extension must be created beforehand with `CREATE EXTENSION pg_trgm`. A registered type's own `search_fields` are not indexed. `fairdm.db.indexes.trigram_index` builds the index for a field of your own.
