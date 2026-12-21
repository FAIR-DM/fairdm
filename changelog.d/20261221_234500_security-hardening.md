### Changed

- `ALLOWED_HTML_ATTRIBUTES` is a dictionary from a tag to the attributes kept on it, rather than a list.

### Removed

- `fairdm.core.forms.BaseForm`, a form base class nothing used. Forms build on `fairdm.forms.ModelForm`.

### Security

- Markdown rendering keeps only the tags, attributes and link schemes in `ALLOWED_HTML_TAGS`, `ALLOWED_HTML_ATTRIBUTES` and `ALLOWED_URL_SCHEMES`. By default images and plain `http:` links are removed, so a description can no longer load an image from another server or link off HTTPS. Add `img` to `ALLOWED_HTML_TAGS` and its attributes to `ALLOWED_HTML_ATTRIBUTES` to allow images again.
- The `unit` filter returns plain text, and the quantity field widget no longer marks it safe, so a unit symbol is escaped in the unit list instead of inserted as HTML.
- A form's `Meta.help_text` is escaped before it is shown above the fields. To keep markup in it, pass it through `mark_safe`.
