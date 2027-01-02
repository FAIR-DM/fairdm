### Fixed

- A heading that is exactly a column's field name always matches that column, never another column whose label or alias normalises to the same words.
- Empty rows at the end of a spreadsheet no longer count toward the import's row limit.
- Excel exports write the cells of number columns as numbers.
- Undoing a later import of a record puts back the record's modification time too, so an earlier import of it can still be undone.
- An unfinished import is discarded 30 days after its last check, or after its upload when it was never checked, rather than 30 days after the upload.
- Legacy Excel (`.xls`) is no longer listed among the import formats, since the import pages never read it.
