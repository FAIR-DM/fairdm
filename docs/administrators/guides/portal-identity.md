# Portal identity

You give your portal its name, a few sentences about what it is for, its logos and the organization that runs it. You set them in the administration interface, and they show on the next page without a restart.

When your portal is new, it shows the name its developer gave it when it was generated, and FairDM's own logo. The identity replaces both with what your community recognises, and adds the description and the governing authority that a visitor reads on the home page and beside the sign-in form. It is kept in the database rather than in the settings, so you can change it without asking whoever deploys your portal.

You need the Portal Administrator role, or a superuser account.

## The portal's name and description

Open **Identity**, then **Portal Identity**. There is only ever one, so the screen opens straight on its form.

```text
Name           Sediment Cores
Short Name     Cores
Description    Sediment cores from lakes and coastal seas, sampled down to the centimetre.
Keywords       Sedimentology, Palaeoclimate
```

The **Name** you enter heads every page of the administration interface, replaces the name in your portal's header and fills `{site_name}` in the home page's title, so the sediment portal's home page reads **Welcome to Sediment Cores**. Use **Short Name** for places where the full name does not fit. The **Description** is what the about section of the home page says, and it is shown beside the sign-in and sign-up forms. You choose **Keywords** from your portal's controlled vocabularies, and they show as badges in the about section.

Until you save a name, your portal uses the name in its settings, and the administration interface is headed **Portal Administration**. Until you save a description, the home page uses the description in the settings, if there is one.

You can write the name, the short name and the description in each language your portal offers. The form shows you one tab for each language, and a visitor reads the version in their language, or the default language's version when theirs has none.

## Logos and icons

Under **Portal Branding** you give four images: a logo and an icon, each for the light theme and the dark theme. Your logos replace FairDM's in the portal's header. Upload PNG, JPEG or ICO files. SVG is refused. A logo for the light theme reads best as a PNG with a transparent background, so it sits on the page rather than in a box.

To go back to FairDM's logo, tick **Clear** beside an image and save.

## The governing authority

The governing authority is the organization that runs your portal, such as a university department or a research consortium. Choose **Manage Governing Authority** on the portal identity, or open **Identity**, then **Governing Authority**.

| Field | What it holds |
|---|---|
| Name and Short Name | The organization's name, and a shorter one |
| Description | A few sentences on what the organization does |
| URL | Its website |
| Contact | An email address for the portal's visitors |
| Logos and icons | The organization's own images, for each theme |

The home page's about section and the sign-in page name the authority and link its name to the URL. If you leave the authority empty, those pages name no one.

## The site record

Citations and metadata name a publisher, and FairDM takes it from a second record, the site, which Django keeps for every project. Your portal's site starts out called `example.com`, so until you change it every citation your portal writes gives `example.com` as its publisher.

You can change it only as a superuser. Open **Sites**, then **Sites**, and choose the one entry:

```text
Domain name    cores.example.org
Display name   Sediment Cores
```

The **Display name** you enter becomes the publisher of every citation, the DataCite metadata and the schema.org description that search engines read. The **Domain name** is your portal's address without `https://`. Neither changes your portal's own name on its pages, which the portal identity sets.

:::{admonition} Change the site before data is cited
:class: warning

A citation copied or a metadata record harvested while the site is still `example.com` keeps that publisher wherever it went. Set the display name when you set your portal's name, before the first dataset is made public.
:::
