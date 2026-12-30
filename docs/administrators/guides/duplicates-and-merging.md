# Duplicates and merging

When the same researcher turns up twice in your portal, once as a profile someone credited and once as the account they made, you merge the two. Everything moves onto the record you keep and the other is deleted.

Duplicates come from the way people are credited. A manager adds a colleague by hand, an import brings in the authors of an old dataset, and later the colleague signs up with a different spelling of their name. Each copy collects its own credits, so the researcher's work is split across two profiles. You merge as a Community Manager or a superuser, and the Portal Administrator role doesn't include it. [People and profiles](people-and-profiles.md) explains the profiles you merge.

## Finding duplicates

Open a person's page under **Community**, then **Users**. When your portal holds other people with a similar name, you see **Possible Duplicate Persons** at the foot of the page. It lists each of them with their email address and how similar the names are, as a percentage. Names are compared without regard to word order, so "Halvorsen, Ingrid" and "Ingrid Halvorsen" count as the same, and you see only names that score 85 percent or more. Profiles with a withheld name are never suggested.

The panel only suggests. Two people with similar names are often two people, so check their institutions, co-authors and ORCID iDs before you merge. **Dismiss** hides a suggestion you have ruled out for the rest of your session.

## Which record to keep

You keep one record and merge the other away, which deletes it. Keep the one the person signs in with, because the kept record's account stays exactly as it was: claimed or not, active or not, with its own primary email address and primary affiliation.

As a Community Manager you may merge away an ordinary member's account as well as a profile nobody can sign in to. You may not merge away a superuser or a person who holds a role, and you may not merge a profile into your own account. You are sent back to the person's page with "You may not merge Ingrid Halvorsen into another person." and nothing changes. Another Community Manager, or a superuser, does what you may not. Every merge you make is written to the activity history, with your name and the person kept. If the history can't be written, the merge is not made and you see an error.

## Merging two people

1. On the **Users** list, tick the one person to merge away.
2. In the **Action** menu, choose **Merge selected Person into another** and choose **Go**. If you tick none or more than one, you are refused with "Please select exactly one Person to merge."
3. On the **Merge Person** page, pick the record to keep in **Merge into**. The field searches names, alternative names and ORCID iDs. It doesn't search email addresses, and it never offers a superuser.
4. Read the table headed "Data to be transferred from", which counts the contributions, identifiers, affiliations, claims and invitations that will move. Every claim the person made or that was made on them, whether it is waiting, approved or declined, and their invitations pass to the person you keep, so decided claims stay on record. A claim between the two people stays behind.
5. Choose **Confirm Merge**.

From **Possible Duplicate Persons**, **Merge** opens the same page for the person whose page you were on, with the suggested person already chosen in **Merge into**. The suggested person is the one kept, so check the direction before you confirm.

You land on the kept person's page with "Successfully merged Ingrid Halvorsen into Ingrid Halvorsen."

:::{admonition} A merge can't be undone
:class: warning

The record merged away is deleted, along with any session it was signed in with. Nothing keeps a copy of it, so read both records before you confirm.
:::

## What moves

The kept record takes over:

- **The credits.** Where both people are credited on the same record, one credit remains, with the higher of the two levels and the roles of both. It is named in the citation when either was, and stays under the kept person's organization.
- **The identifiers.** An identifier is dropped when the kept person already holds one of the same type, such as a second ORCID iD.
- **The affiliations.** Where both belong to the same organization, one affiliation remains with the higher type, so an owner stays the owner. The kept person's primary affiliation stays primary.
- **The email addresses and sign-ins**, such as an ORCID sign-in. The address the merged-away person was credited under becomes an unconfirmed address of the kept person.
- **The biography and the photo**, only where the kept person has none.

The kept person's names, links, alternative names and languages stay as they were. Every merge is written to the claiming audit log with the method **Admin-Initiated Merge**.

## When a merge is refused

You are refused, with a message, in these cases:

- The person to merge away holds a role or belongs to a group. Take it away first, so the merge doesn't lose it or hand it to the other person.
- The person to merge away has a request to manage an organization waiting. Decide it on [Requests to review](requests-to-review.md), or ask the organization's managers to, first.
- Either person has had their name withheld. You see "A profile with its name withheld cannot be merged, so its details stay."
- You choose the same person on both sides.

## Deleting rather than merging

You can't delete a person who is credited on records, because their credits feed the records' citations and published metadata. When the same researcher appears twice, merge them instead. When a person has asked not to be named, withhold the name as [People and profiles](people-and-profiles.md#withholding-a-name) describes. When a credited person really must go, [Delete a credited person or organization](../how-to/delete-a-credited-person-or-organization.md) says how.
