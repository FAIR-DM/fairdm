### Fixed

- A CSV or TSV export no longer holds a cell a spreadsheet program would run as a formula. A cell that starts with `=`, `+`, `-`, `@`, a tab or a carriage return is written with a single quote in front, and a CSV or TSV import takes that quote off again, so an exported file imports back unchanged.
