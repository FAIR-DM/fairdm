# How to merge two person records

A merge moves everything one person record holds onto another and deletes the first. You do this when the same researcher appears twice, for example as an imported profile and as a registered account.

Only people who hold the permission to change people see **Merge selected Person into another**. The Portal Administrator and Community Manager roles hold it, and so does a superuser. Only a superuser may merge away a person somebody can sign in to, such as a claimed account, a person who has signed in or a superuser; anyone else is sent back to that person's page. Either role can still keep such a person and merge a duplicate profile into it.

```{warning}
A merge cannot be undone. The record you merge away is deleted, and so are the sessions it held. Check which record is which before you confirm.
```

## Before you start

Decide which record survives. Keep the one the person signs in with. A merge leaves the survivor's account as it was: merging two profiles nobody has claimed leaves the survivor unclaimed, and merging into a deactivated account leaves it deactivated.

The merge is refused while the record to merge away holds a portal role, or has a request to manage an organisation waiting. Take the role away, or decide the request, first.

## Steps

1. In the administration interface, open **Community** and select **Users**.

2. Tick the box beside the record to merge away. This is the one that will be deleted. Tick exactly one box.

3. In the **Action** menu, choose **Merge selected Person into another** and select **Go**.

4. On the **Merge Person** page, search for the record to keep in **Merge into**. The field finds people by name, alternative name or ORCID iD. It does not search email addresses and it never offers a superuser account. Choosing the person you are merging away is refused.

5. Check the table at the foot of the page. It counts the contributions, identifiers and affiliations that will move.

6. Select **Confirm Merge**.

To start from a likely duplicate instead, open the person's change form and look for the **Possible Duplicate Persons** panel at the foot. Select **Merge** beside a name to open the same page for the person whose form you are on, with the name you selected already chosen in **Merge into**. That name is the record to keep, so check it before you confirm.

## The result

The administration interface opens the surviving record and confirms the merge. The surviving record has taken over:

- The contributions of the discarded record. Where both people are credited on the same record, one credit remains, with the survivor's own organization, the higher of the two levels, the roles of both, and named in the citation when either was.
- The identifiers, unless the survivor already holds one of the same type or the same value is held elsewhere. Those are dropped.
- The affiliations. Where both belong to the same organization, one affiliation remains, with the higher membership, so an owner stays the owner. The survivor's primary affiliation stays primary.
- The email addresses and the linked sign-in accounts, such as ORCID. The survivor's primary address stays primary. The address the discarded record was credited under becomes an unconfirmed address of the survivor.
- The permissions stored on objects other than projects, datasets, samples and measurements.
- The profile text and the photo, only where the survivor has none.

Nothing else is copied. The names, links, alternative names, languages and email address on the survivor stay as they were.

The merge is recorded in the claiming audit log with the method **Admin-Initiated Merge**. Because the discarded record no longer exists, its **Source person** shows no name. See [Claiming audit logs](../reference/claiming-audit-log.md).

Why a merge is limited to a role rather than to superusers is in [ADR 0021](../../adr/0021-claims-and-merges-belong-to-a-named-role.md). What a merge means for a profile is in [Profile claims](../../users/explanation/profile-claims.md).
