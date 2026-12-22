# How markdown is sanitised

Markdown can carry raw HTML, so FairDM cleans what the markdown library produces before any visitor sees it. The text an author wrote is kept as written, and only cleaned HTML reaches a page.

Several fields hold markdown that portal users type: the profile of a person or organization, the descriptions of records and the notes on some pages. Markdown allows raw HTML. A person could write a script tag or an `onerror` attribute into a description, and every visitor who opened the page would run it.

FairDM therefore never sends the HTML a markdown library produces straight to a page. It renders the markdown, then cleans the result, and only the cleaned HTML reaches a visitor. A template [renders markdown through one filter](../how-to/extending-pages/render-markdown-in-a-template.md) that does both steps. The cleaning keeps only the tags, attributes and link schemes a portal allows, so scripts, event-handler attributes, images from other servers and the address of a `javascript:` or plain `http:` link are removed. It gives links `rel="noopener noreferrer"`.

## One function renders it

`fairdm.utils.markdown.markdownify` is the only place markdown becomes HTML. It works in two steps:

1. The `markdown` library renders the text with the extensions in [`FAIRDM_MARKDOWN_EXTENSIONS`](../reference/settings-and-deployment/settings.md#fairdm_markdown_extensions).
2. The `nh3` library cleans the HTML, keeping only the tags in [`ALLOWED_HTML_TAGS`](../reference/settings-and-deployment/settings.md#allowed_html_tags), the attributes in [`ALLOWED_HTML_ATTRIBUTES`](../reference/settings-and-deployment/settings.md#allowed_html_attributes) and the link schemes in [`ALLOWED_URL_SCHEMES`](../reference/settings-and-deployment/settings.md#allowed_url_schemes).

The `safe_markdown` template filter, which draws the text on a page, calls it. Anything else that turns a portal's markdown into HTML, such as the live preview of an editor a portal adds, calls it too, so it shows what the page shows and is never an unclean route to a page.

## When the cleaning happens

The stored text is the markdown the author wrote, unchanged. Cleaning happens each time a page renders it. A change to the cleaning rules applies to old text without a migration, and the original is never lost.

## What `safe_markdown` promises

The filter marks its output safe, which tells Django not to escape it. That is only correct because `markdownify` has just cleaned the HTML. This is why you never add `|safe` after the filter. It would add nothing.

A plain-text summary needs no such trust. `get_abstract_summary()` renders the abstract through `markdownify`, strips the tags and returns text. Django escapes that text like any other string, so it is never marked safe.

## Limits

- **An extension cannot widen what is allowed.** Cleaning runs after the extensions. An extension that emits a tag or attribute outside the cleaner's allowed set has that markup removed. Check the result of a new extension on a page before you rely on it.
- **Removal is silent.** The cleaner drops what it forbids and says nothing, so an author who wrote a script tag sees it vanish without a message.
- **Cleaning is not a content check.** It makes the HTML safe to show. It does not judge whether the text is accurate or appropriate.
