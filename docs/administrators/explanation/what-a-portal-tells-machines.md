# What a portal tells machines

A portal describes every public record to search engines, reference managers and other programs, and it never describes a record that a visitor could not open.

Programs find and read records without a person's help. A dataset search engine crawls a portal for its records, a reference manager asks for a citation, and a repository harvests a description. A FairDM portal answers all of them from the same record pages that people read, so you have nothing to set up. This page says what the portal offers and who can see it, and ends with checks you can run yourself before you announce the portal.

## What a record offers

Each project, dataset, sample and measurement offers four things.

**Its metadata formats.** The same record can be read as JSON, JSON-LD, DataCite JSON, DataCite XML, a plain-text citation, BibTeX and RIS. A person's or an organization's page offers JSON, JSON-LD and DataCite JSON. A program asks for one with `?format=` and the format's key (`json`, `jsonld`, `datacite`, `datacite-xml`, `text`, `bibtex` or `ris`) after the page's address, or by sending the format's media type in its `Accept` header. The portal answers with a redirect to the address that holds the text.

**A schema.org description in the page's head.** The head of every record's page holds the record's description as JSON-LD, which search engines such as Google Dataset Search read. It is the same text as the `jsonld` format.

**A `Link` header.** The page's response lists the record's permanent address and every format the record has, so a program that has fetched the page knows where to find the others without parsing it.

**A place in the sitemap.** The portal lists the address of every public project, dataset, sample and measurement in a sitemap at `/sitemap.xml`, which a crawler walks to find records no page links to. The sitemap is an index that leads to one list for each kind of record, at `/sitemap-projects.xml`, `/sitemap-datasets.xml`, `/sitemap-samples.xml` and `/sitemap-measurements.xml`. A list that grows past 50,000 addresses continues on a second page, which the index names. Each address carries the date the record last changed. People and organizations are not in the sitemap.

The addresses in the sitemap use the host the crawler asked for, so you don't set a site domain for them. A portal serves no `robots.txt` of its own. To point crawlers at the sitemap, add the line `Sitemap: https://your-portal.example/sitemap.xml` to the `robots.txt` your web server serves, with your portal's address in place of the example.

## Who can see it

Only what a visitor who has not signed in may open is exposed. The sitemap is built for that visitor, so it is the same for everyone, an administrator included, and it leaves out:

- a private project, and everything beneath it, even a dataset that is itself public,
- a private dataset,
- the samples and measurements of a dataset that is not yet published.

A dataset is listed once it is public and no private project hides it. Its samples and measurements are listed once the dataset is also published. These are the rules that decide who may open a page, so a record that is missing from the sitemap is a record a stranger can't open either. See [Record access](../../users/explanation/record-access.md).

The formats and the description in the head follow the same rule, because they are part of the page. A stranger who asks for a private record's format gets what the page gives them, which is not the record. No format carries an email address.

## Check it yourself

You need a browser and `curl`. Use a window where you are not signed in, such as a private window, so you see what a stranger sees. Replace `https://your-portal.example` with your portal's address, and the example record with one of yours.

1. **Read the sitemap.** Open `https://your-portal.example/sitemap.xml` in the browser. It lists a section for each kind of record. Open one and look for a record you know to be public. Then look for one you know to be private, which must not be there. A new portal has empty sections until records are public.

2. **Read a record's head.** Open a public record's page, view its source and find the `<script type="application/ld+json">` element. That is the description a search engine reads. The same command in a terminal prints it:

   ```console
   $ curl -s https://your-portal.example/datasets/dXXXXXXXXXXXXXXXXXXXXXX/ | sed -n '/<script type="application\/ld+json">/,/<\/script>/p'
   ```

3. **Read the `Link` header.** Ask for the headers of the same page:

   ```console
   $ curl -sI https://your-portal.example/datasets/dXXXXXXXXXXXXXXXXXXXXXX/ | grep -i '^link'
   ```

   The reply begins with the record's permanent address as `rel="cite-as"` and then lists one `rel="describedby"` entry for each format, with the media type of each.

4. **Ask for a format.** Add `?format=` and a key to the page's address, and let `curl` follow the redirect:

   ```console
   $ curl -sL 'https://your-portal.example/datasets/dXXXXXXXXXXXXXXXXXXXXXX/?format=datacite-xml'
   ```

5. **Try a private record.** Ask for the address of a record you know to be private, and for one of its formats. The portal answers that the page was not found, as it does for a record that doesn't exist, and the address is not in the sitemap. If you can read it, the record isn't as private as you meant: see [How to find why a user cannot see a dataset](../how-to/find-why-a-user-cannot-see-a-dataset.md).
