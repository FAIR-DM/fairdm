# Search engines and harvesters

Search engines, reference managers and other programs find your portal's public records without your setting anything up, and never see a record a stranger could not open. A few checks before you announce the portal show you it works.

Programs find and read records without a person's help. A dataset search engine crawls your portal for its datasets, a reference manager asks for a citation, and a repository harvests a description. Your portal answers all of them from the record pages people read, using the same rules about who may see what. This guide tells you what your portal offers them, who can see it, and how you check it yourself.

## What a record offers

Each project, dataset, sample and measurement in your portal offers a program four things.

**Its metadata formats.** A record can be read as JSON, JSON-LD, DataCite JSON, DataCite XML, a plain-text citation, BibTeX and RIS. A person's or an organization's page offers JSON, JSON-LD and DataCite JSON. A program asks for one by adding `?format=` and the format's key to the page's address, or by sending the format's media type in its `Accept` header:

| Key | Format |
|---|---|
| `json` | JSON |
| `jsonld` | schema.org JSON-LD |
| `datacite` | DataCite JSON |
| `datacite-xml` | DataCite XML |
| `text` | A plain-text citation |
| `bibtex` | BibTeX |
| `ris` | RIS |

Your portal answers with a redirect to the address that holds the text.

**A description in the page's head.** Every record's page carries its schema.org description as JSON-LD, which search engines such as Google Dataset Search read. It is the same text as the `jsonld` format.

**A `Link` header.** The page's response names the record's permanent address and every format it has, so a program that fetched the page finds the formats without reading the page itself.

**A place in the sitemap.** Your portal lists every public project, dataset, sample and measurement in a sitemap at `/sitemap.xml`, so a crawler finds records no page links to. The sitemap is an index pointing to one list for each kind of record, at `/sitemap-projects.xml`, `/sitemap-datasets.xml`, `/sitemap-samples.xml` and `/sitemap-measurements.xml`, and a list longer than 50,000 records continues on further pages that the index names. Each entry carries the date the record last changed. People and organizations are not listed.

The sitemap writes its addresses with the host the crawler asked for, so you set nothing for it. Your portal serves no `robots.txt` of its own. To point crawlers at the sitemap, add this line to the `robots.txt` your web server serves, with your portal's address:

```text
Sitemap: https://cores.example.org/sitemap.xml
```

The publisher every citation and description names is the display name of your portal's site record, as [Portal identity](portal-identity.md#the-site-record) explains. Set it before your portal is crawled.

## Who can see it

A program sees what a visitor who is not signed in may open, and nothing more. You see the same sitemap as everyone else, even as an administrator, and it leaves out:

- a private project and everything in it, even a dataset that is itself public,
- a private dataset,
- the samples and measurements of a dataset that is not published.

A dataset is listed once it is public and no private project holds it, and its samples and measurements once it is published too. These are the rules that decide who may open a page, so a record you find missing from the sitemap is one a stranger cannot open either. The formats and the description in the head follow the same rules, because they are part of the page, and none of them carries an email address.

## Checking it yourself

Use a browser window where you are not signed in, such as a private window, and `curl`. Put your portal's address in place of `https://cores.example.org`, and one of your public datasets in place of the example.

1. Open `https://cores.example.org/sitemap.xml`. You see one entry for each kind of record. Open the datasets list and look for a dataset you know is public, then for one you know is private, which must not be there. On a new portal you see empty lists until something is public.

2. Read a dataset's description in its head. In the browser, view the page's source and find `<script type="application/ld+json">`. In a terminal:

   ```bash
   curl -s https://cores.example.org/datasets/d3kQ9vX2mZbT7pL4nR8sYwA/ | sed -n '/<script type="application\/ld+json">/,/<\/script>/p'
   ```

3. Read its `Link` header:

   ```bash
   curl -sI https://cores.example.org/datasets/d3kQ9vX2mZbT7pL4nR8sYwA/ | grep -i '^link'
   ```

   It starts with the dataset's permanent address as `rel="cite-as"`, followed by one `rel="describedby"` entry with its media type for each format.

4. Ask for a format, letting `curl` follow the redirect:

   ```bash
   curl -sL 'https://cores.example.org/datasets/d3kQ9vX2mZbT7pL4nR8sYwA/?format=datacite-xml'
   ```

5. Try a private dataset. You're told its page and its formats were not found, as for a dataset that does not exist, and it is not in the sitemap. When you can read it, it is not as private as intended, and [Fix access problems](../how-to/fix-access-problems.md) helps you find why.
