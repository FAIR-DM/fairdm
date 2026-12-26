# Create a Dataset

The Create a Dataset screen starts a dataset with the four facts every dataset needs: its name, its project, its licence and who may see it.

Everything else is filled in afterwards on the dataset's own screens. Open it with **Add dataset** on [a project's page](../projects/project-page.md), or with the **New dataset** tile on **Home**. The screen is at `/datasets/create/`. A visitor who isn't signed in is sent to sign in first.

## The form

The form has these fields, in this order:

- **Name** is required, up to 300 characters. The help text reads "Give your dataset a descriptive name that reflects its purpose and content. This will help others discover and understand your data."
- **Project** is optional. The list offers the projects you hold at least the **Can edit** level on, and you type to search it. The help text reads "Select the research project this dataset belongs to. Datasets can be organized under projects for better management."
- **Licence** is required. The portal's default licence is chosen when the screen opens, which is CC BY 4.0 unless the portal names another. The help text explains that CC BY 4.0 allows sharing and adaptation with attribution.
- **Visibility** has two options, **Private** and **Public**. **Public** is selected when the screen opens. The help text reads "Whether this dataset's metadata may be read by anyone using the portal. The data held beneath the dataset is governed separately."

Visibility governs the dataset's page and its metadata. It doesn't release the samples and measurements the dataset holds, which stay hidden until the dataset is published. A dataset created in any other way than this form starts private, because the form and the dataset [decide their defaults separately](../../adr/0009-a-form-default-and-a-model-default-may-differ.md).

## The buttons

The form ends with **Save & continue** and **Save & continue editing**. Both create the dataset and open its page, where a message says "Dataset successfully created." When a field is wrong, the form stays open with the error beside the field and nothing is created.

## What is recorded for you

The dataset lists you as a contributor with the **Can manage** level and the roles Creator, Project Member and Contact Person. A superuser can't be credited on a record, so nothing is recorded for one.

## What isn't on this screen

The cover image and the data publication are on [Edit details](edit-details.md). The descriptions, keywords, dates and identifiers each have a screen reached from the panel of [the dataset page](dataset-page.md) that shows them.

## What you can do here

- [Create the dataset](datasets.md#create-a-dataset) by filling the fields and selecting **Save & continue**.
- [Fill in the rest from the new dataset's page](datasets.md#write-reusable-metadata).
