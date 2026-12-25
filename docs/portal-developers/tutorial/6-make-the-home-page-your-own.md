# 6. Make the home page your own

A portal introduces itself on its home page, and a few settings and one template give it your community's words, colours and sections.

This part writes the sediment portal's description and the words at the top of its home page, gives it a theme, adds a section about its funder and writes the pane beside the sign-in form. It builds on the portal you shaped in [part 5](5-shape-the-forms-tables-and-filters.md), and it ends with the changed home page and sign-in page in your browser.

## Write the words

Open `config/settings.py` and add these lines at the end of the file:

```{literalinclude} ../example/config/settings.py
:language: python
:caption: config/settings.py
:start-at: PORTAL_DESCRIPTION
:end-before: MVP_CONFIG
```

`PORTAL_DESCRIPTION` is what the about section of the home page says. `HOME_PAGE_CONFIG` sets the words at the top of the page, the hero. `{site_name}` in the title becomes the portal's name, `Sediment Cores`, and `lead` is the sentence under it. The hero takes [a few more keys](../guides/home-page-and-look.md#the-home-pages-words), such as a small line above the title, the logo and a picture beside the words.

## Choose the theme

Add these lines below them:

```{literalinclude} ../example/config/settings.py
:language: python
:caption: config/settings.py
:start-at: MVP_CONFIG
:end-before: LOGGING
```

The page is drawn in a [daisyUI](https://daisyui.com/) theme. `default` names the theme for a visitor who has no preference, and `dark` the one for a visitor whose device prefers dark pages. The line changes the `theme` key only, so the rest of `MVP_CONFIG` stays as FairDM set it.

## Add a section

The home page is a stack of sections, each in a template block that a template of your own can add to. Create a folder `sediments/templates/fairdm`, and a file in it named `landing.html`, with these lines:

```{literalinclude} ../example/sediments/templates/fairdm/landing.html
:language: django
:caption: sediments/templates/fairdm/landing.html
```

`{{ block.super }}` draws FairDM's about section first, so the new section follows it. The section names a funder, so change `Supported by the German Research Foundation` to your own funder's name. A portal's templates are found before FairDM's, so this file replaces FairDM's page of the same name, and the [guide](../guides/home-page-and-look.md#a-section-of-your-own) shows how to place a section anywhere on the page.

## Write the sign-in pane

The sign-in page shows its form on one side and a pane that names the portal on the other. Create a folder `sediments/templates/cotton/entrance`, and a file in it named `aside.html`, with these lines:

```{literalinclude} ../example/sediments/templates/cotton/entrance/aside.html
:language: django
:caption: sediments/templates/cotton/entrance/aside.html
```

The pane is a component that receives the portal's name, and `<c-vars>` declares what it receives. Its own words are the text you write in the file.

## See the result

1. Restart the portal, so that it reads the settings and the new templates.

   ```bash
   docker compose restart django
   ```

2. Open <http://localhost:8000>, and reload it after a minute if it does not open at first.

   The hero is headed **Welcome to Sediment Cores**, with `Find a core, read what was measured on it and cite the data.` under it.

   ```{image} images/6-home-hero.png
   :alt: The top of the home page, headed Welcome to Sediment Cores, with the sentence Find a core, read what was measured on it and cite the data under it.
   :width: 100%
   ```

3. Scroll down. The about section says `Sediment cores from lakes and coastal seas, sampled down to the centimetre.`

   ```{image} images/6-home-about.png
   :alt: The about section of the home page, which says Sediment cores from lakes and coastal seas, sampled down to the centimetre.
   :width: 100%
   ```

4. Under it, the new section is headed **Supported by the German Research Foundation**.

   ```{image} images/6-home-funding.png
   :alt: A section of the home page headed Supported by the German Research Foundation, under the small heading Funding.
   :width: 100%
   ```

5. Open <http://localhost:8000/account-center/login/>. The form is on the left, and the pane on the right names **Sediment Cores** and says `Sediment cores from lakes and coastal seas, open to everyone.`

   ```{image} images/6-sign-in-pane.png
   :alt: The sign-in page, with the form on the left and a pane on the right that reads Sediment Cores, Sediment cores from lakes and coastal seas, open to everyone.
   :width: 100%
   ```
