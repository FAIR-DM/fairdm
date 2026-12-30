# Access

While you're still working on a dataset, keep it private. Only you and the people you add can open it, and you decide which of them may change it.

Most research data is shared with a team long before it's shared with the world. You might want a colleague to check your measurements while the paper is in review, or a student to enter samples without being able to delete anything. You control this with two things: whether a project or dataset is **Private** or **Public**, and the level each person holds on it.

## Who can change it

Everyone you credit on a record holds one of [three levels](../reference/access-levels.md), and each includes the one before it.

- **Can view** lets them open the record and everything in it, even while it's private.
- **Can edit** also lets them change the record and the data in it.
- **Can manage** also lets them change who is credited and at what level, change the record's visibility, and delete it.

A level reaches down but never up. A level on a project covers every dataset in it, and a level on a dataset covers its samples and measurements. Someone you add only to a dataset can't open its private project. When a person holds one level on a record and another from the record above, the higher one counts.

Your roles, such as Data Collector, don't give or take away access. Neither does being credited from an organization.

A few people hold a role across the whole portal. A Data Curator can open, change and manage the contributors of any record, without being credited on it.

## Why the dataset decides

You never set privacy on a sample or a measurement. Each follows the dataset that holds it, so you decide in one place. If your dataset is private, so is every sample and measurement in it.

A project's visibility has no bearing on who can see its datasets. A private project's page is closed to strangers, but each dataset in it is open to everyone or only to the people who hold a level, as the dataset's own **Visibility** says.

If you make a measurement on a sample that sits in someone else's dataset, the two datasets are judged separately. Your measurement follows your dataset, and the sample follows its own.

## Keep work private

Make a dataset private while it's under embargo, or while only your team should see it. You need **Can manage** on the dataset or its project, because only managers see **Visibility**.

1. Open the dataset and select **Edit** in its header.
2. Under **Visibility**, choose **Private**.
3. Select **Save & continue**.
4. Open the **Contributors** tab and check who is listed. Everyone there can open the dataset.
5. Check **Access from other records**, below the lists, for anyone who can open the dataset because of a level on its project. You change those people on the project's own **Contributors** tab.

Your dataset now shows a **Private** badge and the notice **This dataset is private. Only people with access to it can open this page.** Everyone else, signed in or not, is told the dataset doesn't exist, and it leaves the datasets list for them. Projects have the same **Visibility** setting, on the project's own edit page.

A published dataset can't be made private, because other people may cite it. The page refuses the change with **A published dataset stays public: other people may cite it. Only a granted takedown request can withdraw it.** A project's visibility doesn't change who can open its datasets, so making a project private doesn't hide them.

If one team works on every dataset in a project, credit the team on the project rather than on each dataset. Their level reaches every dataset in it.

```{admonition} Private records answer "not found"
:class: note
When someone without access follows a link to your private dataset, they see a not-found page, exactly as if it didn't exist. A "forbidden" page would tell them something is there. The same goes for every page that belongs to it, its **Contributors** tab included.
```

## Let a colleague in

You need **Can manage** on the record, or on the record above it.

1. Open the record and select its **Contributors** tab.
2. Select **Add** beside **People** and [credit your colleague](contributors.md#credit-a-person). They join at **Can view**.
3. To let them change things, open the menu on their row and select **Edit**.
4. Under **Select their access**, choose **Can edit** or **Can manage**.
5. Select **Save**.

Your colleague can now open the record while it's private, and the tab shows the level you chose. They get no message about it, so tell them yourself and send them the record's link. You can give a level to someone who hasn't joined the portal yet. It takes effect once they have an account.

Under **Select their access**, a level your colleague already holds from the project or dataset above is the lowest you can choose here. To lower it, change it on that record instead.

## Take access away

Do this when a collaborator leaves, or when someone should keep their credit but stop making changes.

- To stop them changing the record, open the menu on their row, select **Edit**, choose **Can view** under **Select their access** and select **Save**. They stay credited and can still open it.
- To take them off entirely, [remove them as a contributor](contributors.md#remove-a-contributor). They leave its citation, and if the record is private they can no longer open it.

If they can still open the record afterwards, one of three things is the reason:

- They hold a level on the project or dataset above. **Access from other records** names it, and you change it there.
- They hold a portal-wide role such as Data Curator. Ask whoever runs your portal.
- The record is public, so everyone can open it.

You can't remove or lower the last person who can manage a record. Give someone else **Can manage** first. The same holds when you move a dataset to another project. You can't make a move that would leave nobody able to manage it.

## Your work in lists

The lists of projects, datasets, samples and measurements look the same to everyone, signed in or not. They hold only public projects and datasets, and only the samples and measurements of published datasets, so your own private and unpublished work doesn't appear there. You find it on **Home** once you've signed in, on the dataset's own page, or with the search in the header, which also finds private records you hold a level on.

In a list you never get a link to a record you can't open. In its place you see a placeholder, such as **Not shown** in the **Sample** column of a measurement. Read it as "there's a record here that you can't open yet".

When you're ready for everyone to read about your dataset, [make it public](publication.md#make-it-public).
