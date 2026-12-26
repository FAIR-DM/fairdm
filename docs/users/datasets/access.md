# Access

A record's own dataset decides who can open it, and the level you hold on a record decides what you can do to it.

Research data often has to be shared with a team long before it is shared with the world. A portal separates the questions involved so that you can describe your work publicly without releasing the data, or work privately with a few colleagues without exposing anything. The portal decides who can see and change a project, dataset, sample or measurement in a few fixed ways, and once you know them you can close a dataset to a team, let a colleague in and take someone out again.

## Four questions

Access isn't one switch. A portal asks four different questions, each with its own answer:

| Question | Decided by | Applies to |
|---|---|---|
| May this person know the record exists? | The record's visibility, or a level the person holds on it | A project or dataset page |
| May this person see the data beneath it? | Whether the dataset is published | Samples and measurements |
| May this person change it? | A level on the record, or a portal role | Every record |
| May this person run the portal itself? | A portal role | People, organizations, the administration pages |

Keeping them apart is deliberate. A researcher can describe their work publicly without releasing the data, and the person who looks after accounts doesn't need to read anyone's samples.

## Visibility and publication

A project and a dataset each have a **Visibility**, either **Private** or **Public**. It decides whether the record's own page, and the metadata on it, may be read by someone who isn't on its team. A private project hides every dataset in it, so a public dataset inside one answers a stranger as though it didn't exist. People who hold a level on the dataset or the project still open it.

A dataset also has a separate published state, which decides whether its samples and measurements are shown. Nobody can set it from a portal screen, and every dataset starts unpublished.

Neither one implies the other, and all of these are ordinary states:

- A public dataset that isn't published. Its description is open to everyone, and its records, counts and charts are open only to people who hold a level on it or on its project.
- A published dataset that is private. Its own page is closed to people outside the team.
- A dataset that is both public and published. This is the state in which everyone may see its samples and measurements, unless a private project holds it.

A sample or measurement has no visibility of its own. It follows the dataset that holds it, and a record's presence is decided by that dataset and never by one it only refers to. A measurement can be made on a sample in a different dataset, and the two datasets are judged separately. Keeping [publication apart from visibility](../../adr/0014-publication-is-a-separate-flag-from-visibility.md) and [judging each record by its own dataset](../../adr/0015-a-records-own-dataset-decides-and-a-row-never-links-past-it.md) are both recorded decisions.

## Access levels

What a person may do on a particular record is a single level, stored on their credit for that record. There are three, and each includes the one before:

| Level | What it allows |
|---|---|
| **Can view** | Open the record and every page of it, even while it is private |
| **Can edit** | Also change the record and the data in it |
| **Can manage** | Also change who is credited and at what level, change the record's visibility, and delete it |

A level travels down and never up. A level on a project applies to its datasets, and a level on a dataset applies to its samples and measurements. A measurement follows its own dataset and not the dataset of its sample. Someone listed only on a dataset can't open its project, even when the project is private. Where a person holds a level on a record and another from a record above, the higher one applies.

Three more rules keep levels simple:

- Organizations hold no level. Belonging to an organization that is credited on a record gives no access to it.
- A contribution role, such as the one that says someone collected the data, describes how a person took part and never gives or removes a level.
- A record always keeps a manager. The portal refuses to remove the last person who can manage a record, or to lower them, and says "Give someone else “Can manage” first." The same holds for a dataset's project, which can't change to one where nobody could manage the dataset.

[One level](../../adr/0025-a-level-on-the-contribution-decides-rights-over-a-core-record.md) is easier to read than a set of permissions. The Contributors tab has to show what each person may do and let a manager choose it, and a set of independent permissions allows combinations nobody can reason about, such as deleting a dataset without being able to open it.

A portal role works across the whole portal and combines with a level by addition. A Data Curator can open, change and manage the contributors of any record without being listed on it. The other roles, Portal Administrator, Community Manager and Developer, give no rights over records.

## Close a dataset

Closing a dataset hides its page from everyone except the people you choose. Do it while the work is under embargo, or when one research team should see the description first. You need the **Can manage** level on the dataset or on its project, because only managers see **Visibility**.

1. Open the dataset page and select **Edit** in its header.
2. Under **Visibility**, choose **Private**.
3. Select **Save & continue**. The dataset page now shows a **Private** badge.
4. Open the **Contributors** tab. Read who is listed and what each person may do. Below the lists, **Access from other records** names anyone who can open the dataset because of a level on its project. You change those people on the project's own **Contributors** tab.
5. Add each person who should have access and isn't listed, as the next section describes.
6. Ask one of the people you listed to open the dataset from a link.

The dataset now opens only for anyone listed on it at any level, anyone listed on its project, and people who hold a portal role that reaches every dataset, such as Data Curator. Everyone else, signed in or not, is told the dataset doesn't exist, and it leaves [the datasets list](datasets-list.md) for them.

A level on the project reaches every dataset in it. When one team works on all of a project's datasets, list the team on the project and not on each dataset. Making a dataset private doesn't change whether its records are published. They stay hidden from people outside the team until the dataset is published.

## Let a colleague in

Adding a colleague to a private record lets them open it, and you choose whether they may also change it. You need the **Can manage** level on the record or on the one above it, and your colleague needs a profile in the portal.

1. Open the record's page and choose its **Contributors** tab.
2. Select **Add** beside **People**, find your colleague and [add them](../contributors/contributors.md#adding-a-contributor).
3. Your colleague joins at **Can view**. To give them more, open the menu on their row and select **Edit**.
4. Under **Select their access**, choose **Can view**, **Can edit** or **Can manage**, and select **Save**.

Your colleague can now open the record while it is private, and they are listed on the tab with the level you chose. The portal sends them no message, so tell them yourself. You can set a level for a person who has no active account yet, and it takes effect when they have one.

## Take someone out

Removing a person takes them off the record, so they stop being named in its citation and, when the record is private, can no longer open it. Do it when a collaborator leaves, or while you review the data.

1. Open the record's page and choose the **Contributors** tab.
2. Find the person under **People**.
3. To take them off, [remove them as a contributor](../contributors/contributors.md#removing-a-contributor).
4. To keep them credited but stop them changing the record, open the menu on their row, select **Edit**, choose **Can view** and select **Save**.

If you add them again later, they start at **Can view**. A person set to **Can view** stays credited and can still open the record, even when it is private.

When someone can still open the record after you removed them, one of three things is the cause. They may hold a level on a record above, which **Access from other records** names and which you change on that record. They may hold a portal role such as Data Curator, which a Portal Administrator changes. Or the record may be public, which opens it to everyone.

When the person is the only one who can manage the record, the portal refuses to remove them and tells you to give someone else **Can manage** first.

## Open a dataset to everyone

Making a dataset public lets anyone, signed in or not, open its page and read its description, dates, identifiers and the counts the page shows. Editing stays with the people listed on it. Going public is the first step in [releasing a dataset](publication.md#make-a-dataset-public).

## When access is refused

When you ask for a page you may not use, the portal answers in one of three ways, and which one depends on whether you could see the record at all.

| You see | It means |
|---|---|
| A not-found page | You may not see the record. The portal answers exactly as it would for a record that doesn't exist |
| The sign-in page | You aren't signed in, you may see the record, and the page needs a right you don't hold |
| A forbidden page | You are signed in, you may see the record, and you don't hold the right the page needs |

The first answer matters most. A "forbidden" or a sign-in request would confirm that something private exists at that address, so [a private record answers a stranger](../../adr/0055-no-page-opens-a-record-its-reader-may-not-see.md) with a not-found page on every page that belongs to it, including its **Contributors** tab and its editing pages. The portal's API answers the same way.

## Lists look the same

A portal-wide list shows the same rows to every viewer. The projects list shows public projects, the datasets list shows public datasets outside private projects, and a list of samples or measurements shows the records of published datasets. Signing in changes none of it, so you don't see your own unpublished records mixed into a portal-wide list. You find them on their dataset's page.

[One rule](../../adr/0013-a-listing-shows-published-records-only-for-everyone.md) is easier to check than a rule that changes with the viewer, and it never gives away that a record exists. A row never links past what the visitor may read. Where it would name a record you can't read, the cell keeps its place and shows a placeholder, such as "Unpublished" in the **Sample** column of a measurement. Read a placeholder as "there is a record here that you may not read."
