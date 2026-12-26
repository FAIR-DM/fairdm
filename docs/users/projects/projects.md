# Projects

A project gives the datasets of one piece of research a shared name, a team and a stage, so that people can find the work before the data is ready.

A project is the outermost container in a portal. It stands for a grant, a campaign or a collaboration, and it holds datasets, which hold the samples and measurements. It says who is working on the research and how far it has got, and it takes no part in the science. A dataset doesn't need a project, so you can share data without one.

## What a project holds

A project has a handful of fields of its own and the same descriptions, keywords, dates, identifiers and credited people as every other record:

- a **Project name**, an optional cover image and an optional owner organization
- a **Status**, which says what stage the research is at
- a **Visibility**, which says who may open the project
- a start and end date, an abstract and a DOI, all recorded on screens of their own
- any funding awards, which the project page shows

The portal fixes this shape. A portal developer can add fields to sample and measurement types, but never to projects, so a project looks the same on every portal. [The project page](project-page.md) shows everything a project holds in one place, and its **Metadata readiness** panel lists what the team still has to add.

## Create a project

Create a project early, before there is data, so that colleagues and other researchers can see what you are working on. You need to be [signed in](../account/sign-in.md).

1. Open **Projects** in the navigation and select **Add**. The **New project** tile on **Home** opens the same screen.
2. On the [create screen](create-a-project.md), type the project's full name in **Project name**. People find the project by this name, so avoid an internal abbreviation.
3. In **Status**, choose the stage the project is at.
4. In **Visibility**, choose **Private** or **Public**. **Public** is selected when the screen opens, so change it to **Private** if the project shouldn't be seen yet.
5. Select **Save & continue**.

You land on the new project's page, and a message says "Project successfully created." The project lists you on its **Contributors** tab with the **Can manage** level and the roles Creator, Project Member and Contact Person. A superuser account can't be credited on a record, so a superuser creates the project without being listed.

The new project is bare. The **Metadata readiness** panel on its page lists what is missing, and each item has a **Fix** link to the screen that adds it. Start with the abstract on [Descriptions](../editing-a-record/descriptions.md) and the project's dates on [Key dates](../editing-a-record/key-dates.md). Add the first dataset with [**Add dataset**](../datasets/datasets.md#create-a-dataset) on the project page.

## Choose a status

The **Status** says what stage the research is at, and it shows as a badge on the project's card and on its page. The choices are Concept, Planning, In progress, Complete and Searching for collaborators. A new project starts at Concept unless you choose another.

Only **Searching for collaborators** does anything beyond labelling. It puts a notice at the top of the project page that says "This project is looking for collaborators." and names the contact person, or the first project leader when nobody is the contact, with a **View profile** button. Name a contact on the [Contributors](../contributors/contributors.md) tab before you choose it, so that people know who to write to.

## Edit a project

You change a project's own fields on [**Edit details**](edit-details.md), which you open with **Edit** in the header of the project page. You need the **Can edit** level on the project.

The fields that change who has rights over the project, **Visibility** and **Owner organization**, are shown only to managers. A manager holds the **Can manage** level on the project, or a portal role that can change every project, such as Data Curator. The rest of a project is edited from the panel that shows it:

- the abstract and other descriptions on [Descriptions](../editing-a-record/descriptions.md)
- free keywords on [Keywords](../editing-a-record/keywords.md)
- the start and end dates on [Key dates](../editing-a-record/key-dates.md)
- the DOI, grant number and proposal ID on [Identifiers](../editing-a-record/identifiers.md)
- the people credited, and what each may do, on [Contributors](../contributors/contributors.md)

The portal ID is given by the portal and can't be edited. Funding is shown on the project page, and no screen in the portal changes it.

## Public or private

A project is public or private, and the choice reaches further than the project. A private project is [invisible](../datasets/access.md#visibility-and-publication) to anyone who holds no level on it, and so is every dataset inside it, whatever the dataset's own visibility says. People who work on a dataset in a private project can still open it if they hold a level on the dataset.

The **Projects** list shows public projects only, to everyone alike. People who work on a private project reach it from a link, or from their own page.

The create form offers **Public** first, but a project created in any other way starts private. The form and the project [decide their defaults separately](../../adr/0009-a-form-default-and-a-model-default-may-differ.md). A manager changes the visibility at any time on **Edit details**.

## Delete a project

Deleting a project removes it together with every dataset, sample and measurement inside it, and it can't be undone. You need the **Can manage** level on the project. You delete it with **Delete this project** on its page, which [refuses](../editing-a-record/editing-a-record.md#what-refuses-it) while the project holds a public or published dataset.
