# 3. Share a dataset

Share a dataset so other researchers can find, cite and reuse it, with its samples, the names of the people who made it, and a page anyone can open.

In this part you create a dataset in your Lake Aurelia project, import four sediment samples from a small file, credit your colleague for collecting them and then open the dataset's page to everyone. You end by opening it as someone who isn't signed in. You carry on from [part 2](2-start-a-project.md), with the project and the colleague you added there.

## Create the dataset

1. On your project's page, in the **Datasets** panel, select **Add dataset**.
2. On the page headed **Create a Dataset**, type `Lake Aurelia core C-14` in **Name**.
3. In **Project**, type `Lake Aurelia` and choose `Lake Aurelia sediment cores` from the list.
4. Leave **Licence** as it is. It's the licence your portal uses for new datasets, usually CC BY 4.0, which lets anyone reuse the data as long as they credit you.
5. In **Visibility**, choose **Private**.
6. Select **Save & continue**.

You land on the dataset's page, with the message **Dataset successfully created.** A **Private** badge sits beside its name, and a notice reads **This dataset is private. Only people with access to it can open this page.** While you're still working on a dataset, keep it private. Only you and the people who hold a level on it or on its project, such as your colleague, can open it.

## Describe it

1. In the **About** panel, select **Write a description**.
2. On the page headed **Descriptions**, type this in **Abstract**:

   ```text
   Sediment samples cut from a 1.2 m core taken at the deepest point of Lake Aurelia
   in 2024, with the depth and collection date of each.
   ```

3. Type this in **Methods**:

   ```text
   The core was taken with a gravity corer and cut into slices at 30 cm intervals.
   ```

4. Select **Save & continue**.

You're back on the dataset's page with the message **Saved Lake Aurelia core C-14.** Your abstract replaces the invitation to write one, with a **Methods** tab beside it.

## Write the file

You bring samples into a dataset with a CSV file, which any spreadsheet program can save. Put the headings in the first row and one sample on each row after it. Copy these lines into a text editor and save them as `lake-aurelia-cores.csv`:

```text
Name,Local ID,Core number,Depth,Collected on
Core 14 at 30 cm,C-14-30,C-14,0.30,2024-06-14
Core 14 at 60 cm,C-14-60,C-14,0.60,2024-06-14
Core 14 at 90 cm,C-14-90,C-14,0.90,2024-06-14
Core 14 at 120 cm,C-14-120,C-14,1.20,2024-06-14
```

Each sample needs a **Name** and a **Core number**. **Depth** is in metres, and **Collected on** is the date the core came out of the lake. The **Local ID** is your own label for each sample, and it lets you correct the file later and import it again without adding the samples twice.

## Import the samples

1. On the dataset's page, in the **What it holds** panel, select **Import data**.
2. In the window headed **Import**, choose **Sediment samples**.
3. On the page headed **Import sediment samples**, under **Your file**, select **Choose a file or drop it here** and pick `lake-aurelia-cores.csv`.
4. Leave the other choices as they are, and select **Upload and check**.
5. Wait for the check to finish. The page reads **Reading every row** meanwhile, and then it's headed `lake-aurelia-cores.csv is ready to import`, with the line **Importing adds 4 new sediment samples.**
6. Select **Import 4 rows**.

Nothing is written until every row passes its check, so your file goes in whole or not at all. If a heading in your file isn't recognised, you land on **Match the columns of lake-aurelia-cores.csv** first, where you choose what each column fills and select **Check the file**. Once the import has run, the page is headed `lake-aurelia-cores.csv was imported`, with the line **Added 4 sediment samples**. Select **See the sediment samples** to see your four samples with their names and depths. Your own files can carry many more columns than these, and a later import can [correct the samples, or be undone](../guides/importing-records.md).

## Credit your colleague

Your colleague can already work on the dataset through the project. Credit them on the dataset too, so their name travels with it wherever it's cited and says what they did.

1. On the dataset's page, select the **Contributors** tab.
2. Beside **People**, select **Add**. A panel headed **Add a person to this dataset** opens.
3. Type your colleague's name and choose them from the list.
4. Under **Select their affiliation on this dataset**, choose the organization they work at.
5. Under **Select roles**, tick **Data Collector**. **Project Member** is already ticked, and it stays ticked.
6. Select **Add** followed by your colleague's first name.

Your colleague is listed under **People**, below you, with their organization under their name. The organization is fixed on the credit, so it stays right even if they move to another institution later. When the citation needs the names in a particular order, you [put them in order](../guides/contributors.md) on this tab.

## Make it public

1. In the notice at the top of the dataset's page, select **Change visibility**.
2. On the page headed **Edit details**, under **Visibility**, choose **Public**.
3. Select **Save & continue**.

You're back on the dataset's page. The **Private** badge now reads **Unpublished**, and the notice reads **Anyone can read this description, but the records stay hidden until the dataset is published.**

## Check as a visitor

1. Copy the dataset's address from your browser.
2. Open a private browser window, where you aren't signed in, and paste the address.

The dataset's page loads with its name, abstract, methods and the people you credited, and with no buttons to change anything. Your four samples aren't there. Making a dataset public opens its description to everyone, while its samples and measurements stay with the people who hold a level on it until the dataset is published. You can't publish it yourself yet, so the **Publish** button on your dataset's page is greyed out. Researchers will be able to publish their own datasets from that button *[planned]*. Until then, you can [get your dataset ready](../guides/publication.md) so that nothing is missing when you publish it.

You've now set up your profile, started a project and shared a dataset in it.
