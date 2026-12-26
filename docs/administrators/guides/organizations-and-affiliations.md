# Organizations and affiliations

You correct organizations, fix memberships and hand an organization to new managers when the old ones have left. Who manages an organization's page follows from its people's affiliations, so you change those rather than grant a permission.

Universities, institutes, research groups and companies all appear in your portal as organizations. Records are credited from them, so a citation can say where the work was done, and people list them as where they work. The organizations' own managers look after most of this on the portal's pages. You step in through the administration interface, as a Community Manager or a superuser, to correct an organization's details, to fix a membership, or to hand an organization to new managers when the old ones have left.

## Affiliation types

An affiliation links one person to one organization, with a type, an optional department, start and end dates, and a flag for the person's primary affiliation.

| Type | The person |
|---|---|
| **Pending** | Says they belong, and nobody has confirmed it. It gives no rights |
| **Member** | Belongs to the organization. This is the type a new affiliation gets unless it is pending |
| **Admin** | Belongs, and manages the organization's page and members. The portal's pages call this a manager |
| **Owner** | Belongs, manages the page, and can hand ownership to another manager |

An affiliation with no end date is current, and one with an end date is past. A person has at most one affiliation with an organization and at most one primary affiliation, and saving an affiliation as primary takes the flag off their other one. Dates can be a year (`2019`), a year and month (`2019-09`) or a full date (`2019-09-01`), as precisely as you know them.

The right to manage an organization is never stored. It is worked out each time it is needed: a person has it while they hold a current **Owner** affiliation and their account is active, and every superuser has it. Nothing else gives it, so there is nothing to revoke. When you end the affiliation, change its type or deactivate the account, the right goes on the next page.

## How people join

A person says where they work while setting up their profile, or later from their own pages. The affiliation they get depends on the organization:

- An organization nobody manages gives them a **Member** affiliation at once.
- An organization with managers gives them a **Pending** affiliation, which its managers confirm or decline on the organization's people page in the portal. A person with a confirmed address at one of the organization's internet domains, as ROR lists them, skips the wait and becomes a member.

Managing an organization's page is asked for the same way, from **Manage an organisation** in the portal's menu. A person with a confirmed address at one of its domains takes control of an organization nobody manages. When it has managers, they decide. Otherwise the request goes to a Community Manager on [Requests to review](requests-to-review.md#organisations-nobody-manages).

## Correcting an organization

Open **Community**, then **Organizations**, and choose the organization. As a Community Manager or a superuser, you can change its name, description, parent organization, image and place. You need a superuser account to add or delete an organization, because no role is given those rights.

An organization that came from ROR carries the registry's record, under **Synchronisation**. Once it does, you can't change its name, city and country, because the next sync would put ROR's values back. Correct them at ROR instead. You can still edit its **Location**.

A **Parent organization** makes the organization part of another, such as a department within a university. The portal refuses a loop, so you can't make an organization part of itself or of anything beneath it. If you delete a parent, what lies beneath it is not deleted and becomes top-level instead.

As a Community Manager you can also edit any organization's public profile on the portal's own pages, with **Edit details** on the organization's page, as its owner and managers can.

## Memberships in the administration interface

On the organization's page in the administration interface you see its members under **Members**, each with a type and the primary flag. With **Add another Member** you add a person who already exists in your portal, and the portal refuses a person who is already a member. The rows have no dates, so to set when someone joined or left, use the **Affiliations** screen.

Setting a type to **Admin** or **Owner**, or changing or deleting an affiliation that already has one of those types, needs the right to manage the organization. If you are a Community Manager and do not own the organization, you are refused with "You do not have permission to set this affiliation to Admin or Owner for University of Bergen." The same rule holds on the person's own page, where their affiliations are listed too.

On the **Affiliations** screen, under **Community**, you see every field of an affiliation, dates included. You see only the affiliations of organizations you own, unless you are a superuser, who sees all of them. As a Community Manager who owns no organization, you therefore find it empty, and change a person's affiliations from the person's page instead.

### Confirming a pending member

The organization's managers usually do this on its people page. When there are none to ask, open the person under **Community**, then **Users**, change the affiliation's **Type** from **Pending** to **Member** and save. You can't confirm several at once with a list action. To decline instead, delete the affiliation.

### Ending a membership

When someone leaves, end the affiliation rather than deleting it, so the history stays. On the **Affiliations** screen, open the affiliation, enter the date they left in **End date** and save. The rights its type gave end on the next page, so an owner who leaves no longer manages the organization. Delete an affiliation only when it was made in error.

Ending the owner's affiliation leaves the organization without an owner. Hand ownership on first.

## Handing ownership on

An organization's owner can hand ownership to another manager on its people page, with **Hand ownership over**. When the owner has left and cannot, you transfer it in the administration interface, as a superuser or a current owner:

1. On the **Organizations** list, tick the one organization.
2. In **New owner**, beside the **Action** menu, find the person who will own it. The field searches names, alternative names and ORCID iDs, and never offers a superuser.
3. In the **Action** menu, choose **Transfer Ownership** and choose **Go**.

You then see "Transferred ownership of 'University of Bergen' to Ingrid Halvorsen. The previous owner is now an administrator." Every earlier owner becomes an **Admin**, and the person chosen becomes the **Owner**. If you are a Community Manager and do not own the organization, you are refused, because holding the role does not give you the right to manage it.

The transfer is refused, with a message naming the reason, when the organization has no members or the new owner:

- is not a member of the organization,
- has a pending affiliation, or one that has ended,
- has not claimed their account, or has a deactivated one.

## Organizations from ROR

An organization picked from ROR on a record's **Contributors** tab arrives with its ROR ID, its other names, its city, country and links, and the internet domains ROR lists for it. A background sync keeps that record current. With **Sync from ROR**, in the **Action** menu, you ask for a fresh copy of each ticked organization that holds a ROR ID, and you see "Triggered ROR sync for 1 organization(s)." once the syncs are queued. How the sync works, and what it changes, is in [ORCID and ROR](orcid-and-ror.md).

The organization's page has no field for identifiers, so you can't add a ROR ID to an organization in the administration interface. An organization made by hand gets one only by being picked again from ROR.
