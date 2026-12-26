# The projects list

The projects list shows every public project in the portal as a card, and everyone sees the same cards.

Open it from **Projects** in the navigation. Anyone can open it, signed in or not. A private project never appears here, not even for the people who work on it, because a list that changed with the viewer would show different people different portals. They reach their private projects from a link, or from their own page. The screen is at `/projects/`.

## The toolbar

A sentence under the title says what the list holds. The toolbar under it has these controls:

- **Search** matches a project's name, its portal ID and the values of its identifiers. It finds a name typed in part or with a letter wrong, [closest match first](../../adr/0048-the-site-search-matches-with-each-lists-own-search.md).
- **Sort** orders the list. The choices are Default order, Name (A-Z), Name (Z-A), Date added (newest first), Date added (oldest first) and Recently updated. The default order puts the most recently updated project first.
- **Filters** opens a panel from the side of the screen.
- **Add** opens [Create a project](create-a-project.md). Only signed-in people see it.

The panel holds these filters:

- **Status** keeps the projects at the stages you tick.
- **Has image** keeps the projects that have a cover image.
- **Owner** keeps the projects owned by the organizations you choose.
- **Tag** keeps the projects carrying a tag.
- **Contributor** keeps the projects the people you choose are credited on.
- **Keywords** keeps the projects carrying the keywords you tick. When the portal names keyword vocabularies, there is one filter for each vocabulary, labelled with the vocabulary's name.

Filters combine, so a project must match all of them. Under the toolbar, a line gives how many projects match and, once you have chosen a sort, "Sorted by" and its name. While a search or a filter is set, a **Clear all** button on that line removes them.

## The project cards

Each card is one link to the project's page. A card shows:

- the project's image, or an icon when it has none
- a **Project** badge and a badge for its status
- the number of public datasets in the project, or **No datasets**
- the project's name
- the first people credited on it, and the name of its owner organization
- a short piece of the abstract
- the project's keywords
- the portal ID, with a button that copies it
- when the project was last updated

The list shows 25 projects to a page, with page links under the last card.

## When it is empty

With nothing to show, the screen shows the heading **There's nothing here yet**. A signed-in person also sees the line "You haven't added any records yet. Click the button below to get started." and an **Add new** button.

When a search or filter matches nothing, the heading reads **No projects match**, with the line "Try other words or fewer filters." and a **Clear all** button.

## What you can do here

- Read a project by selecting its card, which opens [the project page](project-page.md).
- [Start a project with **Add**](projects.md#create-a-project).
- Find a project's datasets on the **Datasets** tab of its page, or search all of them on [the datasets list](../datasets/datasets-list.md).
