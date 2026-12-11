# Writing style

These rules cover the About pages and the developer documentation, in `portal-developers/` and
`framework/`. The rules under **Every page** apply to both. The sections after it add rules that apply to one of them only. Where these rules
differ from the general rules in [Documentation standards](documentation.md), they take
precedence.

## Every page

### Lead text

The lead is the text under a page's title, before its first heading. It is one or two sentences
long. It states the page's main point, the thing a reader should take away if they read nothing
else, and it is written to draw them in. A lead never contains a link, never says what the page
covers or what it leaves out, and never tells the reader where else to look. Anything longer
belongs in the opening paragraph.

### Opening paragraph

Most pages follow the lead with an opening paragraph, before the first heading, that introduces
the reader to the page: why its subject matters and the problem it answers. A page goes straight
from its lead to a heading only when its sections are parallel parts with nothing to introduce
them, such as a set of separate services. Where the first section already does the work of an
opening paragraph, drop its heading rather than writing a new paragraph above it.

### Headings

- A heading has four words or fewer, and five at most. Short headings read better and leave the
  explaining to the paragraph beneath them: "Configuration first", not "Built from
  configuration so that one person can run a portal".
- A heading can be a question, with its question mark: "Who is it for?".
- A subheading is only used for a subtopic that runs to several paragraphs. Never put one
  heading over each paragraph.
- A heading is never followed directly by a subheading. Every section opens with at least one
  paragraph of its own.

### Links

- Link only where a reader is likely to want to follow, and never force a link in.
- Put a link inside a sentence that says something in its own right. Never write a sentence
  whose only job is to point elsewhere, such as "Data model describes it in full", "See
  Publication" or "as Publication explains". Readers can see the other pages in the menu, so a
  page has no list of related pages at its end.
- The link text fits the sentence it sits in. It doesn't have to be the title of the page it
  points to, and a sentence built around a page title reads awkwardly. Write "FairDM is built on
  [long-established open-source tools](../../about/technology.md)", not
  "[Technology and maintenance](../../about/technology.md) covers this in more detail".

### Claims

- Every statement about what FairDM does is checked against the code.
- Never claim more than the code guarantees. A record's own identifier, for example, is kept
  free to change until its dataset is published, so it is never described as permanent.
- Anything that isn't built yet is written as a full sentence in the future tense, followed by
  the label `*[planned]*` before the full stop: "An addon will prepare a dataset for submission to
  a data publisher *[planned]*." The label is always written the same way, so that every planned
  item can be found with one search and updated when it ships. Don't also say "planned" in the
  sentence, and never put the label in front of a sentence fragment.

### Words and layout

- Plain, direct words. No semicolons, and no jargon the reader would have to look up.
- Write every sentence fresh. Never copy text from older projects or older versions of these
  pages.
- Anything shaped like a card uses a sphinx-design `grid-item-card`. A grid of cards on a page
  in the main text is two columns wide.

## About pages

The About pages, under `docs/about/`, explain FairDM to people who haven't yet decided to use it:
specialists in research data, researchers weighing up whether their community needs a portal,
developers asked to build one, and people from other research data initiatives. They are written
like a scientific paper that makes a case with evidence, not like a manual.

### The section reads as one document

Each page follows on from the one before it, the way the sections of a paper do. A page never
refers back to the previous page as a page. Write "Research communities need a structured home
for their data", not "Background ended with a gap". Within a page, each section leads into the
next, and each paragraph follows from the last.

### Paragraphs

Each paragraph makes one point and brings the evidence for it together. Several sources usually
support one point, so they share a paragraph. A paragraph is never a summary of one source, and
a new source is never a reason to start a new paragraph. A paragraph of one or two sentences
needs a reason to stand alone. Stick to what the sources and the code support, and state it
plainly.

### Sources

- Cite sources author-year with `{cite:p}`, from `docs/refs.bib`. Every entry in the
  bibliography is checked against its DOI or catalogue record before it is cited, and figures are
  checked against the source itself.
- When naming initiatives, services or repositories, say that they are examples. The pages make
  a point. They don't try to list everything.

## Developer documentation

The developer documentation, under `docs/portal-developers/` and `docs/framework/`, is for the
people who build portals and the people who work on FairDM. It reads like a manual, and a reader arrives at one page from search or a link, so each page stands on its own.

- **A how-to guide's title is the task alone**, starting with its verb: "Narrow a record field by
  another field", never "How to narrow a record field by another field". The sidebar groups the
  guides under the caption "How to", which reads as the start of every title below it. A link to
  a guide uses the same words.
- **A topic page's title is the topic**, such as "Forms and filters", and its lead says what the
  pages in it have in common.
- **A reference page skips the opening paragraph.** Its sections are parallel parts, so it goes
  from its lead straight to the first heading.
- **A reference page never restates a docstring.** A class or function is listed with one line
  on what it is for, and its name links to its entry in the generated API reference with a
  `{py:class}`, `{py:meth}` or `{py:func}` role. The page writes out only what no single docstring
  holds, such as error codes gathered from several methods, a rule that spans a class, URL names
  or the views behind a page.
- **A reference page describes one module or one screen.** A second module gets a page of its own.
- **A run of short paragraphs can each open with a bold phrase** that names its point, such as
  the reasons for a design. They read as a list with room for context, so each can be one or
  two sentences.
