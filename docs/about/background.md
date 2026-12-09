# Background

Every field of research produces data, and much of it is lost or unusable within a few years of
the work that produced it. The FAIR principles describe what good research data looks like. The
harder question for most research communities is where their data can live so that it meets
them.

## Why research data is shared

Sharing research data is now expected almost everywhere. Studies of what actually happens to
data after a paper is published show how far practice still falls short of that expectation.

Data is the evidence behind a result. When others can examine it, they can check how a
conclusion was reached and ask new questions without collecting the same data again. When they
can't, the result has to be taken on trust. In a survey of 1,576 researchers, more than 70% said
they had tried and failed to reproduce another scientist's experiment
{cite:p}`baker2016reproducibility`.

Researchers are broadly willing to share. In a survey of 1,329 scientists, respondents said they
would share their data if certain conditions were met, such as formal citation. Many still didn't
make it available, giving reasons such as a lack of time and funding. Most were satisfied with
how they collected and analysed their data in the short term, but not with how it was preserved
in the long term {cite:p}`tenopir2011sharing`.

Sharing isn't an end in itself. Its benefits only arrive when someone actually reuses the data,
and whether they can depends on how the data was collected, described and formatted when it was
released {cite:p}`pasquetto2017reuse`.

Data kept only by the people who produced it doesn't last. When Vines and colleagues requested
the data behind 516 articles published between 2 and 22 years earlier, the odds that a dataset
still existed fell by 17% for every year since publication. The odds of finding a working email
address for its authors fell by 7% a year. They concluded that individual researchers can't
reliably preserve research data over the long term {cite:p}`vines2014availability`.

A promise that data is "available on request" does little to change this. In a study of 875
articles in *Nature* and *Science*, the key data behind an article was fully available for 54%
of them before the authors were contacted, ranging from 33% to 83% across nine disciplines. The
authors concluded that availability on request is inefficient and that journals shouldn't accept
it {cite:p}`tedersoo2021sharing`.

Archiving data isn't enough on its own either. Of 100 datasets in ecology and evolution, archived
under journal policies that required it, 56% were incomplete. And 64% were archived in a way
that partly or entirely prevented reuse {cite:p}`roche2015archiving`. Data has to be shared in a
form that others can understand and work with.

Funders now treat data management as part of the research itself. The guidelines for good
research practice of the German Research Foundation (DFG) ask researchers to make the research
data behind a publication available, wherever possible, in recognised archives and repositories
in accordance with the FAIR principles {cite:p}`dfg2019code`. In the United States, the National
Institutes of Health requires a data management and sharing plan for the research it funds that
generates scientific data {cite:p}`nih2020dms`. A European Commission expert group set out an
action plan for making FAIR data a reality across European research
{cite:p}`ec2018turningfair`.

## The FAIR principles

The idea that publicly funded research should be openly available is older than FAIR. The Berlin
Declaration of 2003 called for open access to knowledge in the sciences and humanities,
including original research results and raw data {cite:p}`berlin2003declaration`. In 2007 the
OECD published principles for access to research data from public funding
{cite:p}`oecd2007principles`. In 2014 the Joint Declaration of Data Citation Principles asked
that data be treated as a citable product of research, cited with the same importance as a
publication {cite:p}`datacitation2014`.

The FAIR principles came out of a workshop in Leiden in 2014 called "Jointly Designing a Data
Fairport". A working group from the FORCE11 community refined the draft, and the principles were
published in 2016 {cite:p}`wilkinson2016fair`.

There are fifteen principles, grouped under four headings {cite:p}`wilkinson2016fair`.

| | Principle |
|---|---|
| **Findable** | |
| F1 | (Meta)data are assigned a globally unique and persistent identifier |
| F2 | Data are described with rich metadata |
| F3 | Metadata clearly and explicitly include the identifier of the data they describe |
| F4 | (Meta)data are registered or indexed in a searchable resource |
| **Accessible** | |
| A1 | (Meta)data are retrievable by their identifier using a standardized communications protocol |
| A1.1 | The protocol is open, free, and universally implementable |
| A1.2 | The protocol allows for an authentication and authorization procedure, where necessary |
| A2 | Metadata are accessible, even when the data are no longer available |
| **Interoperable** | |
| I1 | (Meta)data use a formal, accessible, shared, and broadly applicable language for knowledge representation |
| I2 | (Meta)data use vocabularies that follow FAIR principles |
| I3 | (Meta)data include qualified references to other (meta)data |
| **Reusable** | |
| R1 | (Meta)data are richly described with a plurality of accurate and relevant attributes |
| R1.1 | (Meta)data are released with a clear and accessible data usage license |
| R1.2 | (Meta)data are associated with detailed provenance |
| R1.3 | (Meta)data meet domain-relevant community standards |

The principles describe qualities, not technologies. They don't name a format, a database or a
repository, and they leave each community to decide how to meet them. Two of them lead
straight to the question this page is about. I2 asks for shared vocabularies, and R1.3 asks that
data meet the standards of its own research community. Both assume a community that has agreed
what its data should look like.

What sets FAIR apart from earlier statements is its attention to machines. Wilkinson and
colleagues argue that people can't work at the scale, scope and speed that today's data
demands, so they increasingly rely on software to find and combine data for them. They call data
machine-actionable when software meeting it for the first time can tell what kind of object it
is, whether it is useful and usable for the task at hand, and then act on it
{cite:p}`wilkinson2016fair`.

A spreadsheet with free-text column headings is easy for a colleague to read and close to
opaque for software. Data becomes machine-actionable when its structure, its units and its terms
are declared rather than implied.

The principles are about how data is described and reached, not about who may reach it, so
FAIR is not another word for open. Data can be FAIR and still restricted, as long as the
conditions for access are clear and the metadata stays available {cite:p}`mons2017cloudy`. Principles A1.2 and A2 say as much. Research groups can work on data
that isn't ready to be public and still manage it in a FAIR way.

Because the principles are deliberately general, putting them into practice involves choices.
Jacobsen and colleagues set out how each principle has been interpreted and what an
implementation has to decide {cite:p}`jacobsen2020fair`. Maturity indicators and automated tests
have since been developed to assess how FAIR a resource is, governed by the communities that use
them {cite:p}`wilkinson2019maturity`.

FAIR is about the data itself. Other principles cover the people the data concerns and the
organisations that keep it. The CARE principles for Indigenous data governance add collective
benefit, authority to control, responsibility and ethics {cite:p}`carroll2020care`. The TRUST
principles describe what makes a digital repository trustworthy: transparency, responsibility,
user focus, sustainability and technology {cite:p}`lin2020trust`.

## From principles to practice

Endorsing the principles is easier than meeting them. A research group can't make its data FAIR
through good intentions alone. It needs somewhere to keep the data, a structure to describe it,
identifiers that last and people to keep all of it running. The Commission's expert group
described FAIR data as the product of an ecosystem of policies, identifiers, standards,
repositories and skills, not of individual researchers {cite:p}`ec2018turningfair`. Later
recommendations set out what the services in such an ecosystem should provide
{cite:p}`koers2020services`.

That ecosystem is unevenly spread. In the survey above, many scientists said their organisations
gave them no support for managing data, in the short term or the long term
{cite:p}`tenopir2011sharing`.

## Where research data lives today

Research data repositories come in many forms. The re3data registry, which began indexing them
in 2012, listed 400 within its first year and sorted them into institutional, disciplinary,
multidisciplinary and project-specific types {cite:p}`pampel2013re3data`.

### General repositories

General-purpose repositories such as Zenodo {cite:p}`zenodo2013`, Figshare, Dryad and Dataverse
accept data from any discipline {cite:p}`stall2020generalist`. With little effort, a researcher
can deposit a dataset, get a persistent identifier and a citation, and rely on it being kept.
That is a real service, and for many researchers it is the only one available.

Their breadth is also their limit. A repository that must accept any kind of data can't assume
anything about the field it comes from. Assante and colleagues found that general repositories
apply practices well established for publications, which don't fully meet the needs of managing
and using datasets {cite:p}`assante2016repositories`. Wilkinson and colleagues describe these
repositories as accepting a wide range of data types in many formats, generally making no attempt
to integrate or harmonise what is deposited, and placing few requirements on how it is
described. The result, they argue, is a data ecosystem that is becoming more diverse and less
integrated, which makes discovery and reuse harder for people and machines alike
{cite:p}`wilkinson2016fair`.

In practice, a deposit is a set of files with a title, an abstract and a few general fields. The
repository holds the spreadsheets, PDFs and instrument files, but it knows nothing about the
samples, methods or units inside them. Nothing checks that one lab's spreadsheet can be compared
with another's. And deposit usually happens once, at the end of a project, to satisfy a journal
or a funder. It is a one-way act, not part of how a community works with its data.

### Domain repositories and portals

Some fields have repositories built for their own data. Wilkinson and colleagues point to
GenBank, the Worldwide Protein Data Bank and UniProt as well-curated, deeply integrated examples
in the life sciences. They also note that many important datasets don't fit the data models of
these special-purpose repositories {cite:p}`wilkinson2016fair`. In the Earth and environmental
sciences, PANGAEA archives and publishes georeferenced data with comprehensive metadata and a high
degree of structural and semantic harmonisation, backed by the long-term commitment of its host
institutions {cite:p}`felden2023pangaea`.

Repositories like these show what a structure built for one science can achieve. They are also
expensive. Each is designed for its own purpose, on its own technology, and needs lasting funding
and skilled staff to stay online. Many don't get them. Imker traced 1,727 molecular biology
databases described in the *Nucleic Acids Research* database issues between 1991 and 2016. Even
among the most cited quarter, 20% were no longer accessible, and only 44% of the least cited
quarter survived. Imker also reports a survey in which more than 90% of over 200 database
providers had less than three years of secured funding {cite:p}`imker2018databases`.

### The long tail

Most research doesn't happen in fields large enough to have repositories of their own. Heidorn
describes the long tail of science: the many small projects that between them produce a large
share of scientific data, but whose data is rarely curated or indexed and so stays dark,
invisible to anyone outside the group that made it {cite:p}`heidorn2008longtail`.

A ten-year study of one such research centre found its data to be local, minimally structured
and minimally documented. Few repositories existed for it, and it was shared mostly through
personal exchanges between trusted colleagues. Researchers were willing to share if they
received credit and kept the right to publish first {cite:p}`wallis2013share`.

## Why community data models matter

The previous sections point to the same need. Data has to be described in a way its own field
understands, and in a way that holds from one dataset to the next.

A dataset in a spreadsheet is a table whose columns mean whatever its author intended. A dataset
held as records in a shared model is different. Each value sits in a field with a defined
meaning, a unit and, where it applies, a term from a controlled vocabulary. The same field means
the same thing in every record, whoever entered it, so the values can be checked as they go in
and compared once they are there.

This is what principle R1.3 asks for: data that meets the standards of its own community
{cite:p}`wilkinson2016fair`. A general repository can't supply those standards, because they
differ from one field to the next. Only the community can define them.

Communities have done this before. In the life sciences, groups have written minimum information
checklists that set out what must be reported for a given kind of experiment. The MIBBI project
gathered these checklists together so that they could be developed coherently rather than in
isolation {cite:p}`taylor2008mibbi`. Registries such as FAIRsharing now catalogue standards like
these, along with the repositories and policies that use them {cite:p}`sansone2019fairsharing`.

A shared structure is what makes data from many sources comparable. In geochemistry, one
relational structure was designed to hold any analytical value for any rock material from any
tectonic setting. It carries the metadata needed to judge the quality of each value and links
every value to its original reference. The same structure served two separate rock databases,
RidgePetDB and GEOROC {cite:p}`lehnert2000geochemical`. Without an agreed structure, combining
data from many studies means harmonising it by hand, one study at a time.

The people best placed to define a field's data model are the people who produce and use the
data. They know which fields matter, which units and methods are standard, and when a value
looks wrong. They are also the people whose conditions for sharing are on record: credit for
their work, and control over when it becomes public {cite:p}`tenopir2011sharing,wallis2013share`.
A community that runs its own portal can meet those conditions. It can keep work private while it
is in progress, credit everyone who contributed, and release the data when it is ready. The
portal then becomes a place where the community works with its data, not only somewhere it
deposits files at the end.

## Coordinated infrastructure

Research communities don't work alone. Funders, governments and research organisations run many
initiatives to connect research data across institutions, disciplines and countries. There are
far more of them than this page could fairly describe, and the few named here are examples of
the kind of work being done, not a survey of it.

In Europe, the European Open Science Cloud aims to bring existing research data infrastructures
together into a single environment for open science {cite:p}`budroni2019eosc`, and the FAIR
principles have been revisited with it in mind {cite:p}`mons2017cloudy`. Worldwide, the Research
Data Alliance, launched in 2013, brings researchers and data professionals together to agree the
social and technical groundwork that data sharing needs {cite:p}`berman2020rda`. In Germany, the
Council for Information Infrastructures (RfII) recommended a national research data
infrastructure in 2016 {cite:p}`rfii2016vielfalt`. The National Research Data Infrastructure
(NFDI) that followed is organised as consortia, each serving a group of disciplines
{cite:p}`hartl2021nfdi`. Its association was founded in 2020 and now has more than 300 member
institutions, with the federal government and all 16 federal states as founding members
{cite:p}`nfdi2026association`.

Shared services sit alongside these programmes. Registries such as re3data list research data
repositories {cite:p}`pampel2013re3data`, FAIRsharing links standards, repositories and policies
{cite:p}`sansone2019fairsharing`, and identifier services give datasets, people and
organisations references that outlast any single system.

These initiatives set standards, build shared services and connect what already exists. They
don't build the portal that holds a particular community's data. That still falls to the
community. Someone has to design the data model, build the software, run it and keep it running
when the project that funded it ends.

## The gap FairDM addresses

Research communities are asked to make their data FAIR. To do so, they need a structured home
for it that reflects their own science, is shared with the rest of their community, and lasts.
General repositories are lasting but know nothing about any one science. Domain repositories fit
their science but are expensive to build and hard to keep running. Most of the long tail has
neither. A community should be able to run a portal built around its own data model without
building the whole system from nothing, and portals built that way should share enough structure
to be read together. [The FairDM approach](approach.md) describes how FairDM sets out to do
this.

## References

```{bibliography}
:filter: docname in docnames
```
