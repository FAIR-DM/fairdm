# The administration interface

You do most of the work of running your portal in its administration interface, a set of screens behind the portal that lists every record and every person. What you see there depends on your role.

The administration interface is Django's own admin, which FairDM sets up for people like you who look after a portal rather than for its developers. It opens to you if you are the superuser or hold one of three of the four [portal roles](portal-roles.md), and you find a different set of screens there depending on which. A few things you do happen on the portal's own pages instead, such as deciding the requests on **Requests to review** or raising a contributor to manager on a record's **Contributors** tab. The guides say where you do each task.

## Reaching it

You reach the administration interface at `/admin/` on your portal's own address. For the sediment cores portal at `https://cores.example.org` that is:

```text
https://cores.example.org/admin/
```

Your portal can move it to another address with the [`ADMIN_URL`](../../portal-developers/reference/settings.md#admin_url) setting, which whoever deploys your portal sets. Ask them if `/admin/` answers with a page that does not exist.

The first page you see is the sign-in form. Sign in with the email address and password of your account on the portal. If your account signs in with ORCID alone it has no password, so set one from the account pages first.

Every page is headed with your portal's name, **Sediment Cores** in the example, in your language. Until you save a name in the [portal identity](portal-identity.md), the heading reads **Portal Administration**.

## Who is let in

You are let in when your account is active and you either hold the Portal Administrator, Data Curator or Community Manager role, or carry Django's staff flag. The Developer role carries no permissions, so it lets nobody in. If you are refused, you see the sign-in form again, with the message "Please enter the correct email address and password for a staff account."

Being let in decides nothing about what you see inside. The home page lists a section only when you may view at least one screen in it, so your role gives you its own short list:

| Who | Sections on the home page |
|---|---|
| Portal Administrator | **Authentication and Authorization** (Groups), **Community** (Users), **Identity** |
| Data Curator | **Dataset**, **Literature**, **Measurement**, **Project** and **Sample**, and the section of the portal's own app, such as **Sediments**, with one screen for each sample and measurement type it registers |
| Community Manager | **Community** (Affiliations, Organizations, Users) |
| Superuser | Every section, including **Compliance**, **Periodic Tasks**, **Sites**, **django-waffle** and the control room |

If you hold two roles, you see both lists. A screen your role cannot open answers **403 Forbidden**, even when you type its address in by hand.

:::{admonition} The staff flag lets anyone in
:class: warning

Django's **Staff status** flag admits an account without any role. Giving someone a role never sets it, and only a superuser can change it on a person's page under **Users**. An account with the flag and no role is let in and reads "You don't have permission to view or edit anything.", so leave the flag off and give access through roles.
:::

## The superuser

The superuser is an account flag, not a role. Whoever deploys your portal creates the first one with Django's `createsuperuser` command:

```bash
docker compose exec django python manage.py createsuperuser
```

A superuser holds every permission and sees every screen. That makes the account right for setting your portal up and for repairs, and wrong for everyday work. FairDM keeps the superuser out of your portal's records: you cannot credit it on a project, dataset, sample or measurement, and it is left out of the people the portal lists. Give the people who look after your portal day to day a role instead, as [Portal roles](portal-roles.md) describes, so that their work happens with the rights the job needs and no more.

Only as a superuser do you get these screens and actions:

- The **Sites**, **django-waffle**, **Periodic Tasks** and **Compliance** sections.
- The [control room](control-room.md), which shows the services behind the portal.
- Adding and deleting people and organizations, which no role is given, and changing the email address of someone who can sign in.
- Signing in as another person, described below.

## Seeing what a person sees

When someone reports a problem with a page, the quickest check is to look at it as they do. As a superuser you see an **Impersonate** button beside each person on the **Users** list. It signs you in as that person, and every page then shows you what it shows them.

While you act as someone else, a bar at the foot of each page says whose account you are using, with a **stop impersonating** button that returns you to your own. You can return even while the person has a legal document to agree to, because FairDM keeps the impersonation address open for that purpose. Anything you do in the meantime is done as that person, so look rather than change.

## Lists and forms

Every screen has the same two parts. On the list you see the records of one kind, with a search box at the top, filters on the right and an **Action** menu that applies to the rows you tick. The form opens when you choose a record's name and shows you its fields in sections, some of them folded until you choose their heading. Rows that belong to the record, such as a project's dates or a person's affiliations, sit in tables beneath the fields and each table has an **Add another** link.

On many lists you also find two things meant for a superuser:

- **Export as fixture**, in the **Action** menu, writes the ticked records as a Django fixture. You are offered it whenever you can open the list, but only a superuser can run it. Anyone else is sent back with "Sorry you do not have rights to execute this action".
- As a superuser you can load a fixture file into the database at `/admin/upload-fixture/`. A fixture writes straight into the tables, past every rule the forms apply, so use it only to restore data you exported from the same portal.

:::{admonition} A list action runs at once
:class: note

Most actions run as soon as you choose **Go**, with no page asking you to confirm. The exceptions are **Delete selected**, which lists what it will delete and waits, and the actions that open a page of their own, such as **Merge selected Person into another**.
:::
