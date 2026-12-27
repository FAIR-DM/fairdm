### Changed

- The autocomplete app moved from `fairdm.contrib.autocomplete` to `fairdm.autocomplete`, because the core's forms and filters are built on it. Change imports such as `from fairdm.contrib.autocomplete.fields import DatasetChoiceField` to `from fairdm.autocomplete.fields import DatasetChoiceField`. A portal that lists the app in `INSTALLED_APPS` itself lists `fairdm.autocomplete`. Its app label, URL names and templates are unchanged.
