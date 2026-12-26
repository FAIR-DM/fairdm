# Samples and measurements

As a Data Curator you can repair any sample or measurement in your portal, add one on someone's behalf and record how samples relate. Each one belongs to a type your portal registers, such as a sediment sample or a grain size measurement.

The people working on a dataset usually add its samples and measurements, on its pages or through an import. You step in, as a Data Curator, when that cannot happen: a dataset whose team has left, a measurement made by one laboratory on another team's sample, or a sample that was cut from another and needs the link recorded. This guide uses the sediment cores portal, whose types are **sediment sample** and **grain size measurement**, and builds on [Projects and datasets](projects-and-datasets.md). You need the Data Curator role or a superuser account.

## The lists

Under **Sample**, then **Samples**, you see the samples of every type together, and under **Measurement**, then **Measurements**, the same for measurements. Each type your portal registers also has a list of its own, in the section of the app that defines it, such as **Sediments**, where the columns, filters and search can include the type's own fields. When you choose a name in either list, the form of that record's type opens.

You see samples and measurements in private datasets on the lists too. You can filter by type, by dataset, by status for samples and by sample for measurements, and by date added. The **Dataset** filter offers you every dataset in your portal, private ones included.

## Adding a sample

1. Open **Sample**, then **Samples**, and choose **Add sample**.
2. Under **Type**, choose the sample's type, such as **sediment sample**, and choose **Save**. A portal with one sample type skips this page.
3. Enter the **Name** and search for the **Dataset** the sample belongs to. Every dataset is offered, private ones included.
4. Enter the **Local ID**, the name the sample has in its team's own records, if it has one, and its **Status**: **Available**, **In Use**, **Stored**, **Destroyed** or **Unknown**, the default.
5. Fill in the type's own fields, and the **Location** with its **Elevation** and **Uncertainty**, if you know them. Elevation and uncertainty need a location.
6. Choose **Save**.

You'll find the sample's portal ID, beginning with `s`, in the folded **Metadata** section. You can't save a sample without a type, or change its type afterwards, so if you enter a sample under the wrong type, delete it and enter it again.

You add measurements the same way, from **Measurement**, then **Measurements**, with **Add measurement**. A measurement needs the **Sample** it was made on as well as its **Dataset**, and takes an optional **Image** where a sample takes a local ID and status. Its portal ID begins with `m`.

:::{admonition} A type's own permissions
:class: note

To add or change a record of a type, you need the permissions of that type. The Data Curator role holds them for every type your portal registers, including one added after the role was installed. A group your portal made for itself needs them given explicitly, and the type list offers only the types its members may add.
:::

## Rows beneath the fields

Below the fields of a sample's or measurement's form, you find tables for its descriptions, dates and identifiers, each type at most once, and for its contributors. A sample's form has one more, for its relationships to other samples, described below. Each table starts empty and has an **Add another** link.

A date takes a year (`2024`), a year and month (`2024-06`) or a full date (`2024-06-01`). An identifier's value is written without a prefix such as `https://doi.org/`, and no two records in your portal, of any kind, can share one. A sample's **IGSN** is a DataCite DOI such as `10.58052/IESO00001`, or an older handle beginning `10273/`.

In the contributors table you credit a person or organization on the record, with their roles, the organization they are credited from, a **Level** and whether they appear **In the citation**. The level is what gives access, as on the record's **Contributors** tab in the portal: **Can view**, **Can edit** or **Can manage**. A person saved with an empty level is credited and gets no access. When you save a record in the administration interface, nobody is credited on your behalf, so the record's access still comes from its dataset and project until someone is given a level here.

## Measuring another team's sample

A laboratory often measures samples that another team collected, and keeps its results in a dataset of its own. Record such a measurement against the collectors' sample, with the laboratory's dataset as its **Dataset**. The **Sample** search offers you every sample in your portal, whatever dataset it is in. Neither record moves.

Each dataset then decides for its own records. Who may open the measurement is decided by the measurement's dataset alone, and a level on the sample's dataset gives no access to it. In a list of measurements, a visitor who may open the measurement but not its sample reads "Unpublished" in place of the sample's name. A measurement with no location of its own shows its sample's location, but only to a visitor who may open the sample.

You move a measurement or sample to another dataset by changing its **Dataset**. The portal refuses the move when nobody who can sign in would be able to manage the record there, with "Nobody who can sign in would be able to manage this measurement there. Choose another, or give someone the "Can manage" level on it first."

## Samples taken from samples

You record a sample cut from a core, or split from a larger specimen, as a child of the sample it came from. You record the link on the child:

1. Open the child sample.
2. Under **Sample relationships**, choose **Add another Sample relationship**.
3. Leave **Type** as **child of**, the only type offered, and choose the parent sample as **Target**.
4. Choose **Save**.

The child's page in the portal then names its parent, and the parent's page lists the child. In the administration interface you see the link only on the child. The portal refuses three links wherever they are saved: a sample related to itself, which reads "Sample cannot relate to itself", a link whose reverse already exists, which begins "Circular relationship detected", and the same link twice. To remove a link, tick **Delete** on its row and save.

## Deleting

As a Data Curator you can delete samples and measurements with the list's **Delete selected** action. You can't delete a sample while a measurement was made on it, so delete or move its measurements first. When you delete a dataset, its samples and measurements go with it, as [Projects and datasets](projects-and-datasets.md#deleting) describes.
