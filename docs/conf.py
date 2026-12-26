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


from fairdm_docs.conf import *  # type: ignore  # noqa: E402

# Theme options: https://samueljennings.github.io/sphinx-daisyui/reference/options.html
html_show_sphinx = False
# The favicon is the official one from assets/logo/. fairdm-docs would otherwise use its own.
html_favicon = str(BASE_DIR / "assets" / "logo" / "fairdm-symbol-favicon.svg")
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

exclude_patterns = [
    *exclude_patterns,
    "agents/**",
    "portal-developers/example/**",
    "framework/example/**",
]

extensions = [
    *extensions,
    "sphinxcontrib.mermaid",
    "sphinxcontrib.bibtex",
    "builtin_annotations",
    "redirects",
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
    # These reference pages give each class's methods an entry of their own, and
    # classes on one page share method names, such as each overview's get_details.
    "autosectionlabel.framework/reference/contribution-levels-and-record-access",
    "autosectionlabel.framework/reference/contributor",
    "autosectionlabel.framework/reference/overview-plugins",
    "autosectionlabel.framework/reference/plugins",
    "autosectionlabel.framework/reference/table-schema",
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

# Old addresses of moved or removed pages forward to the page that holds their content now,
# so links from search results and other sites keep working. See docs/_ext/redirects.py.
redirects = {
    # docs/users/
    "users/tutorial": "users/tutorial/index",
    "users/collections": "users/lists-and-search",
    "users/read-a-records-metadata-in-another-format": "users/metadata-formats",
    "users/set-up-your-profile": "users/account/profiles",
    "users/your-identity": "users/account/your-identity",
    "users/account/account-centre": "users/account/account-center",
    "users/account/sign-up": "users/account/create-your-account",
    "users/account/create-an-account": "users/account/your-account",
    "users/account/claim-your-profile-with-orcid": "users/account/profiles",
    "users/account/edit-your-profile": "users/account/profiles",
    "users/account/edit-an-organizations-profile": "users/community/organizations",
    "users/account/edit-organization": "users/community/edit-organization",
    "users/account/organization": "users/community/organization-page",
    "users/community/people": "users/community/people-list",
    "users/community/review-requests": "users/community/requests-to-review",
    "users/api/api-docs": "users/api/api-documentation",
    "users/api/get-an-api-token": "users/api/api-tokens",
    "users/api/revoke-an-api-token": "users/api/api-tokens",
    "users/api/read-a-datasets-samples-with-a-script": "users/api/reading-records",
    "users/api/read-only-what-changed": "users/api/reading-records",
    "users/api/read-a-record-in-another-format": "users/api/reading-records",
    "users/api/create-a-record-with-the-api": "users/api/changing-records",
    "users/api/change-a-record-with-the-api": "users/api/changing-records",
    "users/api/delete-a-record-with-the-api": "users/api/changing-records",
    "users/contributors/add-a-person-or-organization": "users/contributors/contributors",
    "users/contributors/set-a-contributors-roles": "users/contributors/contributors",
    "users/contributors/put-contributors-in-order": "users/contributors/contributors",
    "users/contributors/remove-a-contributor": "users/contributors/contributors",
    "users/contributors/change-the-organization-a-person-is-credited-from": "users/contributors/contributors",
    "users/contributors/let-a-colleague-into-a-private-record": "users/datasets/access",
    "users/explanation/complete-metadata": "users/datasets/datasets",
    "users/explanation/contributor-credit": "users/contributors/contributors",
    "users/explanation/profile-claims": "users/account/profiles",
    "users/explanation/publication-and-dois": "users/datasets/publication",
    "users/explanation/record-access": "users/datasets/access",
    "users/reference/contributor-roles": "users/contributors/contributor-roles",
    "users/projects/project": "users/projects/project-page",
    "users/projects/create-project": "users/projects/create-a-project",
    "users/projects/delete-a-project": "users/editing-a-record/editing-a-record",
    "users/datasets/dataset": "users/datasets/dataset-page",
    "users/datasets/create-dataset": "users/datasets/create-a-dataset",
    "users/datasets/delete-a-dataset": "users/editing-a-record/editing-a-record",
    "users/datasets/make-a-dataset-public": "users/datasets/publication",
    "users/datasets/restrict-a-dataset-to-specific-people": "users/datasets/access",
    "users/datasets/remove-someones-access-to-a-dataset": "users/datasets/access",
    "users/datasets/write-metadata-others-can-reuse": "users/datasets/datasets",
    "users/samples/sample": "users/samples/sample-page",
    "users/samples/delete-a-sample": "users/editing-a-record/editing-a-record",
    "users/measurements/measurement": "users/measurements/measurement-page",
    "users/measurements/delete-a-measurement": "users/editing-a-record/editing-a-record",
    "users/account/api-tokens": "users/account/api-tokens-page",
}
