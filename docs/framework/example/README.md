# The framework example

The framework guides, tutorial and how-to guides include these files, so each example on those
pages is code that runs. Everything here builds on the sediment cores portal in
`docs/portal-developers/example/`.

- `loans/` is the loans addon the pages build. It lends a portal's physical samples to the
  researchers who ask to borrow them, and it depends on no portal's own types.
- `cores/` is the sediment cores portal's second app, beside `sediments` in
  `docs/portal-developers/example/`. It holds what that portal writes against the framework, and
  imports `SedimentSample` from `sediments`: an import definition, a portal role, forms and queries
  for its own types.
- `guide_examples/` holds the code the guides show that is not part of the addon: claiming and
  crediting people, borrowing forms, records and places. It reaches into FairDM further than an
  addon may.
- `reference/` holds one module for each reference page, with the examples that page includes.
- `portal/` holds the portal's settings with the addon installed, the settings fragments the
  how-to guides change, and the templates and views that replace FairDM's on that portal.
- `tests/` checks that the code works with the current FairDM and that every value a page quotes
  is true. `tests/test_docs/test_framework_example.py` runs it with
  `tests/test_docs/framework_example_settings.py`.

Change the code here, not on the page, and the page follows.
