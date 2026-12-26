# Datasets

A dataset is the unit other people cite, so its metadata decides whether anyone else can find it, trust it and reuse it.

A dataset gathers a body of samples and measurements together with the facts that describe them: who made it, what it covers, how it was collected and under which licence others may use it. Where one dataset ends and the next begins is your team's decision. You might split by site, by season or by sample type. Who may open a dataset is decided by its [access](access.md), and when its data reaches everyone by its [publication](publication.md).

## Create a dataset

Create a dataset early, before the data exists, so that the work and the people behind it can be found. You need to be [signed in](../account/sign-in.md). To place the dataset in a project you need the **Can edit** level on that project, so [create the project](../projects/projects.md#create-a-project) first when it doesn't exist.

1. Select **Add dataset** on a project's page, or the **New dataset** tile on **Home**. The [Create a Dataset](create-a-dataset.md) screen opens.
2. In **Name**, type a name that says what the dataset holds. People find the dataset by this name.
3. In **Project**, choose the project the dataset belongs to, or leave it empty. You can attach it later on **Edit details**.
4. In **Licence**, keep the portal's default or choose another. The default is CC BY 4.0 unless the portal names another.
5. In **Visibility**, choose **Private** or **Public**. **Public** is selected when the screen opens, so change it to **Private** if only your team should open the dataset's page at first.
6. Select **Save & continue**.

You land on the new dataset's page, and a message says "Dataset successfully created." The dataset lists you on its **Contributors** tab with the **Can manage** level and the roles Creator, Project Member and Contact Person. A superuser can't be credited on a record, so a superuser creates the dataset without being listed.

Visibility covers the dataset's page and metadata only. The dataset holds no data yet, and its samples and measurements stay hidden from visitors until it is [published](publication.md). The **Ready to publish?** panel on the dataset page lists what is still missing.

## Edit a dataset

Select **Edit** in the header of the dataset page to open [Edit details](edit-details.md). You need the **Can edit** level. The screen changes the cover image, the name, the licence and the data publication, which is the paper or report that describes the dataset. Managers also see **Project** and **Visibility**, because those two fields change who has rights over the dataset. A change of project is refused when it would leave the dataset with nobody who can manage it.

Everything else about a dataset is edited from the panel that shows it, on [screens of their own](../editing-a-record/editing-a-record.md): descriptions, keywords, key dates and identifiers. The people credited, and what each may do, are [changed on the **Contributors** tab](../contributors/contributors.md). The portal ID is given by the portal and can't be edited.

## Browse its records

The dataset page has a **Samples** tab and a **Measurements** tab. Each lists the dataset's records in a table, one type at a time, with a tab for every type the portal registers and the count of the dataset's records of that type. You can [search, filter and sort a table](browse-samples-and-measurements.md), and select a name to open the record.

People who may import into the dataset also see an **Import** button on these tabs, and an **Import data** button on the page of an empty dataset. Both [turn a file into records](importing-records.md).

The tabs show records only to people who may see them. A public dataset that isn't published shows its records to its team alone, so a visitor sees no **Samples** or **Measurements** tab on it.

## Write reusable metadata

Metadata is what lets someone who has never met you judge a dataset. A value in a table is only a number until a reader can tell what was measured, on what, how, when and by whom. The reader is often a colleague a year later, or you after the fieldwork has faded from memory, so the metadata is the only thing that travels with the data. Work through these steps when you fill in a dataset, and again before the dataset is published.

1. Name the dataset for what it holds, where and when, such as "River water chemistry, Site B, 2024". Avoid a bare abbreviation or a number. Enter it in **Name** on Edit details.
2. Write the abstract on [Descriptions](../editing-a-record/descriptions.md). Say what the data is, why it was collected and what it covers, so that someone outside your field can tell whether it is useful to them.
3. Write the methods in the **Methods** area of the same screen. Name each instrument by make and model and give its calibration, the processing steps and the software. "pH meter" tells a reader nothing. "Hach HQ40d handheld meter, calibrated with pH 4.0, 7.0 and 10.0 buffers before each measurement" tells them whether their data is comparable.
4. Give units wherever a description states a number, in standard abbreviations such as `mg/L` and `°C`. Don't switch between units without saying so.
5. Record the collection period on [Key dates](../editing-a-record/key-dates.md). Enter each date as precisely as you know it, as a year, a month or a day.
6. Add the words people would search for on [Keywords](../editing-a-record/keywords.md), spelled the same way every time.
7. Record the dataset's DOI on [Identifiers](../editing-a-record/identifiers.md) if it has one.
8. Check **Licence** on Edit details, because it says what others may do with the data. If a paper describes the dataset, choose it in **Data publication**.
9. Credit everyone who made the dataset and choose a role for each. Name a contact person, because the readiness panel asks for one, and put people in the order the citation should name them.
10. Open the dataset page and read **Ready to publish?**. Work through each missing item with its **Fix** link until the panel says "Everything required is in place."
11. Read each screen again before you leave it. Check names and numbers for typos and check that a reader would understand each description without asking you.

Leave a field empty when you don't have the value yet. A placeholder such as "TBD" or "999" reads as data to the next person.

## What complete means

The **Ready to publish?** panel is the portal's definition of complete. It counts ten items and marks seven of them as required: an abstract, the methods, at least one creator, a named contact, a licence, some samples or measurements, and the collection period. Keywords, a linked related publication and a public dataset are recommended. The required items follow what DataCite asks of a dataset and what a data repository needs to accept a submission without help. Only people who may change the dataset see the panel, and it goes away once the dataset is both public and published.

A complete record helps four kinds of reader:

- **People deciding whether to reuse the data** read the abstract, the methods and the dates. A dataset with a one-line description is passed over.
- **Search** finds records through their names, descriptions, identifiers and keywords, so a record without them is hard to find however good the data is. Pages a visitor may open also describe themselves to search engines and appear in the portal's sitemap.
- **Repositories** that index or publish datasets need a fixed set of properties. A dataset that lacks them can't be submitted without someone filling the gaps by hand.
- **Scripts** that read the portal's API rely on typed fields. A date written as free text, or a unit left out of a value, is something a program can't recover.

The portal types what it can. A description belongs to one of a fixed set of types, so every dataset's abstract sits in the same place. A date has a type and can be partial, so a record can say "2021" when the day is unknown. An identifier has a type, and its value can name only one record in the portal.

The portal also keeps the history of a record in its structure and not only in prose. Each credit records a person or organization and the roles they held. A measurement always names the sample it was made on, even when that sample sits in another dataset. These links decide whether two results can be compared.

:::{admonition} A checklist can't judge quality
:class: note

The panel counts whether an abstract exists, not whether it is a good one. It can't tell whether what you entered is true, or whether a particular repository will accept the dataset. The quality of the metadata rests with the people who write it.
:::

## Delete a dataset

Deleting a dataset removes it with every sample and measurement it holds, and it can't be undone. A published dataset can't be deleted at all, because other people may cite it. You delete it with **Delete this dataset** on its page, as one of the [records that can be deleted](../editing-a-record/editing-a-record.md#deleting-a-record).
