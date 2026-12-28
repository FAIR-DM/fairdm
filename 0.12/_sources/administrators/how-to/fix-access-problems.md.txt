# Fix access problems

When someone can't see a record they should, or can change one they shouldn't, one fact behind your portal's access rules is not what you expect. Find what they report below, read the cause and apply the fix.

Start by asking the person whether they were signed in, which address they used and what the page said. As a superuser you can sign in as them with **Impersonate** on the **Users** list, as [The administration interface](../guides/the-administration-interface.md#seeing-what-a-person-sees) describes. You read levels on a record's **Contributors** tab, which a Data Curator opens on any record, and a person's roles on their page under **Users**, which a Portal Administrator or a Community Manager can open. What the roles add to the access rules is in [Access to records](../guides/access-to-records.md).

## Dataset says "Page not found"

The person sees "Oops! Page not found." when the dataset is private and they hold no level on it. That is the page a dataset that does not exist gives, so a private dataset's existence is not given away.

1. Open **Dataset**, then **Datasets**, and open the dataset. Check the address the person used: the portal ID in it is the dataset's **UUID**, and a wrong or old address leads to a page that really does not exist.
2. Read **Visibility**. When the dataset is public, check its project, because a private project hides every dataset in it from anyone without a level on the project.
3. When the dataset is private, open it in the portal and choose **Contributors**. Look for the person under **People**, and under **Access from other records**, which lists people whose level comes from the project.
4. When you find the person in neither place, they hold no level. Ask the dataset's managers to add them, add them yourself as a Data Curator, or make the dataset public.
5. When they are listed under **People**, choose **Edit** beside them and read the level selected under **Select their access**. Choose the level they should hold and save.
6. When they hold a level, find them under **Community**, then **Users**, and read **Account state**. An **Inactive** account holds nothing until you reactivate it, and a profile nobody has claimed is not the account the person signs in with. Merge the two, as [Duplicates and merging](../guides/duplicates-and-merging.md) describes.

## Samples and measurements missing

The dataset's page opens but its samples and measurements do not show, because two separate flags release the page and the data, and **Published** is not ticked.

Open the dataset in the administration interface, check its project is public, and tick **Published** under **Basic Information** when the data is ready to be seen. People who hold a level see the data either way, so a member of the team can't see this problem from their own account. The steps are in [Releasing a dataset's data](../guides/projects-and-datasets.md#releasing-a-datasets-data).

## Dataset missing from lists

The dataset opens from its address but is missing from the portal's list of datasets, because a list shows only public datasets outside private projects, and shows the same ones to everyone.

Make the dataset public, and its project too when it is in a private one. A person who holds a level on a private dataset still reaches it from its address and from their own pages.

## Their project is "not found"

The person can open a dataset but not the project above it, because a level travels down from a project to its datasets and never up.

Add the person to the project's contributors at **Can view**, or make the project public.

## Someone can edit too much

A person changes or deletes a record they were not meant to, and one of four things gave them the right. Check them in this order:

1. **A level on the record or above it.** On the record's **Contributors** tab, look for the person under **People** and under **Access from other records**. A level on a project reaches every dataset in it and everything in those datasets. Lower the level or remove the person on the record that gives it. Deleting needs **Can manage**, so lower a person to **Can edit** to let them change records but not delete them.
2. **The Data Curator role.** On their page under **Users**, read **Groups**. A Data Curator changes and deletes every record without being listed, which is what the role is for. Take the role away there if they should not hold it.
3. **The superuser flag.** On the same page, a superuser holds every permission. A superuser is never credited, so the **Contributors** tab never shows one.
4. **A group of the portal's own.** In the administration interface only, a group that holds the right to change a kind of record lets its members change every record of that kind. As a superuser, open the group under **Groups**, read its permissions and remove the one that should not be there.

You can't lower or remove the last person who can manage a record. Give someone else **Can manage** first.

## A level nobody remembers giving

A person holds a level on a sample or measurement that nobody set on its **Contributors** tab, because the contributors table on its form in the administration interface also sets levels.

Open the sample or measurement in the administration interface and read the **Level** of each row in its contributors table. Change or remove the row there, or choose **Edit** beside the person on the **Contributors** tab, which sets the same level.
