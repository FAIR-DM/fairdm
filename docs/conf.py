import logging
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.resolve()
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings")
os.environ.setdefault("DJANGO_ENV", "development")
os.environ.setdefault(
    "DATABASE_URL", "postgresql://username:password@hostname:5555/database_name"
)

sys.path.append(str(BASE_DIR / "tests"))

# The API reference imports fairdm, which loads the settings, and the test settings
# turn logging off. That would silence Sphinx's own warnings for the rest of the
# build, so a broken reference would pass -W. Load the settings now and turn logging
# back on.
from django.conf import settings  # noqa: E402

settings.INSTALLED_APPS  # noqa: B018 - loads the settings module
logging.disable(logging.NOTSET)


from fairdm_docs.conf import *  # type: ignore  # noqa: F403, E402

# Theme options: https://samueljennings.github.io/sphinx-daisyui/reference/options.html
html_show_sphinx = False
# Drops the empty sidebar column on the home page.
html_css_files = [*html_css_files, "landing.css"]
html_theme_options.update(
    {
        "logo": {
            "image_light": "_static/fairdm_light.svg",
            "image_dark": "_static/fairdm_dark.svg",
        },
        "header_links_before_dropdown": 5,
        # fairdm-docs adds a Changelog link to GitHub by default. The changelog is a
        # page of this site and sits in the More dropdown with the glossary and
        # contributing pages.
        "external_links": [],
        "navbar_align": "left",
        "navbar_end": ["version-switcher", "theme-switcher", "navbar-icon-links"],
        # version_match is the folder this build is published to. The publishing
        # workflow sets DOCS_VERSION, and a build without it is `latest`.
        "switcher": {
            "json_url": "https://docs.fairdm.org/switcher.json",
            "version_match": os.environ.get("DOCS_VERSION", "latest"),
        },
        # With this on, the build fetches json_url and warns when the site cannot be
        # reached.
        "check_switcher": False,
        "source_repository": "https://github.com/FAIR-DM/fairdm",
        "source_branch": "main",
        "source_directory": "docs",
        "icon_links": [
            {
                "name": "GitHub",
                "url": "https://github.com/FAIR-DM/fairdm/",
                "icon": "github",
            }
        ],
    }
)

exclude_patterns = [*exclude_patterns, "agents/**", "portal-developers/example/**"]

# Old addresses of pages that were merged into others. The published site and search results still
# link to them, so each one forwards to the section that now holds its content.
redirects = {
    "portal-developers/how-to/your-data-model/add-a-sample-type": "../../guides/sample-and-measurement-types.html#a-sample-type",
    "portal-developers/how-to/your-data-model/add-a-measurement-type": "../../guides/sample-and-measurement-types.html#a-measurement-type",
    "portal-developers/how-to/your-data-model/give-a-sample-or-measurement-type-its-own-overview-page": "../../guides/sample-and-measurement-types.html#a-page-of-its-own",
    "framework/explanation/sample-and-measurement-storage": "../../portal-developers/guides/sample-and-measurement-types.html#how-types-are-stored",
    "framework/explanation/how-a-measurement-reports-its-value": "../../portal-developers/guides/sample-and-measurement-types.html#how-a-result-is-shown",
    "framework/reference/data-model/model-fields": "../../../portal-developers/reference/model-fields.html",
}
extensions = [
    *extensions,
    "sphinxcontrib.mermaid",
    "sphinxcontrib.bibtex",
    "sphinx_reredirects",
    "builtin_annotations",
]

# The About pages cite their sources author-year in round brackets, as a paper does, and share
# one reference list on about/references.md.
sys.path.append(str(Path(__file__).parent / "_ext"))
import round_citations  # noqa: E402

bibtex_bibfiles = ["refs.bib"]
bibtex_reference_style = round_citations.NAME
bibtex_default_style = "plain"

# The API reference is large and slows every rebuild. A build with DOCS_SKIP_API=1,
# such as the live-reload server, leaves it out. Every other build includes it.
SKIP_API = os.environ.get("DOCS_SKIP_API") == "1"
if SKIP_API:
    exclude_patterns = [*exclude_patterns, "framework/reference/api/**"]
else:
    extensions = [*extensions, "autodoc2"]

# The Python API reference is generated from FairDM's docstrings into
# framework/reference/api/ on every build, so it is never edited by hand.
autodoc2_packages = [
    {
        "path": "../fairdm",
        "exclude_dirs": ["__pycache__", "migrations", "tests", "templates", "static"],
    }
]
autodoc2_output_dir = "framework/reference/api"
# The Python API page lists the modules itself, so autodoc2 writes no index page.
autodoc2_index_template = None
autodoc2_render_plugin = "myst"
autodoc2_hidden_objects = ["private", "dunder", "inherited"]

# Every release in the changelog has its own "Added", "Changed" and "Removed"
# headings, so section labels repeat on that page by design.
suppress_warnings = [
    "autosectionlabel.changelog",
    # autodoc2 reads an attribute declared twice in a class body, such as a
    # lookup Django registers on a field class, as a duplicate entry.
    "autodoc2.dup_item",
]

# mermaid_fullscreen = True
mermaid_d3_zoom = True

# # despite the fact that extensions is declared in docs/conf.py, and is definitely available here (see print(extensions)),
# # the build will not work without declaring the extensions variable here as well.
# extensions = [
#     "sphinx.ext.viewcode",
#     "sphinx.ext.duration",
#     # 'sphinx.ext.doctest',
#     "sphinx.ext.todo",
#     "sphinx.ext.githubpages",
#     "sphinx.ext.intersphinx",
#     "sphinx.ext.napoleon",
#     "sphinx.ext.autosectionlabel",
#     # "sphinx.ext.linkcheck",  # Not an extension - use `sphinx-build -b linkcheck` instead
#     "sphinx_copybutton",
#     "sphinxext.opengraph",
#     # "autodoc2",
#     # "sphinx_comments",
#     "myst_parser",
#     # "sphinx_tippy",
# ]

# Link checking configuration
linkcheck_ignore = [
    # Ignore localhost and example domains
    r"http://localhost:\d+/",
    r"http://127.0.0.1:\d+/",
    r"https?://example\.(com|org|net)",
    # Ignore temporary or flaky external sites (add as needed)
    # Ignore sites that consistently fail or are slow
    r"https://unesdoc\.unesco\.org/.*",  # Returns 403 Forbidden
    r"https://docs\.fairdm\.org.*",  # DNS resolution fails (domain not registered yet)
    r"https://vocabularies\.example\.org.*",  # Example domain
    r"https://github\.com/.*/discussions.*",  # GitHub discussions may not be enabled
]

# Treat internal link failures as hard errors
linkcheck_allowed_redirects = {}

# External links: check but don't fail build (warnings only handled in CI)
linkcheck_timeout = 10  # Reduced from 30 to speed up checks
linkcheck_retries = 1  # Reduced from 2 to speed up checks
linkcheck_workers = 10  # Increased from 5 to parallelize better

# MyST Parser configuration for cross-references
myst_enable_extensions = [
    "colon_fence",  # Allow ::: fence style
    "deflist",  # Definition lists
    "html_image",  # Parse HTML img tags
    # "linkify",          # Auto-link URLs (requires linkify-it-py package)
    "replacements",  # Text replacements
    "smartquotes",  # Smart quotes
    "substitution",  # Variable substitutions
    "tasklist",  # Task lists with [ ] and [x]
]

myst_heading_anchors = 3  # Auto-generate anchors for H1-H3

epub_theme = html_theme
epub_title = "FairDM Documentation"
epub_author = "FAIR-DM"
epub_publisher = "FAIR-DM"
epub_copyright = "2023, FAIR-DM"
