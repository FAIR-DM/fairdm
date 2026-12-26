# Access to records

You don't decide who may open a record: the people credited on it do. As a Data Curator you can still reach every record, so you can rescue one whose team has gone.

The people credited on a project, dataset, sample or measurement look after it, each with a level: **Can view**, **Can edit** or **Can manage**. A level on a project reaches its datasets and everything in them, and never travels upwards. You'll find the whole model, from visibility to publication, in the user guide's [Access](../../users/guides/access.md) guide. This guide covers the part you work with: what the roles add to it, how you give a record a manager again as a Data Curator, and why some permissions you might expect to work do not. When someone sees too little or too much, start from the symptom in [Fix access problems](../how-to/fix-access-problems.md).

## What the roles add

Of the four roles, only the Data Curator holds rights over records. As a Data Curator you can view, change and delete every project, dataset, sample and measurement, open their editing pages in the portal, and change who is credited on them, all without being listed. The Portal Administrator, the Community Manager and the Developer hold nothing over records, so if you hold only one of those, you are refused a private record like any other signed-in person.

A role and a level add up. If you are a Data Curator and also credited on a dataset, you keep that level when the role is taken away, and the role never changes what the level allows.

As a superuser you hold every permission and open every record. You can't be credited on one, so you never appear on a **Contributors** tab.

## Restoring a record's manager

A record can be left with nobody who can manage it, for example when its only manager leaves and their account is deactivated. Then nobody can change who is credited, its visibility or its contributors. As a Data Curator, you give it a manager from among the people still on it:

1. Open the record's page in the portal, whether it is private or public, and choose its **Contributors** tab.
2. Under **People**, choose **Edit** beside the person who should manage it. When nobody suitable is listed, choose **Add person**, add them, and you arrive on the same screen.
3. Under "What they may do on" the record, choose **Can manage**.
4. Choose **Save**.

The tab then shows you the person with a **Can manage** badge. You are not added to the record, and nothing stored with it names you as the one who made the change.

Choose someone who can sign in. Only a person with an active account who has claimed their profile or signed in counts as able to manage a record, so if you raise a profile nobody has claimed, the record is still without a manager. Ask that person to claim their profile first, or send them an invitation, as [People and profiles](people-and-profiles.md#invitations) describes.

:::{admonition} A record never depends on its staff
:class: note

Your role never counts towards a record's managers. You can't remove or lower the last person who counts as able to manage a record, or move a record somewhere nobody could manage it, but you, as a Data Curator, do not count as that person. That keeps every record in the hands of its own team.
:::

## Permissions that grant nothing

Two kinds of permission look as if they should open a record and do not:

- **A permission given through a group your portal made for itself**, or straight to a person, such as the right to change samples. In the administration interface it lets the person change every sample, because the administration interface asks only whether they may change samples in general. On the portal's pages it gives nothing: they are refused the editing pages of a private sample and cannot change its contributors. Rights over records reach individual records only through the four roles.
- **A permission stored for one person or group against one record**, such as one left from an older version of a portal. It grants nothing at all on a project, dataset, sample or measurement.

So when you find a person can do more than they should, the cause is a level, the Data Curator role, the superuser flag or a group of the portal's own, and never a stored permission on the record.
