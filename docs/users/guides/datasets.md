---
myst:
  html_meta:
    "description lang=en": "Create a dataset in a FairDM portal, choose its licence, and write metadata that lets other researchers find, trust and reuse your data"
    "keywords": "FairDM, dataset, licence, metadata, reuse, abstract, methods, portal user"
---

# Datasets

Your dataset is what other researchers find, cite and reuse, so what you write about it decides whether they can.

A dataset holds a body of samples and measurements together with the facts that explain them: who made it, what it covers, how the data was collected and what others may do with it. Where one dataset ends and the next begins is up to you and your team. You might split your work by site, by season or by the kind of sample. Create the dataset early, before the data is ready, so that the work and the people behind it can be found from the start.

## Create a dataset

You need to be signed in. To put the dataset in a project, you need the **Can edit** level on that project, so [start the project](projects.md) first if it doesn't exist yet.

1. On your project's page, select **Add dataset**, or select **New dataset** on **Home**.
2. In **Name**, type a name that says what the dataset holds, up to 300 characters.
3. In **Project**, choose the project the dataset belongs to, or leave it empty. You can choose only projects you can edit, and you can type to search them.
4. In **Licence**, keep your portal's default or choose another. The default is CC BY 4.0 unless your portal uses a different one.
5. In **Visibility**, choose **Private** or **Public**. **Public** is selected when the page opens, so change it if only your team should open the dataset for now.
6. Select **Save & continue**.

You're taken to your dataset's page, with the message **Dataset successfully created.** You're credited on its **Contributors** tab with the **Can manage** level and the roles Creator, Project Member and Contact Person.

Making a dataset public opens its page and its description to everyone. Its samples and measurements stay with your team until the dataset is [published](publication.md).

## Change its details

You need the **Can edit** level on the dataset, or on its project.

1. Open your dataset's page and select **Edit** in its header.
2. Change what you need:
   - **Cover image** is the picture on your dataset's page and card. Upload a JPEG, PNG or WebP file of up to 5 MB. A picture in a 3:2 shape, such as 1200 by 800 pixels, shows whole. Any other shape is cropped round its centre.
   - **Name**, up to 300 characters.
   - **Project** moves the dataset to another project, or out of one.
   - **Licence** says what others may do with your data.
   - **Visibility** decides who can open the dataset.
3. Select **Save & continue**.

You're back on your dataset's page, with the message **Saved** followed by the dataset's name. Only people with **Can manage** see **Project** and **Visibility**, because those two fields change who has rights over the dataset. You can't move a dataset to a project when the move would leave nobody able to manage it. When a paper describes your dataset, [link it as the data publication](literature.md#link-a-publication), and your dataset's citation becomes the paper's.

Your dataset's **Portal ID** never changes, so its permalink, which is built from it, is safe to put in a paper or an email.

## Choose a licence

Nobody can safely reuse data that carries no licence, because they can't tell what they're allowed to do with it. Until you choose one, your dataset's page shows **None chosen yet** for it. CC BY 4.0, the usual default, lets anyone share and adapt your data as long as they credit you. Choose a more restrictive licence only when you must, since it narrows who can build on your work.

You can change the licence until the dataset is published. Settle it before then, because people reuse your data under the licence it carried when they found it.

## See its records

To find a record in your dataset, open its **Samples** or **Measurements** tab and choose the tab for the record's type. [Search, filter and sort](finding-records.md) the table as you would any list, and select a name to open the record.

You can't add samples or measurements one at a time through a form. You [import them from a spreadsheet](importing-records.md) with **Import** on either tab, or **Import data** on the page of an empty dataset. You need the **Can edit** level to see those buttons.

Until your dataset is published, its records open only to people credited on it or on its project. A visitor to a public dataset that isn't published sees no **Samples** or **Measurements** tab, and the counts and charts on its page leave the records out.

## Write reusable metadata

Metadata is what lets someone who has never met you judge your data. A number in a table means nothing until the reader knows what was measured, on what, how, when and by whom. That reader is often a colleague a year from now, or you, after the details of the fieldwork have faded. Work through these steps when you first fill in a dataset, and again before it's published.

1. Name the dataset for what it holds, where and when, such as "River water chemistry, Site B, 2024". A bare abbreviation or number tells a stranger nothing.
2. On your dataset's page, select **Write a description**, or **Edit** on the descriptions once there are some, and [write the **Abstract**](editing-and-deleting.md). Say what the data is, why you collected it and what it covers, so that someone outside your field can tell whether it's useful to them.
3. On the same page, write the **Methods**. Name each instrument by make and model, with its calibration, the processing steps and the software. "pH meter" tells a reader nothing. "Hach HQ40d handheld meter, calibrated with pH 4.0, 7.0 and 10.0 buffers before each measurement" tells them whether their data compares with yours.
4. Give units wherever you state a number, in standard abbreviations such as `mg/L` and `°C`, and say so whenever you switch units.
5. Record the **Collection Start Date** and **Collection End Date** among the dataset's dates. Enter each as precisely as you know it, as a year, a month or a day.
6. Add the keywords people in your field would search for, spelled the same way every time.
7. Add the dataset's DOI to its identifiers once a repository has given it one.
8. Check the licence, and [link the paper](literature.md#link-a-publication) that describes the dataset if there is one.
9. On the **Contributors** tab, [credit everyone](contributors.md) who made the dataset and choose a role for each. Name a Contact Person, and put people in the order the citation should name them.
10. Read the **Ready to publish?** panel on your dataset's page and work through each missing item with its **Fix** link, until it says **Everything required is in place.**
11. Read each description again as a stranger would. Check names and numbers for typos, and make sure nothing needs you there to explain it.

Leave a field empty when you don't know the value yet. A placeholder such as "TBD" or "999" reads as data to the next person.

## Ready to publish?

Before your dataset is published it needs seven things: an abstract, the methods, at least one creator, a named contact, a licence, some samples or measurements, and the collection period. Keywords, a linked related publication and a public dataset are recommended. The required items follow what a data repository needs to accept your dataset without asking you for more. You track them in the **Ready to publish?** panel on your dataset's page, which you see while you can change the dataset, until it's both public and published.

A complete record pays off with everyone who meets your data:

- **Researchers deciding whether to reuse it** read the abstract, the methods and the dates. A dataset with a one-line description gets passed over.
- **Search engines and the portal's search** find records by their names, descriptions, identifiers and keywords. Without them, good data stays hidden.
- **Data repositories** need a fixed set of facts. A dataset that lacks them can't be submitted until someone fills the gaps by hand.
- **Scripts that read the portal** rely on typed values. A date written as free text, or a value without its unit, is something a program can't recover.

```{admonition} A checklist can't judge quality
:class: note

The panel tells you that an abstract exists, not that it's a good one. It can't tell whether what you wrote is true, or whether a particular repository will accept your dataset. Only you and the others who write the metadata can make it good.
```

## Delete a dataset

Deleting a dataset removes every sample and measurement in it, for good. You need the **Can manage** level. You can't delete a published dataset at all, because other people may already cite it. You [delete a dataset](editing-and-deleting.md#delete-a-record) the same way as any other record.
