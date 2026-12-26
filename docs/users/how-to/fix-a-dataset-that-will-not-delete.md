# Fix a dataset that will not delete

A dataset that won't delete is usually protecting something, and the delete page names what stands in the way.

You might want to clear out a test dataset, or one you loaded twice by mistake. Deleting removes the dataset with all its samples and measurements, so you can't delete it whenever that would break something other people rely on. These fixes build on [deleting a record](../guides/editing-and-deleting.md#delete-a-record). Find what you see below, and the fix follows.

## No Delete link

You don't hold **Can manage** on the dataset, and only its managers see **Delete this dataset** at the foot of the **Details** panel.

Ask someone who manages the dataset, or its project, to delete it for you or to raise you to **Can manage**. The dataset's **Contributors** tab shows who holds that level.

## It's a published dataset

You see **A published dataset cannot be deleted, because other people may cite it and reuse its data.** because a citation to a published dataset must keep working.

You can't delete it, but you can [record a **Withdrawal Date**](../guides/editing-and-deleting.md#record-key-dates), so visitors see that it was withdrawn. To keep it out of view, make it **Private**, which closes its page to everyone outside its team.

## Measurements stand in the way

You see **It is referenced by the following measurements, which must be removed or updated first:** because measurements in another dataset were made on samples in this one. Deleting the samples would leave those measurements pointing at nothing.

1. Open each measurement the page lists.
2. Delete it if you manage its dataset. Otherwise ask that dataset's managers to delete it.
3. Return to the dataset and select **Delete this dataset** again.

A line such as **One more measurement you do not have access to also stops this deletion.** means some of those measurements are in datasets you can't open. Ask your portal's administrators which datasets hold them.

## The Delete button stays grey

The **Delete** button waits until you've typed the dataset's name exactly.

Type the name into **Type the name to confirm** as the page shows it, with the same capitals, spaces and punctuation. Copying it from the line above the field avoids typing mistakes.

## The project won't delete

You see **It holds the following public datasets, which must be removed or made private first:** or **It holds the following published datasets, which cannot be deleted:** because you can't delete a project while it holds a public dataset or a published one.

1. Open each public dataset the page lists, select **Edit**, and set **Visibility** to **Private**, or delete it.
2. Move any published dataset into another project. If it has nowhere else to go, keep the project, because a published dataset can't be deleted.
3. Return to the project and select **Delete this project** again.
