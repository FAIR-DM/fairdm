# Portal roles

You give each person who helps run your portal a role, such as looking after every record or every account, instead of handing out the superuser account. Four roles come with every portal.

Your portal is run by a small team. The person who set it up usually holds the superuser account, and the day-to-day care of people and records goes to others who should not need it. FairDM ships one role for each of those jobs, installs it into every portal and keeps its permissions fixed, so that a role means the same thing on every portal and you never have to work out which permissions a job needs.

## The four roles

| Role | Looks after | Opens the administration interface |
|---|---|---|
| Portal Administrator | The portal's name and branding, and who holds which role | Yes |
| Data Curator | Every project, dataset, sample and measurement | Yes |
| Community Manager | People, organizations and affiliations, and the requests people make | Yes |
| Developer | Nothing. It names a person as part of the team that builds the portal | No |

You can give a person several roles, and they then have everything the roles hold together. You can look up the exact permissions of each role under [Role permissions](../reference/role-permissions.md).

A role is a different thing from the level a person holds on one record. A level, such as **Can edit** on a dataset, comes from being credited on that record and reaches only that record and what lies beneath it. A role reaches every record of its kind. The two add up without changing each other, so a Data Curator who is also credited on a dataset keeps their level there when you take the role away.

## Giving someone a role

You give a role on the person's own page. You need the Portal Administrator role or a superuser account, because only then do you see the **Groups** field.

1. In the administration interface, open **Community**, then **Users**.
2. Search for the person by their email address, name or portal ID, and choose their name.
3. In the **Permissions** section, type the role's name into **Groups** and choose it from the list.
4. Choose **Save**.

The person holds the role from their next page. To take a role away, remove it from **Groups** in the same way and save. To see who holds a role, use the **By groups** filter on the **Users** list.

As a Portal Administrator, you are offered the four roles in the **Groups** field and nothing else. Your portal can create groups of its own, and such a group can hold any permission, so giving one is left to a superuser. When you save a person who belongs to such a group as a Portal Administrator, the membership stays as it was.

:::{admonition} The person needs an account first
:class: note

You give a role to someone who can sign in. A profile made only to credit someone on a record has no account, so give the role once they have claimed their profile or you have [created an account](accounts-and-signup.md#creating-an-account) for them.
:::

## Portal Administrator

As Portal Administrator you look after your portal as a whole: its name, its logos and the organization that runs it, set on the [portal identity](portal-identity.md), and who holds which role. You can open and change any person's page, because that is where roles are given. The page leaves out the password, staff and superuser fields for you, and the rows of email addresses, affiliations and identifiers.

You cannot change what a role is allowed to do. The role holds no right to change a group, because a person who could edit groups could give their own role any permission they liked. You cannot add or delete people either, and you cannot merge them or send invitations, which belong to the Community Manager. A Portal Administrator who also does that work is given both roles.

## Data Curator

As Data Curator you look after your portal's content. You can view, add, change and delete every project, dataset, sample and measurement, private ones included, along with their descriptions, dates and identifiers, the links between samples and the literature items datasets cite. The role covers every sample and measurement type your portal registers, including a type added after the role was installed.

On the portal's own pages you can open any record, private or public, and change who is credited on it from its **Contributors** tab without being listed there. That is how you give a record a manager as a Data Curator when its only one has left, as [Access to records](access-to-records.md) describes. You are not added to the record, and nothing on the record says the change was yours.

## Community Manager

As Community Manager you look after the people in your portal. You can view and change people, organizations and affiliations. Beyond that, you do four things no other role does:

- You merge two people who are the same researcher, as [Duplicates and merging](duplicates-and-merging.md) describes.
- You send invitations to people credited before they joined.
- You decide the requests on **Requests to review**, as [Requests to review](requests-to-review.md) describes.
- You edit the profile of a person nobody can sign in to, and of any organization.

A superuser can merge and invite too, but not the last two. The review page and the profile editing page ask for the role itself, so a superuser who does that work holds the role as well.

FairDM portals are run by their community, and account care is meant to stay with the Community Managers rather than drift to whoever holds the superuser account. Because the job is sensitive, the role is given only to people your portal trusts with it. FairDM also stops you, as a Community Manager, from acting on accounts in use: the email address of someone who can sign in, and merging such a person away, are left to a superuser.

As a Community Manager you cannot add or delete people, and the role holds nothing over projects, datasets, samples or measurements.

## Developer

The Developer role holds no permission. It names the people who build and maintain your portal, so that they appear on its team page. A person who holds only this role has the access of any signed-in person and is not let into the administration interface.

## The team page

Your portal has a public **Portal Team** page, linked as **Team** under **Community** in the portal's menu. It lists the holders of each role, in the order Portal Administrator, Data Curator, Community Manager, Developer. A role nobody holds is left out, a person who holds two roles appears under both, and a deactivated account is left out. When you give someone a role you therefore also name them publicly, which is worth telling them.

## How the roles stay fixed

The roles are declared in FairDM's code. Each time your portal's database is brought up to date with `migrate`, FairDM creates any role that is missing and sets each role's permissions to exactly what the code declares. A permission someone added to a role by hand is taken away again and one someone removed is put back. Who holds a role is never touched, so you never have to add anyone again after an update.

On the **Groups** screen you see the four roles beside any group your portal created for itself. You cannot delete or rename a role there, or from a script. If you try to rename one, you are refused with a message such as "FairDM requires the "Data Curator" role and refuses to rename it.", and you can change a group your portal made for itself like any other.

:::{admonition} A missing role stops a production portal
:class: warning

If a role goes missing from the database, everyone who held it loses its rights at once. If your portal is running in production, its `web` service refuses to start until the role is back, and reports the check `fairdm.E500`. Running `migrate` installs the missing role, as [Fix a portal that will not start](../how-to/fix-a-portal-that-will-not-start.md#a-portal-role-is-missing) describes.
:::
