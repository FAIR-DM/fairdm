# Organizations and affiliations

You correct an organization's details, fix who belongs to it and hand it to new managers when the old ones have left. Who manages an organization follows from its people's affiliations, so you change those rather than grant a permission.

The University of Bergen and every other university, institute or group on your portal is an organization. Records are credited from them, and people list them as where they work. The organization's own managers look after most of this on the portal's pages. You step in through the administration interface as a Community Manager or a superuser, when a detail is wrong, a membership needs fixing or nobody is left to manage an organization.

## What an affiliation gives

An affiliation links one person to one organization, with a type, an optional department, start and end dates and a flag for the person's primary affiliation. The type decides what the person can do.

| Type | The person |
|---|---|
| **Pending** | Says they belong, and nobody has confirmed it. It gives no rights |
| **Member** | Belongs to the organization |
| **Admin** | Belongs, and manages the organization's page and members. The portal's pages call this a manager |
| **Owner** | Belongs, manages the page, and can hand ownership to another manager |

A person has the right to manage an organization while they hold a current **Owner** affiliation and their account is active. Every superuser has it too. Nothing else gives it, so there is nothing to revoke. When you end the affiliation, change its type or deactivate the account, the right ends on the next page they open.

## How people join

When someone names an organization on their profile, an organization nobody manages gives them a **Member** affiliation at once. An organization with managers gives them a **Pending** one, which its managers confirm on the organization's people page. A person with a confirmed address at one of the organization's internet domains, as ROR lists them, skips the wait.

You see requests to manage an organization that nobody manages under [Requests to review](requests-to-review.md#organisations-nobody-manages).

## Correcting an organization

Open **Community**, then **Organizations**, and choose the organization. As a Community Manager or a superuser you can change its **Name**, **Profile**, **Parent organization**, **Profile image** and **Location**. You need a superuser account to add or delete an organization, because no role holds those rights.

An organization that came from ROR holds the registry's record under **Synchronisation**. Its name, city and country are then read-only, because the next sync would put ROR's values back, so you correct them at ROR. You can still edit its **Location**.

A **Parent organization** makes it part of another, such as a department within a university. You can't make an organization part of itself or of anything beneath it. If you delete a parent, the organizations beneath it become top-level.

## Fixing a membership

On the organization's page you see its people under **Members**, each with a type and the primary flag. **Add another Member** adds a person who already exists on your portal. The rows have no dates, so to record when someone joined or left, use **Affiliations** under **Community**.

Setting a type to **Admin** or **Owner**, or changing or deleting an affiliation that already has one of those types, needs the right to manage the organization. A Community Manager who does not own it is refused with "You do not have permission to set this affiliation to Admin or Owner for University of Bergen." The same rule holds on a person's own page, where their affiliations are listed.

**Affiliations** shows you only the affiliations of organizations you own, unless you are a superuser, who sees all of them. As a Community Manager who owns no organization you find it empty, and you change a person's affiliations from their page under **Users** instead.

To confirm a pending member when no manager is left, open the person under **Community**, then **Users**. Change the affiliation's **Type** from **Pending** to **Member** and save. To decline instead, delete the affiliation. No list action confirms several people at once.

When someone leaves, end the affiliation rather than deleting it, so the history stays. Open it under **Affiliations**, enter the date in **End date** and save. Delete an affiliation only when it was made in error.

Ending the owner's affiliation leaves the organization without an owner, so hand ownership on first.

## Handing ownership on

An owner hands ownership to another manager on the organization's people page. When the owner has left, you do it in the administration interface, as a superuser or a current owner:

1. On the **Organizations** list, tick the one organization.
2. In **New owner**, beside the **Action** menu, find the person. The field searches names, alternative names and ORCID iDs, and never offers a superuser.
3. In the **Action** menu, choose **Transfer Ownership**, then **Go**.

You see "Transferred ownership of 'University of Bergen' to Ingrid Halvorsen. The previous owner is now an administrator." Every earlier owner becomes an **Admin** and the person you chose becomes the **Owner**. A Community Manager who does not own the organization is refused with "You don't have permission to manage organization 'University of Bergen'."

The transfer is also refused, with a message naming the reason, when the organization has no members, or when the person:

- is not a member of the organization,
- has a pending affiliation, or one that has ended,
- has not claimed their account, or has a deactivated one.

## Syncing from ROR

An organization picked from ROR on a record's **Contributors** tab arrives with its ROR ID, other names, city, country, links and internet domains. Tick organizations and choose **Sync from ROR** in the **Action** menu to ask for a fresh copy of each one that holds a ROR ID. You see "Triggered ROR sync for 1 organization(s)." once the syncs are queued, or "No organizations with ROR identifiers found." when none of them holds one.

The organization's page has no field for identifiers, so you can't add a ROR ID there. An organization made by hand gets one only by being picked again from ROR. A sync then [stores ROR's record and fills only what is blank](orcid-and-ror.md#the-background-sync).
