# Duplicates and merging

When the same researcher turns up twice in your portal, once as a profile someone credited and once as the account they made, you merge the two. Everything moves onto the record you keep and the other is deleted.

Duplicates come from the way people are credited. A manager adds a colleague by hand, an import brings in the authors of an old dataset, and later the colleague signs up with a different spelling of their name. Each copy collects its own credits, so the researcher's work is split across two profiles and neither tells the whole story. A merge joins them. As a Community Manager it is your job, and you can do it as a superuser too. This guide builds on [People and profiles](people-and-profiles.md).

## Finding duplicates

Open a person's page under **Community**, then **Users**. When your portal holds other people with a similar name, you see a panel headed **Possible Duplicate Persons** at the foot of the page. It lists each of them with their email address and how similar the names are, as a percentage. Names are compared without regard to the order of their words, so "Halvorsen, Ingrid" and "Ingrid Halvorsen" count as the same, and only names that score 85 percent or more are shown. Profiles with a withheld name are never suggested.

The panel only suggests. Two people with similar names are often two people, so check their institutions, their co-authors and their ORCID iDs before you merge. **Dismiss** hides a suggestion you have ruled out for the rest of your session. **Merge** opens the merge page, described below.

## Which record to keep

A merge has a record that you keep and a record that you merge away. The one merged away is deleted. Keep the one the person signs in with, because the kept record's account stays exactly as it was: claimed or not, active or not, with its own primary email address and primary affiliation.

You may merge away a person somebody can sign in to, or once could, only as a superuser: a claimed account, someone who has signed in, one with a password or a connected ORCID sign-in, a staff account or a superuser. If you try as a Community Manager, you are sent back to that person's page with "Someone can sign in to Ingrid Halvorsen, so only a superuser may merge it into another person." You can still keep that person and merge a duplicate profile into them, which is the usual case.

## Merging two people

1. On the **Users** list, tick the one person to merge away. This is the record that will be deleted.
2. In the **Action** menu, choose **Merge selected Person into another** and choose **Go**. If you tick more than one person, or none, you are refused with "Please select exactly one Person to merge."
3. On the **Merge Person** page, find the record to keep in **Merge into**. The field searches names, alternative names and ORCID iDs. It does not search email addresses, and it never offers a superuser.
4. Read the table headed "Data to be transferred from", which counts the contributions, identifiers and affiliations that will move.
5. Choose **Confirm Merge**.

From the **Possible Duplicate Persons** panel, **Merge** opens the same page for the person whose page you were on, with the suggested person already chosen in **Merge into**. The suggested person is then the one kept, so check the direction before you confirm.

After the merge, you land on the kept person's page with "Successfully merged Ingrid Halvorsen into Ingrid Halvorsen."

:::{admonition} A merge cannot be undone
:class: warning

The record merged away is deleted, along with any session it was signed in with. Nothing keeps a copy of it, so read both records before you confirm.
:::

## What moves

The kept record takes over:

- **The credits.** Where both people are credited on the same record, one credit remains, with the higher of the two levels and the roles of both, named in the citation when either was, and kept under the kept person's organization.
- **The identifiers.** An identifier is dropped when the kept person already holds one of the same type, such as a second ORCID iD.
- **The affiliations.** Where both belong to the same organization, one affiliation remains with the higher type, so an owner stays the owner. The kept person's primary affiliation stays primary.
- **The email addresses and sign-ins**, such as an ORCID sign-in. The address the merged-away person was credited under becomes an unconfirmed address of the kept person.
- **The biography and the photo**, only where the kept person has none.

The kept person's names, links, alternative names and languages stay as they were. Every merge is written to the claiming audit log with the method **Admin-Initiated Merge**.

## When a merge is refused

The merge page refuses you, with a message, in these cases:

- The person to merge away holds a role or belongs to a group. Take the role away first, so the merge does not lose it or hand it to the other person.
- The person to merge away has a request to manage an organization waiting. Decide it on [Requests to review](requests-to-review.md), or ask the organization's managers to, first.
- Either person has had their name withheld. A withheld profile keeps its details where they are, so it cannot be merged.
- You chose the same person on both sides.

## Deleting rather than merging

You cannot delete a person who is credited on records, because their credits feed the records' citations and published metadata. When the same researcher appears twice, merge them instead. When a person has asked not to be named, withhold the name as [People and profiles](people-and-profiles.md#withholding-a-name) describes. The rare case where a credited person really must go is covered by [Delete a credited person or organization](../how-to/delete-a-credited-person-or-organization.md).
