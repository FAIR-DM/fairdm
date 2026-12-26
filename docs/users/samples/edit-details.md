# Edit details

The Edit details screen changes a sample's own fields: its name, image, **Local ID**, status, location and whatever its type adds.

Descriptions, keywords, dates and identifiers have screens of their own. Every sample type has this screen, and each type decides which fields it offers.

## Where to find it

Open the sample's page and choose **Edit** in its header. The same screen opens from **Edit** on the type's own panel and on **Location**. The address is `/samples/` followed by the sample's portal ID and `/edit/`.

The **Edit** controls appear when you may change the sample. Anyone else who asks for the address is told the sample does not exist, sent to sign in, or refused, depending on whether they may open the sample at all.

## The form

The form is the one the sample's type is registered with, less the field that would move the sample to another dataset. These fields come with every sample, and a type can leave any of them out:

| Field | What it holds |
|---|---|
| name | The sample's name |
| image | A picture of the sample |
| Local ID | The creator's own identifier for the sample within its dataset |
| status | **Available**, **In Use**, **Stored**, **Destroyed** or **Unknown** |
| location | A point in WGS 84, with an elevation in metres above mean sea level and an uncertainty in metres |

The type's own fields follow, each labelled with the help text its type gives it. A field that is refused shows what is wrong beside it.

## The buttons

The screen ends with **Save & continue** and **Save & continue editing**. Both save the form and open the sample's page, which shows "Saved" followed by the sample's name.

## What you can do here

- [Save your changes](samples.md#editing-a-sample).
- Leave without saving by going back to the sample's page.
- [Set a location](samples.md#locations).
- Change the sample's other details on their own screens, starting from [Editing a record](../editing-a-record/editing-a-record.md).
