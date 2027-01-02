# Publication

Make your dataset public when you're ready to tell people what it holds, and publish it when you're ready to release the data itself.

You can describe your work openly long before the data is ready to share, because the two steps are separate. When you make a dataset public, anyone can open its page: the description, dates, identifiers and the counts it shows. When it's published, its samples and measurements are released too. Neither step gives your dataset a DOI. That comes from a data repository, outside the portal.

## Public or published

You can tell where your dataset stands from the badge on its page:

- **Private**: only the people credited on it, or on its project, can open it.
- **Unpublished**: anyone can read the dataset's page, but its samples and measurements stay hidden from everyone outside your team.
- **Published**: anyone can open the dataset and everything in it.

You set the first two yourself with **Visibility**. Publishing is a separate step, so you can't release your data by accident while editing a description.

## Make it public

Make your dataset public when you want the community to find it, cite it, or know it's coming. You need **Can manage** on the dataset or its project, because only managers see **Visibility**.

1. Open the dataset's **Contributors** tab and check who holds **Can edit** or **Can manage**. Going public changes nobody's level, so they can all still change the dataset.
2. Select **Edit** in the dataset's header.
3. Under **Visibility**, choose **Public**.
4. Select **Save & continue**.
5. Open the dataset's link in a private browser window to see it as a stranger does.

Anyone can now open your dataset's page and find it in the datasets list. Its badge reads **Unpublished**, and visitors are told that the records open to everyone once the dataset is published.

A dataset's visibility decides who can open it, whatever its project's visibility is. A public dataset in a private project is open to everyone, though the project's own page stays private.

To take it out of public view again, [make it private](access.md#keep-work-private) in the same place. You can do that only while the dataset is unpublished.

## Publish it

You can't publish a dataset yourself yet. Ask whoever runs your portal, who publishes it from the portal's administration pages. Managers see a **Publish** button beside the **Ready to publish?** list on the dataset page, but it's switched off. You will be able to publish a dataset from its own page *[planned]*.

Before you ask, [work through **Ready to publish?**](datasets.md#ready-to-publish) on your dataset's page until nothing required is missing, such as an abstract, a licence or someone named as the contact.

```{admonition} Settle the licence first
:class: warning
People reuse a published dataset under the licence it carried when they found it. If you change the licence later, copies of the metadata held elsewhere aren't updated. Choose the licence before your dataset is published.
```

## Once it's published

When your dataset is both public and published:

- Everyone can open its **Samples** and **Measurements** tabs, and the counts, charts and map on its page.
- Its samples and measurements appear in the portal-wide lists and tables.
- Its badge reads **Published**, and its card in the datasets list says how many samples and measurements it holds.
- The **Ready to publish?** list leaves the page.

You can no longer delete it, because other people may already cite it and rely on its data. A project that holds a published dataset can't be deleted either, though a project with only public, unpublished datasets can. If the data turns out to be wrong, record a [withdrawal date](editing-and-deleting.md#record-key-dates) among the dataset's dates instead. The page then tells visitors the dataset was withdrawn on that date, and that it's kept so existing citations still work.

Publishing also locks the dataset against three changes, because other people may cite it and reuse its data:

- **It stays public.** A published dataset can't be made private. The page refuses the change with **A published dataset stays public: other people may cite it. Only a granted takedown request can withdraw it.**
- **Its records can't be deleted.** The samples and measurements of a published dataset have no delete option, and their delete page says they can't be deleted.
- **Nothing more can be added to it.** A published dataset has no **Add a sample**, **Add a measurement** or **Import** button, its add page answers that you may not use it, and **Undo this import** is no longer offered on its past imports. You can still read its past imports and download the type templates.

A dataset's project plays no part in this. A published dataset's records are open to everyone whether its project is public or private.

## DOIs

A DOI is issued by a data repository once it has accepted your dataset and committed to keeping it. Your portal doesn't issue DOIs, and publishing a dataset in the portal is not the same as publishing it in a repository. A published dataset has been released by your portal. It hasn't been accepted by a repository.

When a repository gives your dataset a DOI, add it to the dataset's [identifiers](editing-and-deleting.md#add-identifiers). It's looked up at doi.org when you save, so a typo is caught early. From then on:

- The dataset page shows the DOI as a link.
- The dataset's citation points to the DOI instead of the portal page. Without one, it uses the dataset's **Permalink**, and a note on the page says so.

If your dataset is described in a paper or report of its own, [choose that publication](literature.md#link-a-publication) as its **Data publication**. Readers are then asked to cite the publication rather than the dataset page.

## Preparing for a repository

You move your dataset into a repository yourself, outside the portal, and two things here help you get there. **Ready to publish?** shows you the gaps before the repository finds them. **Metadata** on your dataset's page gives you its description in [DataCite form](metadata-formats.md), which repositories read. In that form, the people your dataset's citation names become its creators, and everyone else you credited becomes a contributor.

Neither submits anything for you, and a repository may ask for more than you've recorded here.
