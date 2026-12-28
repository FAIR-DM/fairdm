# Portal identity

You give your portal its name, a few sentences about what it is for, its logos and the organization that runs it. Your changes show on the next page, with no restart.

When your portal is new, it shows the name its developer gave it and FairDM's own logo. Your identity replaces both with what your community recognises, and adds the description and the governing authority that a visitor reads on the home page and beside the sign-in form. It lives in the database rather than in the settings, so you change it without asking whoever deploys your portal.

You need the Portal Administrator role or the superuser account.

## Name and description

Open **Identity**, then **Portal Identity**. There is only one, so the screen opens straight on its form. For the sediment cores portal you enter:

```text
Name           Sediment Cores
Short Name     Cores
Description    Sediment cores from lakes and coastal seas, sampled down to the centimetre.
Keywords       Sedimentology, Palaeoclimate
```

Your **Name** heads every page of the administration interface and replaces the portal's name in its header and on the home page, which reads "Welcome to Sediment Cores". Use **Short Name** where the full name does not fit. Your **Description** is what the about section of the home page says, and it also shows beside the sign-in and sign-up forms. You choose **Keywords** from your portal's controlled vocabularies, and they show as badges in the about section.

Until you save a name, your portal uses the name in its settings, and the administration interface reads **Portal Administration**. Until you save a description, the home page uses the description in the settings, if it has one.

You can write the name, the short name and the description in each language your portal offers. The form shows a tab for each language, and a visitor reads the version in their language, or the default language's version when theirs has none.

## Logos and icons

Under **Portal Branding** you give four images: a logo and an icon, each for the light theme and the dark theme. Your logos replace FairDM's in the portal's header. Upload PNG, JPEG or ICO files, because SVG is refused. A logo for the light theme reads best as a PNG with a transparent background, so it sits on the page rather than in a box.

To go back to FairDM's logo, tick **Clear** beside an image and save.

## The governing authority

The governing authority is the organization that runs your portal, such as a university department or a research consortium. Choose **Manage Governing Authority** on the portal identity, or open **Identity**, then **Governing Authority**. You fill in its **Name**, **Short Name**, **Description**, **URL** and **Contact**, and its own logos and icons under **Authority Branding**. The **Contact** is an email address for your portal's visitors.

The home page's about section and the sign-in page name the authority and link its name to the **URL**. If you leave the authority empty, those pages name no one.

## The site record

Every citation your portal writes names a publisher, and the portal takes it from a second record, the site, which Django keeps for every project. The site starts out called `example.com`, so until you change it every citation gives `example.com` as its publisher.

You change it only as a superuser. Open **Sites**, then **Sites**, and choose the one entry:

```text
Domain name    cores.example.org
Display name   Sediment Cores
```

Your **Display name** becomes the publisher of every citation and of the schema.org description that search engines read. The **Domain name** is your portal's address without `https://`. Neither changes your portal's name on its pages, which the portal identity sets.

:::{admonition} Change the site before data is cited
:class: warning

A citation someone copied or a metadata record a harvester collected while the site is still `example.com` keeps that publisher wherever it went. Set the display name when you set your portal's name, before the first dataset is made public.
:::
