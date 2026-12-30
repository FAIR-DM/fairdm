# Portal roles

You give each person who helps run your portal a role, such as looking after every record or every account, instead of handing out the superuser account.

Your portal is run by a small team. You usually hold the superuser account yourself, and the day-to-day care of people and records goes to others who should not need it. FairDM ships one role for each of those jobs, installs it into every portal and keeps its permissions fixed. A role means the same thing on every portal, and you never work out which permissions a job needs.

## The four roles

| Role | Looks after | Opens the administration interface |
|---|---|---|
| Portal Administrator | The portal's name and branding, and who holds which role | Yes |
| Data Curator | Every project, dataset, sample and measurement | Yes |
| Community Manager | People, organizations and affiliations, and the requests people make | Yes |
| Developer | Nothing. It names a person on the team that builds the portal | No |

You can give a person several roles, and they then hold everything the roles hold together. The exact permissions of each are under [Role permissions](../reference/role-permissions.md).

A role differs from the level a person holds on one record. A level, such as **Can edit** on a dataset, comes from being credited on that record and reaches only that record and what lies beneath it. A role reaches every record of its kind. The two add up without changing each other, so a Data Curator who is also credited on a dataset keeps their level there when you take the role away.

## Giving someone a role

You need the Portal Administrator role or the superuser account, because only then do you see the **Groups** field. You give the role on the person's own page:

1. In the administration interface, open **Community**, then **Users**.
2. Search for the person by their email address, name or UUID, and choose their name.
3. In the **Permissions** section, type the role's name into **Groups** and choose it from the list.
4. Choose **Save**.

The person holds the role from their next page. To take a role away, remove it from **Groups** and save. To see who holds a role, use the **By groups** filter on the **Users** list.

As a Portal Administrator you are offered the four roles in **Groups** and nothing else. Your portal can create groups of its own, and such a group can hold any permission, so only a superuser gives one. Saving a person who belongs to such a group leaves the membership as it was.

:::{admonition} The person needs an account first
:class: note

You give a role to someone who can sign in. A profile made only to credit someone on a record has no account, so give the role once they have claimed their profile or you have [created an account](accounts-and-signup.md#creating-an-account) for them.
:::

## Portal Administrator

You look after your portal as a whole: its name, its logos and the organization that runs it, set on the [portal identity](portal-identity.md), and who holds which role. You can open any person's page, because that is where roles are given. On an ordinary member you can also change the email address and deactivate the account. On another role holder's page you change only their roles, and on a superuser's page or your own you change nothing, so nobody raises their own access. Your view of the page leaves out the password, staff and superuser fields, and the tables of email addresses, affiliations and identifiers.

You can't change what a role is allowed to do, because a person who could edit groups could give their own role any permission. You can't add or delete people, merge them or send invitations either. Those belong to the Community Manager, so give yourself that role as well if you do that work.

## Data Curator

You look after your portal's content. You can view, add, change and delete every project, dataset, sample and measurement, private ones included, with their descriptions, dates and identifiers, the links between samples and the literature items datasets cite. The role covers every sample and measurement type your portal registers, including one added after the role was installed.

On the portal's own pages you can open any record and change who is credited on it from its **Contributors** tab without being listed there. That is how you give a record a manager when its only one has left, as [Access to records](access-to-records.md) describes. You are not added to the record, and nothing on the record says the change was yours.

## Community Manager

You look after the people in your portal. You can view and change people, organizations and affiliations. Four jobs belong to you alone:

- You merge two people who are the same researcher, as [Duplicates and merging](duplicates-and-merging.md) describes.
- You send invitations to people credited before they joined.
- You decide the requests on **Requests to review**, as [Requests to review](requests-to-review.md) describes.
- You edit the profile of any ordinary member, whether or not they sign in, and of any organization.

A superuser can merge and invite too, but not do the last two, because the review page and the profile editing page ask for the role itself. A superuser who does that work holds the role as well.

Account care stays with Community Managers rather than drifting to whoever holds the superuser account, so give the role only to people you trust with it. You change the email address, deactivate, merge and decide claims on ordinary members' accounts, including accounts people sign in to. Three safeguards go with that. You can't act on a superuser or on another person who holds a role. You can't act for your own benefit: you can't merge a profile into your own account, decide a claim you made, or change your own account or roles. And each of these actions is written to the activity history, naming you and the person it was done to. You can't add or delete people, and the role holds nothing over projects, datasets, samples or measurements.

## Developer

The Developer role holds no permission. You give it to the people who build and maintain your portal, so they appear on its team page. A person who holds only this role has the access of any signed-in person and is not let into the administration interface.

## The team page

Your portal has a public **Portal Team** page, linked as **Team** under **Community** in the portal's menu. It lists the holders of each role in the order Portal Administrator, Data Curator, Community Manager, Developer. A role nobody holds is left out, a person who holds two roles appears under both, and a deactivated account is left out. When you give someone a role you also name them publicly, so tell them.

## Why a role edit disappears

Each time you run `migrate`, FairDM creates any role that is missing and sets each role's permissions to exactly what its code declares. A permission you added to a role by hand is taken away again and one you removed is put back. Who holds a role is never touched.

On the **Groups** screen you see the four roles beside any group your portal created for itself. You can't delete or rename a role there or from a script, and you are refused with a message such as "FairDM requires the "Data Curator" role and refuses to rename it." Groups your portal made for itself change like any other.

:::{admonition} A missing role stops a production portal
:class: warning

If a role goes missing from the database, everyone who held it loses its rights at once. On a production portal the `web` service then refuses to start and reports the check `fairdm.E500`. Running `migrate` installs the missing role, as [Fix a portal that will not start](../how-to/fix-a-portal-that-will-not-start.md#a-portal-role-is-missing) describes.
:::
