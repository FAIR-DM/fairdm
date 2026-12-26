"""Keep the addresses of moved or removed pages working.

``conf.py`` sets ``redirects``, a dict from the document name a page used to have to the
document that now holds its content, both without the ``.md`` suffix::

    redirects = {
        "users/explanation/record-access": "users/datasets/access",
    }

After an HTML build, each old address gets a small page that forwards the browser to the new
one. A target that is not a document in the build, or an old name that is still a document,
is reported as a warning, so a build run with ``-W`` fails instead of publishing a broken
redirect.
"""

from __future__ import annotations

import html
import posixpath
from pathlib import Path

from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved</title>
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<meta name="robots" content="noindex">
</head>
<body>
<p>This page has moved to <a href="{url}">{url}</a>.</p>
</body>
</html>
"""


def check_redirects(app: Sphinx, env) -> None:
    """Warn about redirects whose target is missing or whose old page still exists."""
    for old, new in app.config.redirects.items():
        if new not in env.found_docs:
            logger.warning(
                "redirect from %r points to %r, which is not a document",
                old,
                new,
                type="redirects",
                subtype="missing-target",
            )
        if old in env.found_docs:
            logger.warning(
                "redirect from %r would replace a page that still exists",
                old,
                type="redirects",
                subtype="shadowed-page",
            )


def write_redirects(app: Sphinx, exception: Exception | None) -> None:
    """Write one forwarding page for each old address."""
    if exception is not None or app.builder.format != "html":
        return
    suffix = app.builder.out_suffix
    outdir = Path(app.builder.outdir)
    for old, new in app.config.redirects.items():
        target = app.builder.get_target_uri(new)
        url = posixpath.relpath(target, posixpath.dirname(old + suffix) or ".")
        path = outdir / (old + suffix)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(PAGE.format(url=html.escape(url, quote=True)), encoding="utf-8")


def setup(app: Sphinx) -> dict:
    app.add_config_value("redirects", {}, "html", types=[dict])
    app.connect("env-check-consistency", check_redirects)
    app.connect("build-finished", write_redirects)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
