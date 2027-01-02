"""The writing rules of the documentation standard that a script can check.

``tests/test_docs/test_writing_rules.py`` runs them over every page a reader of the
users', portal developers' and framework sections opens. Each rule is a function taking
a ``Page`` and yielding ``(line, message)`` pairs. A line that ends with ``<!--
writing-rules: allow -->`` is a reviewed exception and is never reported.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2] / "docs"
SECTIONS = ("users", "portal-developers", "framework")
GENERATED = DOCS / "framework" / "reference" / "api"
ALLOW = "<!-- writing-rules: allow -->"

POINTER = re.compile(
    r"(^|\. )(See |For more, see )\[|\b(describes|explains) it\b"
    r"|\b(is|are) described in \[|^As \[[^\]]+\]\([^)]+\) (explains|describes|shows)",
)
LEAD_ABOUT_THE_PAGE = re.compile(
    r"^(This page|This guide|This part|Reach for this page)\b"
)
# A word inside a hyphenated name, such as easy-thumbnails, is a name, not the word.
BANNED_WORDS = re.compile(
    r"(?<![\w-])(easily|simply|just|merely|straightforward|easy)(?![\w-])", re.I
)
NOTE_FENCE = re.compile(
    r"^\s*(:{3,}|`{3,})\{(note|warning|danger|tip|important|admonition)\}(.*)$"
)
FENCE = re.compile(r"^\s*(:{3,}|`{3,})")
HEADING = re.compile(r"^(#{1,6}) (.+?)\s*$")
INLINE_CODE = re.compile(r"`[^`]*`")
QUOTED = re.compile(r"\*\*[^*]+\*\*")
LINK = re.compile(r"\]\([^)]*\)|<https?://[^>]+>")
# The standard's form, with any options of docker compose itself, such as `-e
# NAME=value`.
COMMAND = re.compile(
    r"docker compose (exec|run --rm)( -{1,2}\S+( [^-\s]\S*)?)* django( uv run( \S+)*)? "
    r"python manage\.py"
)
CONTAINER_SHELL = re.compile(r"\bdjango (sh|bash)\s*$")
SECTIONS_WITH_AN_EXAMPLE = ("portal-developers", "framework")
TUTORIAL_TITLE = re.compile(r"^# \d+\. ")
ROLE_OR_TARGET = re.compile(r"\{[a-z:]+\}`[^`]*`|\([a-z0-9-]+\)=")


@dataclass
class Page:
    """One Markdown page, split into the lines a reader reads as prose.

    Attributes:
        path: The page's file. lines: Every line of the page. prose: For each line,
        whether it is prose: outside a code block, a directive's options
            and the page's front matter.
    """

    path: Path
    lines: list[str] = field(default_factory=list)
    prose: list[bool] = field(default_factory=list)

    @classmethod
    def read(cls, path):
        """Read a page and mark which of its lines are prose."""
        return cls.from_text(path, path.read_text(encoding="utf-8"))

    @classmethod
    def from_text(cls, path, text):
        """Build a page from its text, as if it were the file at ``path``."""
        lines = text.splitlines()
        prose, fence, front = [], None, bool(lines and lines[0] == "---")
        for number, line in enumerate(lines):
            if front:
                prose.append(False)
                front = not (number and line == "---")
                continue
            match = FENCE.match(line)
            if fence is None and match:
                # A MyST directive that holds prose, such as a note, keeps its body as
                # prose.
                holds_prose = NOTE_FENCE.match(line) is not None
                fence = (match.group(1), holds_prose)
                prose.append(False)
                continue
            if fence is not None and line.strip() == fence[0]:
                fence = None
                prose.append(False)
                continue
            inside_prose = (
                fence is not None and fence[1] and not line.lstrip().startswith(":")
            )
            prose.append(fence is None or inside_prose)
        return cls(path, lines, prose)

    @property
    def name(self):
        """The page's path inside ``docs/``."""
        return self.path.relative_to(DOCS).as_posix()

    def prose_lines(self):
        """Yield the number, from 1, and the text of each prose line, code removed."""
        for number, (line, is_prose) in enumerate(
            zip(self.lines, self.prose, strict=True), start=1
        ):
            if is_prose and not line.rstrip().endswith(ALLOW):
                yield number, INLINE_CODE.sub("``", line)

    def lead(self):
        """Return the line numbers and text of the paragraph after the title."""
        rows = list(self.prose_lines())
        start = next(
            (i for i, (_, text) in enumerate(rows) if text.startswith("# ")), None
        )
        if start is None:
            return []
        paragraph = []
        for number, text in rows[start + 1 :]:
            if not text.strip():
                if paragraph:
                    break
                continue
            if text.startswith(("#", "```", ":::", "%", "(")):
                break
            paragraph.append((number, text))
        return paragraph


def sentences(text):
    """Split a line of prose into sentences, roughly."""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\[])", text) if s.strip()]


def pointer_sentences(page):
    """A sentence whose only job is to point at a link."""
    for number, text in page.prose_lines():
        for sentence in sentences(text.lstrip("-* ")):
            if LINK.search(sentence) and POINTER.search(sentence):
                yield (
                    number,
                    f"a sentence that only points at a link: {sentence[:60]!r}",
                )


def link_in_lead(page):
    """A link in the page's lead."""
    for number, text in page.lead():
        if LINK.search(text):
            yield number, "a link in the page's lead"


def lead_about_the_page(page):
    """A lead that says what the page covers."""
    lead = page.lead()
    if lead and LEAD_ABOUT_THE_PAGE.match(lead[0][1]):
        yield lead[0][0], "a lead that says what the page covers"


def untitled_notes(page):
    """An admonition without a title, or a bare note, warning or danger."""
    for number, line in enumerate(page.lines, start=1):
        match = NOTE_FENCE.match(line)
        if not match or line.rstrip().endswith(ALLOW):
            continue
        kind, title = match.group(2), match.group(3).strip()
        if kind == "admonition" and not title:
            yield number, "an admonition without a title"
        elif kind in ("note", "warning", "danger"):
            yield number, f"a bare {{{kind}}}: use an admonition with a title"


def too_many_notes(page):
    """More than three notes on a page."""
    found = [
        number
        for number, line in enumerate(page.lines, start=1)
        if NOTE_FENCE.match(line) and not line.rstrip().endswith(ALLOW)
    ]
    if len(found) > 3:
        yield found[3], f"{len(found)} notes on the page, more than three"


def headings(page):
    """A heading of more than five words, or one followed directly by a subheading."""
    rows = [(n, t) for n, t in page.prose_lines() if t.strip()]
    for index, (number, text) in enumerate(rows):
        match = HEADING.match(text)
        if not match:
            continue
        level, title = len(match.group(1)), ROLE_OR_TARGET.sub("X", match.group(2))
        if level > 1 and len(title.split()) > 5:
            yield number, f"a heading of {len(title.split())} words, more than five"
        if index + 1 < len(rows):
            after = HEADING.match(rows[index + 1][1])
            if after and len(after.group(1)) > level:
                yield number, "a heading followed directly by a subheading"


def banned_words(page):
    """A word the writing style leaves out, or a semicolon, outside code."""
    for number, text in page.prose_lines():
        # A message quoted in bold is the portal's own wording, quoted as it appears.
        text = QUOTED.sub("", LINK.sub("", text))
        for word in BANNED_WORDS.findall(text):
            yield number, f"the word {word.lower()!r}"
        if ";" in text:
            yield number, "a semicolon"


def code_blocks(page):
    """A ``:pyobject:`` include, or a Python block a reader writes that is not included.

    Only a section with a running example can include from one, so the users' section,
    which has none, is left out of the second check.
    """
    has_example = page.name.split("/", 1)[0] in SECTIONS_WITH_AN_EXAMPLE
    for number, line in enumerate(page.lines, start=1):
        if line.rstrip().endswith(ALLOW):
            continue
        if line.strip().startswith(":pyobject:"):
            yield number, "a literalinclude with :pyobject:, which drops the imports"
        if has_example and re.match(r"^\s*`{3,}(python|py)\s*$", line):
            yield (
                number,
                "a Python block written on the page: include it from the example",
            )


def management_commands(page):
    """A management command run another way than the standard names."""
    if page.name.split("/", 1)[0] not in ("portal-developers", "users"):
        return
    # A command the reader runs is a line of a code block. Prose may name what the image
    # runs. Once a block opens a shell in the container, the commands after it run in
    # that shell.
    in_container = False
    for number, (line, is_prose) in enumerate(
        zip(page.lines, page.prose, strict=True), start=1
    ):
        if not is_prose and CONTAINER_SHELL.search(line):
            in_container = True
        if is_prose or "python manage.py" not in line or line.rstrip().endswith(ALLOW):
            continue
        if not (in_container or COMMAND.search(line)):
            yield number, "a management command not run with docker compose exec django"


def tutorial_and_how_to_shape(page):
    """A tutorial part without its number, or a how-to guide without its result."""
    parts = page.name.split("/")
    title = next((t for _, t in page.prose_lines() if t.startswith("# ")), "")
    part = parts[-1] != "index.md"
    if "tutorial" in parts and part and not TUTORIAL_TITLE.match(title):
        yield 1, "a tutorial part whose title does not start with its number"
    # Troubleshooting entries, titled "Fix …", give the symptom, the cause and the fix.
    how_to = "how-to" in parts and part and not title.startswith("# Fix ")
    results = any(t.strip() == "## The result" for _, t in page.prose_lines())
    if how_to and not results:
        yield 1, "a how-to guide without a '## The result' section"


RULES = (
    pointer_sentences,
    link_in_lead,
    lead_about_the_page,
    untitled_notes,
    too_many_notes,
    headings,
    banned_words,
    code_blocks,
    management_commands,
    tutorial_and_how_to_shape,
)


def pages():
    """Every page of the three sections, the generated API reference left out."""
    for section in SECTIONS:
        for path in sorted((DOCS / section).rglob("*.md")):
            if GENERATED in path.parents or "example" in path.relative_to(DOCS).parts:
                continue
            yield Page.read(path)
