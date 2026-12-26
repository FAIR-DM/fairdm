# 5. Add samples

A dataset is worth citing once it holds the samples and measurements it describes.

This part adds four sediment samples to your dataset by importing a small file. It ends with the four samples listed in the dataset. It builds on the dataset from [part 4](4-create-a-dataset.md), and it needs the **Can edit** level on the dataset or the project above it, which you have because you created them.

## Write the file

The portal reads a CSV file, with the headings in its first row and one sample on each row after it. Type these lines into a text editor and save the file as `lake-aurelia-cores.csv`, or type the same cells into a spreadsheet and save it as CSV:

```text
Name,Local ID,Core number,Depth,Collected on
Core 14 at 30 cm,C-14-30,C-14,0.30,2024-06-14
Core 14 at 60 cm,C-14-60,C-14,0.60,2024-06-14
Core 14 at 90 cm,C-14-90,C-14,0.90,2024-06-14
Core 14 at 120 cm,C-14-120,C-14,1.20,2024-06-14
```

A sediment sample needs a **Name** and a **Core number**, and every other column may be left out. **Depth** is in metres, and **Collected on** takes a year, a year and month, or a full date.

## Import it

1. On the dataset's page, in the **What it holds** panel, select **Import data**.
2. In the window that opens, choose **Sediment samples**. The page is headed **Import sediment samples**.
3. Under **Your file**, select **Choose a file** and pick `lake-aurelia-cores.csv`.
4. Leave **What the file may do** and **An empty cell** as they are, and select **Upload and check**.

The portal reads every row and writes nothing yet. The page is headed `lake-aurelia-cores.csv is ready to import` and says that importing adds 4 new sediment samples.

5. Select **Import 4 rows**.

## What you see

The import runs in the background and takes a moment. The page is then headed `lake-aurelia-cores.csv was imported`, with the line **Added 4 sediment samples**. Select **See the sediment samples** to open the dataset's list of them, which shows the four names and depths from your file. On the dataset's page, the **Samples** figure now reads 4.

If a row cannot be read, the page lists the rows that need changes and writes nothing, because a file goes in whole or not at all. Correct the file and choose **Upload a corrected file**.

[Importing records](../datasets/importing-records.md) teaches the other columns, how a row finds a record you already have, and how to undo an import.
