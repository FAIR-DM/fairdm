# Data import and export

Research data moves between spreadsheets, scripts, instruments and portals. A FairDM portal
takes data in and gives it back out in the formats researchers already use, and offers the
same data to software through a documented API.

Research data rarely starts in a portal. It is recorded in spreadsheets, written out by
instruments and held in other databases, and once it is in a portal it is analysed in scripts and
other software. A portal is only useful if data can move in and out of it without being typed
again, and if what it gives back can be read by someone who has never seen the portal.

## Spreadsheets in and out

Every table of samples or measurements can be exported as CSV, Excel, OpenDocument, TSV or
JSON. An Excel file carries the rows on its first sheet, a guide to every column on its second
and the allowed values for each column with a fixed list on its third, so the file explains
itself to someone who has never seen the portal. An export only ever holds what the person
exporting may see.

Data goes in the same way. Someone who can edit a dataset imports a file of one sample or
measurement type into it, starting, if they like, from a template workbook that has the right
columns and the allowed values already in place. Every import is first checked in a dry run
that saves nothing and gives each row an outcome, so the person importing sees what will happen
before anything is written, and a finished import can be undone. Import, export and the template are all
built from one description of each type's columns, so a file exported from a portal can be
imported back into it.

## The REST API

Every project, dataset, sample and measurement, and every type a community registers, can be
read and changed through a REST API. The API follows the same access rules as the portal's
pages, so a script sees exactly what its owner may see and may change exactly what its owner may
change. Each portal publishes interactive documentation of its own API, describing every address
with its fields and filters, and lets people try requests in the browser before writing a
script. People create tokens for their scripts in their account settings and can revoke them at
any time. A script can ask for only the records that changed since it last looked, which keeps
regular synchronisation with other systems cheap.

## Metadata exports

A dataset can be exported as DataCite XML and projects as DataCite JSON
{cite:p}`datacite2024schema`. These files describe the records for other systems. They don't
submit anything anywhere. The dataset export doesn't yet fill in every DataCite property. As part
of the work on [formal publication](publication.md), a dataset's metadata will become complete
enough to hand to a data publisher unaided *[planned]*.
