# The administration interface

You run your portal from its administration interface, and your role decides which screens you see there.

The administration interface lists every record and every person on your portal. It is Django's own admin, set up for the people who look after a portal rather than for its developers. A few jobs happen on the portal's own pages instead, such as deciding the requests on **Requests to review**. The guides say where you do each one.

## Reaching it

You reach the administration interface at `/admin/` on your portal's address. For the sediment cores portal that is `https://cores.example.org/admin/`. Whoever deploys your portal can move it with the [`ADMIN_URL`](../../portal-developers/reference/settings.md#admin_url) setting. Ask them if `/admin/` answers with a page that does not exist.

Sign in with the email address and password of your account. If your account signs in with ORCID alone, it has no password yet, so set one from the account pages first.

Every page is headed with your portal's name, **Sediment Cores** in the example. Until you save a name in the [portal identity](portal-identity.md), the heading reads **Portal Administration**.

## Who is let in

You are let in when your account is active and you hold the Portal Administrator, Data Curator or Community Manager role, or carry Django's staff flag. The Developer role carries no permissions, so it lets nobody in. If you are refused, you see the sign-in form again with the message "Please enter the correct email address and password for a staff account. Note that both fields may be case-sensitive."

Being let in decides nothing about what you see inside. The home page lists a section only when you may view at least one screen in it:

| Who | Sections on the home page |
|---|---|
| Portal Administrator | **Authentication and Authorization** (Groups), **Community** (Users), **Identity** |
| Data Curator | **Dataset**, **Literature**, **Measurement**, **Project** and **Sample**, and the section of your portal's own app, with one screen for each sample and measurement type it registers |
| Community Manager | **Community** (Affiliations, Organizations, Users) |
| Superuser | Every section, including **Compliance**, **Periodic Tasks**, **Sites**, **django-waffle** and the control room |

If you hold two roles, you see both lists. A screen your role cannot open answers "403 Forbidden", even when you type its address in by hand.

:::{admonition} The staff flag lets anyone in
:class: warning

Django's **Staff status** flag admits an account without any role. Giving someone a role never sets it, and only a superuser can change it on a person's page under **Users**. An account with the flag and no role is let in and reads "You don’t have permission to view or edit anything." Leave the flag off and give access through roles.
:::

## The superuser

The superuser is an account flag, not a role. Whoever deploys your portal creates the first one:

```bash
docker compose exec django python manage.py createsuperuser
```

A superuser holds every permission and sees every screen, which makes the account right for setting your portal up and for repairs and wrong for everyday work. You can't credit the superuser on a project, dataset, sample or measurement, and you won't find it among the people your portal lists. Give the people who look after your portal day to day a [role](portal-roles.md) instead, so their work happens with the rights the job needs and no more.

Only as a superuser do you get these:

- The **Sites**, **django-waffle**, **Periodic Tasks** and **Compliance** sections.
- The [control room](control-room.md), which shows the services behind the portal.
- Adding and deleting people and organizations, which no role holds, and changing the email address of someone who can sign in.
- **Export as fixture** and the fixture upload, described below.
- Signing in as another person.

## Seeing what a person sees

When someone reports a problem with a page, look at it as they do. As a superuser, you find an **Impersonate** button beside each person on the **Users** list. It signs you in as that person, and every page then shows what it shows them.

While you act as someone else, a bar at the foot of each page reads "You are currently working on behalf of Tomas Berg." It has **hide warning** and **stop impersonating** buttons, and the second returns you to your own account. You can return even while that person has a legal document to agree to. Anything you do in the meantime is done as that person, so look and change nothing.

## Actions on a list

Each list has an **Action** menu that applies to the rows you tick. Most actions run as soon as you choose **Go**. The delete action, such as **Delete selected users**, lists what it will delete and waits for you. Actions such as **Merge selected Person into another** open a page of their own.

Two things on the lists are meant for a superuser:

- **Export as fixture** writes the ticked records as a Django fixture. You are offered it whenever you can open the list, but if you are not a superuser you are sent back with "Sorry you do not have rights to execute this action".
- You load a fixture file at `/admin/upload-fixture/` on a portal that runs in development. A portal that runs in production answers that address with a 403 page, and so does it to anyone who is not a superuser, because a fixture writes straight into the tables, past every rule the forms apply, and can overwrite accounts and permissions. To load data into a production portal, run `python manage.py loaddata` on the server.
