### Fixed

- List and table pages with an autocomplete filter load django-tomselect's script once. The filter form no longer adds the script `base.html` already loads, which made it run twice.

### Removed

- `fairdm/templates/research_vocabs/base.html`, which loaded jsTree from a public CDN. It belonged to the `research_vocabs` app, which FairDM no longer installs, and no page extended it.
