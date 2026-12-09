import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.resolve()
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings")
os.environ.setdefault("DJANGO_ENV", "development")
os.environ.setdefault("DATABASE_URL", "postgresql://username:password@hostname:5555/database_name")

sys.path.append(str(BASE_DIR / "tests"))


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
        "header_links_before_dropdown": 4,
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

exclude_patterns = [*exclude_patterns, "agents/**"]
extensions = [*extensions, 'sphinxcontrib.mermaid', 'sphinxcontrib.bibtex']

# The About pages cite their sources author-year in round brackets, as a paper does, and share
# one reference list on about/references.md.
import dataclasses  # noqa: E402

import sphinxcontrib.bibtex.plugin  # noqa: E402
from sphinxcontrib.bibtex.style.referencing import BracketStyle  # noqa: E402
from sphinxcontrib.bibtex.style.referencing.author_year import AuthorYearReferenceStyle  # noqa: E402

def _round_brackets() -> BracketStyle:
    return BracketStyle(left="(", right=")")


@dataclasses.dataclass
class _RoundAuthorYearStyle(AuthorYearReferenceStyle):
    bracket_parenthetical: BracketStyle = dataclasses.field(default_factory=_round_brackets)
    bracket_textual: BracketStyle = dataclasses.field(default_factory=_round_brackets)
    bracket_author: BracketStyle = dataclasses.field(default_factory=_round_brackets)
    bracket_label: BracketStyle = dataclasses.field(default_factory=_round_brackets)
    bracket_year: BracketStyle = dataclasses.field(default_factory=_round_brackets)


sphinxcontrib.bibtex.plugin.register_plugin(
    "sphinxcontrib.bibtex.style.referencing", "author_year_round", _RoundAuthorYearStyle
)
bibtex_bibfiles = ["refs.bib"]
bibtex_reference_style = "author_year_round"
bibtex_default_style = "plain"

# The API reference is large and slows every rebuild. A build with DOCS_SKIP_API=1,
# such as the live-reload server, leaves it out. Every other build includes it.
SKIP_API = os.environ.get("DOCS_SKIP_API") == "1"
if SKIP_API:
    exclude_patterns = [*exclude_patterns, "developers/reference/api/**"]
else:
    extensions = [*extensions, "autodoc2"]

# The Python API reference is generated from FairDM's docstrings into
# developers/reference/api/ on every build, so it is never edited by hand.
autodoc2_packages = [
    {
        "path": "../fairdm",
        "exclude_dirs": ["__pycache__", "migrations", "tests", "templates", "static"],
    }
]
autodoc2_output_dir = "developers/reference/api"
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
    r'http://localhost:\d+/',
    r'http://127.0.0.1:\d+/',
    r'https?://example\.(com|org|net)',
    # Ignore temporary or flaky external sites (add as needed)
    # Ignore sites that consistently fail or are slow
    r'https://unesdoc\.unesco\.org/.*',  # Returns 403 Forbidden
    r'https://docs\.fairdm\.org.*',  # DNS resolution fails (domain not registered yet)
    r'https://vocabularies\.example\.org.*',  # Example domain
    r'https://github\.com/.*/discussions.*',  # GitHub discussions may not be enabled
]

# Treat internal link failures as hard errors
linkcheck_allowed_redirects = {}

# External links: check but don't fail build (warnings only handled in CI)
linkcheck_timeout = 10  # Reduced from 30 to speed up checks
linkcheck_retries = 1  # Reduced from 2 to speed up checks
linkcheck_workers = 10  # Increased from 5 to parallelize better

# MyST Parser configuration for cross-references
myst_enable_extensions = [
    "colon_fence",      # Allow ::: fence style
    "deflist",          # Definition lists
    "html_image",       # Parse HTML img tags
    # "linkify",          # Auto-link URLs (requires linkify-it-py package)
    "replacements",     # Text replacements
    "smartquotes",      # Smart quotes
    "substitution",     # Variable substitutions
    "tasklist",         # Task lists with [ ] and [x]
]

myst_heading_anchors = 3  # Auto-generate anchors for H1-H3

epub_theme = html_theme
epub_title = "FairDM Documentation"
epub_author = "FAIR-DM"
epub_publisher = "FAIR-DM"
epub_copyright = "2023, FAIR-DM"
