# Writing style

These rules say how the documentation is written, sentence by sentence. Where pages live and what
each type of page holds is in [Documentation standards](documentation.md). The rules under
**Every page** apply to all the documentation. The sections after it add rules for the About
pages, for the documentation of the people who use a portal, in `users/`, and for the
documentation of the people who write code with FairDM, in `portal-developers/` and `framework/`.

## Every page

### Lead text

The lead is the text under a page's title, before its first heading. It is one or two sentences
long. It states the page's main point, the thing a reader should take away if they read nothing
else, and it is written to draw them in. A lead never contains a link, never says what the page
covers or what it leaves out, and never tells the reader where else to look. Anything longer
belongs in the opening paragraph. What a tutorial part builds, what a how-to task does and what a
reference page lists go in the opening paragraph, and the lead states the point of the page
instead.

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

### Notes and warnings

- A note or warning is a `{admonition}` with a title that says what it is about, such as "The
  base models can't be saved", never a bare "Note". Use `:class: warning` for something that
  breaks or loses data, and `:class: note` for something that surprises.
- Use them sparingly, for what a reader would otherwise get wrong. Two or three on a long page
  is plenty. Everything else belongs in the text.

### Words and layout

- Plain, direct words. No semicolons, and no jargon the reader would have to look up.
- Never call a task easy. Leave out "easily", "simply", "just", "merely" and "straightforward".
  A reader who finds it hard is made to feel slow.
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

## User documentation

The documentation for the people who use a portal, in `docs/users/`, is read with the portal open
in another window. The reader looks for the screen they are on, then for the task they want to do.

- **One folder for each part of the navigation.** Projects, Datasets, Samples, Measurements,
  Literature, Community and the API each get a folder, named as the menu names it. The account
  pages, reached from the user menu, sit in `account/`. Pages that belong to every screen, such as
  lists and search, sit at the top of `users/`.
- **A folder holds a guide, its screen pages, and how-to guides only where they are needed.** The
  guide carries the subject's name, such as "Datasets", and teaches every task in it, with its
  reasons. Each screen page is the reference for one screen.
- **Screen pages are titled with the screen's own heading**, as the portal shows it. A list's page
  is "The datasets list" and a record's page "The dataset page", so the guide keeps the plain name.
- **Steps inside a guide are numbered**, one action to a step, and name each button, tab and field
  in bold, in the portal's own words: "Select **Add contributor**".
- **Quote the portal's words exactly.** A label, heading or message on a page is copied from the
  English text in the code, so a reader can match it on screen.
- **Say who sees an action when not everyone does**, in one sentence beside it: "Only the
  dataset's managers see **Delete**".
- **Code appears only on the API pages.** Those blocks are short scripts written inline, each with
  its imports, and every address, field and status code in them is checked against the code.

## Developer documentation

The documentation for the people who write code with FairDM, in `docs/portal-developers/` and
`docs/framework/`, reads like a good manual: a colleague showing you how the thing works, with the
code in front of you.

- **Show, then explain.** A section opens with what the reader will write, or a sentence that
  leads straight into it, and explains the code beneath it. Readers come for the example and stay
  for the reasons.
- **Every example is the running example.** Code comes from the example project and uses its
  names, such as `SedimentSample` and the `sediments` app, never `MyModel` or `foo`. A reader
  should be able to find any block's file in the example.
- **Say what a page builds on**, in its first lines and in a sentence that links to it: "This guide
  builds on the sample types guide, and adds to its sediment sample…".
- **Every code block declares its imports**, so a reader can copy it as it stands. Prose never
  names the module a block imports from.
- **Quote what the reader will see.** Where code produces output, such as a value on a page or a
  command's reply, show it in a block of its own, and make sure the example's test checks it.
- **Guide titles are nouns, how-to titles are tasks.** "Fields" and "Deployment" for guides.
  "Restore a portal from a backup" for a how-to guide, starting with its verb and without
  "How to", because the sidebar groups them under the caption "How to". A link to a page uses the
  same words as its title, or words that fit the sentence.
- **A reference entry never restates a docstring.** It gives the facts a reader needs to choose
  and use the option, an example, and a link to the generated API entry for the rest. The link
  is a `{py:class}`, `{py:meth}` or `{py:func}` role on the entry's name or signature, such as
  `### {py:meth}`Crediting.add_credit``, and never a sentence of its own.
- **A reference page may go straight from its lead to its first heading** when its sections are
  parallel entries with nothing to introduce them.
- **A run of short paragraphs can each open with a bold phrase** that names its point, such as
  the reasons for a design or the cases a rule covers. They read as a list with room for
  context, so each can be one or two sentences.
