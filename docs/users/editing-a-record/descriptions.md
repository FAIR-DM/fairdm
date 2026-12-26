# Descriptions

The Descriptions screen is where the prose about a record is written, in one labelled text area for each kind of description the record supports.

Projects, datasets, samples and measurements all have it. The screen is the same on all four, and only the areas differ.

## Where to find it

Open the record's page and choose **Edit** on its descriptions panel, or on the **Notes** panel of a sample or measurement. The address is the record's own address followed by `descriptions/`, such as `/datasets/<portal ID>/descriptions/`. The same pattern holds for `/projects/`, `/samples/` and `/measurements/`.

The **Edit** control appears when you may change the record.

## The text areas

The screen has one text area for each description type the record's kind offers. Each is labelled with the type's name and carries the type's definition as help text. Every area is optional and holds one passage. An area takes markdown and up to 20,000 characters.

| Record | Areas, in the order the screen shows them |
|---|---|
| Project | Abstract, Introduction, Background, Objectives, Expected Output, Conclusions, Other |
| Dataset | Abstract, Methods, Series Information, Technical Information, Other |
| Sample | Collection, Preparation, Storage, Destruction, Other |
| Measurement | Conditions, Preparation, Tear Down, Other |

### When an area is empty

An empty area means the record has no description of that type. The record's page leaves it out or shows its own empty message. A sample's **History** reads "No history has been recorded for this specimen." and a measurement's procedure reads "No details of how this measurement was made have been recorded."

## Where each one appears

On a sample's page, **Other** is the **Notes** panel and **Collection**, **Preparation**, **Storage** and **Destruction** are the notes of the matching steps in **History**. On a measurement's page, **Other** is **Notes**, and **Preparation**, **Conditions** and **Tear Down** are the notes of the steps in **How it was measured**. A project's and a dataset's descriptions appear on their own pages.

## The buttons

The screen ends with **Save & continue** and **Save & continue editing**. Both save and open the record's page, which shows "Saved" followed by the record's name.

## What you can do here

- [Write, change or remove a description](editing-a-record.md#descriptions), then save.
- Leave without saving by going back to the record's page.
- Change the record's other details, starting from [Editing a record](editing-a-record.md).
