### Removed

- `Contribution.get_update_url()`, which reversed a URL name nothing defines and raised `NoReverseMatch` whenever it was called. A record's credits are edited on its Contributors tab, at `fairdm.contrib.plugins.reverse(record, "contribution-list")`.
