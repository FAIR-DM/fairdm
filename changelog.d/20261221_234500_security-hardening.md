### Changed

- `ALLOWED_HTML_ATTRIBUTES` is a dictionary from a tag to the attributes kept on it, rather than a list.
- `SECURE_HSTS_PRELOAD` is off by default, because an entry on the browsers' preload list takes months to undo. Set `DJANGO_SECURE_HSTS_PRELOAD=True` to turn it on.
- `base.html` loads django-tomselect's script with `defer`, so it no longer holds up every page while it downloads. An autocomplete control drawn with a list's filters waits for it.

### Removed

- `fairdm.core.forms.BaseForm`, a form base class nothing used. Forms build on `fairdm.forms.ModelForm`.
- `SECURE_BROWSER_XSS_FILTER`, which Django no longer reads.

### Fixed

- `DJANGO_SECURE_HSTS_SECONDS` sets `SECURE_HSTS_SECONDS`. It was declared and never read, so the HSTS lifetime stayed at 60 seconds.
- An `ALLOWED_HOSTS` entry with a leading dot, such as `.example.org`, adds `https://*.example.org` to `CSRF_TRUSTED_ORIGINS` instead of the invalid `https://.example.org`.

### Security

- Markdown rendering keeps only the tags, attributes and link schemes in `ALLOWED_HTML_TAGS`, `ALLOWED_HTML_ATTRIBUTES` and `ALLOWED_URL_SCHEMES`. By default images and plain `http:` links are removed, so a description can no longer load an image from another server or link off HTTPS. Add `img` to `ALLOWED_HTML_TAGS` and its attributes to `ALLOWED_HTML_ATTRIBUTES` to allow images again.
- The `unit` filter returns plain text, and the quantity field widget no longer marks it safe, so a unit symbol is escaped in the unit list instead of inserted as HTML.
- A form's `Meta.help_text` is escaped before it is shown above the fields. To keep markup in it, pass it through `mark_safe`.
- The base images are rebuilt from the newest Python and operating-system packages and published as a patch release every Monday, and an image release is refused while the runtime image has a CRITICAL or HIGH vulnerability that has a fix.
- Breaking for portal images: the base images no longer contain pip. It was never used, since uv installs every package, and it carried old copies of msgpack, urllib3 and setuptools with known vulnerabilities. A portal Dockerfile that runs `pip install` installs with `uv pip install` or `uv sync` instead.
