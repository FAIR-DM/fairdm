# Edit details

The Edit details screen changes a measurement's own fields: its name, image, **Local ID**, location and the values its type records.

Descriptions, keywords, dates and identifiers have screens of their own. Every measurement type has this screen, and each type decides which fields it offers.

## Where to find it

Open the measurement's page and choose **Edit** in its header. The same screen opens from **Edit** on the type's own panel and on the location panel. The address is `/measurements/` followed by the measurement's portal ID and `/edit/`.

The **Edit** controls appear when you may change the measurement. Anyone else who asks for the address is told the measurement does not exist, sent to sign in, or refused, depending on whether they may open the measurement at all.

## The form

The form is the one the measurement's type is registered with, less the fields that would move the measurement. The dataset and the sample are never offered. These fields come with every measurement, and a type can leave any of them out:

| Field | What it holds |
|---|---|
| name | The measurement's name. A measurement with no name is shown by its portal ID |
| image | A picture of the measurement |
| Local ID | The creator's own identifier for the measurement within its dataset |
| location | A point in WGS 84, with an elevation in metres above mean sea level and an uncertainty in metres |

The type's own fields follow, such as a value and its uncertainty, each labelled with the help text its type gives it. A field that is refused shows what is wrong beside it.

## The buttons

The screen ends with **Save & continue** and **Save & continue editing**. Both save the form and open the measurement's page, which shows "Saved" followed by the measurement's name, or its portal ID when it has none.

## What you can do here

- [Save your changes](measurements.md#editing-a-measurement).
- Leave without saving by going back to the measurement's page.
- [Set a location](measurements.md#locations).
- Change the measurement's other details on their own screens, starting from [Editing a record](../editing-a-record/editing-a-record.md).
