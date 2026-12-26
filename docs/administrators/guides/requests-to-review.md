# Requests to review

Some things people ask of your portal need someone to decide them, and as a Community Manager that is you. They wait for you on one page, **Requests to review**.

Most of what people do in your portal settles itself. A newcomer whose ORCID iD or confirmed address matches a profile gets that profile at once, and a person who asks to manage an organization that already has managers is answered by those managers. Three kinds of request have nobody to settle them, because your portal cannot tell whether they are true: a profile claimed only by its name, a request to manage an organization that nobody manages yet, and an answer to an invitation that says the credit is wrong. This guide covers the page where they wait and what each of your decisions does. It builds on [People and profiles](people-and-profiles.md), which explains invitations and withheld names.

## Opening the page

You find **Requests to review** in the portal's own menu, under **Community**, at `/review/requests/`. It is a page of the portal, not of the administration interface, and only a person who holds the Community Manager role is offered it or let in. Everyone else is refused, a superuser in no role included, so a superuser who decides requests holds the role too.

The page has three parts, and a part with nothing waiting reads "Nothing waiting." You make each decision once. If you and another Community Manager decide the same request at the same moment, the second of you is told it is already decided and nothing changes.

## Profiles people say are theirs

A newcomer meets a step headed "Is this you?" while setting up their profile, which offers the profiles your portal already holds under their name. A profile that holds their ORCID iD or a confirmed address of theirs is joined to their account straight away. One that matches only by name might belong to someone else with the same name, so the claim waits here for you.

Each claim shows you two sides. **Asked by** is the newcomer, with their email addresses and what the portal knows of them. **The profile** is the profile they claim, with the address it was credited under and the records it is credited on. A note under them gives what the newcomer wrote, after "They say:". Compare the two: a shared institution, a shared co-author or an address at the same domain makes the claim likely, and two different fields of work make it unlikely.

**Join the profiles** moves everything the profile holds onto the newcomer's account and deletes the profile, in the same way as a merge. The credits move with their levels and roles, and so do the identifiers and affiliations, and the profile's names are added to the newcomer's alternative names so a search for either finds them. You then see, for example, "Ingrid Halvorsen is joined to Ingrid Halvorsen's profile.", and the newcomer is emailed that their claim was approved.

**Decline** opens a box headed "Why you decline". Write a reason or leave it empty, and choose **Decline and send**. The profile stays as it was, and the newcomer is emailed the decision, with your reason when you gave one.

You cannot decide your own claim, so a claim made by a Community Manager waits for another. If a join can no longer happen, because the profile was claimed or signed in to in the meantime, you are refused with "Ingrid Halvorsen can no longer be joined. You can still decline."

## Organisations nobody manages

A person can ask to manage an organization's page from **Manage an organisation** in your portal's menu. When the organization already has managers, they decide. When it has none, the request comes to you here, and the row shows who asked and for which organization, such as "Tomas Berg → University of Bergen".

The row also says "No email at its domains". A person with an address at one of the organization's internet domains, as ROR lists them, takes control without asking, so every request that reaches you here comes from someone the portal could not check that way. Look for another reason to trust it before you approve.

**Approve** makes the person the owner of an organization that has no owner, and an administrator of one that has, and you see "Tomas Berg now manages University of Bergen." **Decline** grants nothing and gives no reason, and you see "Declined. Tomas Berg does not manage University of Bergen." Ownership and the other affiliation types are covered in [Organizations and affiliations](organizations-and-affiliations.md).

## Answers to invitations

When someone answers an invitation by saying the credit is not theirs, or by asking not to be listed, the answer waits here for you. Each row names the person and their answer, and who credited them, after "Credited by".

**Said it isn't them.** The only button you have is **Dealt with**. The portal changes nothing on the record, because only its managers can say who should be credited, so contact them first, then mark the answer dealt with.

**Asked not to be listed.** The row gives their reason: "Didn't take part", "Took part, wants no name shown" or "Something else", with their note if they wrote one. **Withhold their name** replaces the name with "Name withheld" everywhere it is read, as [People and profiles](people-and-profiles.md#withholding-a-name) describes, and keeps the credits. **Keep as it is** records that you decided and changes nothing. For "Didn't take part", the right answer is usually to keep the profile and ask the record's managers to remove the credit, since withholding a name keeps the credit in place.

:::{admonition} A withheld name cannot be given back on a screen
:class: warning

Withholding moves the name, biography, photo, links and identifiers off the profile, and no screen restores them. Decide it only when the person has asked for it.
:::
