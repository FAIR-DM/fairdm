# People and profiles

Many of the people your portal credits have never signed in, and as a Community Manager you look after their profiles until they do. You correct them, invite their owners in and withhold a name when someone asks not to be listed.

A dataset can name a dozen people, and only some of them will ever use the portal. The rest still need to be credited correctly, cited under the right name and reachable when they do turn up. FairDM keeps a profile for each of them that nobody can sign in to, and as the Community Manager you are the person who corrects those profiles, invites their owners in and honours a request not to be named. This guide builds on [Accounts and signup](accounts-and-signup.md), which explains the four account states.

## Where profiles come from

Most profiles are made on a record's **Contributors** tab, by the people who manage the record. A manager who credits a colleague finds them in the portal, picks them from ORCID, or types their name. Each route that makes a new person makes a **Ghost**: a name, an ORCID iD when it came from ORCID, no email address and no account. The user guide explains [adding a person to a record](../../users/guides/contributors.md#credit-a-person) from the manager's side.

Two more routes are open to you as a superuser. The **Import** button on the **Users** list reads a spreadsheet of people, and **Add user** creates a person with a password, which is an account rather than a profile, as [Creating an account](accounts-and-signup.md#creating-an-account) describes. To credit someone who has not joined, prefer the **Contributors** tab or the import, so that the profile stays one that a Community Manager can look after.

### Importing a spreadsheet

You give the import a spreadsheet with these columns, any of which may be empty:

```text
uuid,name,first_name,last_name,orcid,ror_id,affiliation
,Ingrid Halvorsen,Ingrid,Halvorsen,0000-0002-1825-0097,,
,Tomas Berg,Tomas,Berg,,04aj4c181,University of Bergen
```

A row with an `orcid` finds the person who holds that iD, or makes them from their ORCID record. A row without one makes a new person, unless its `uuid` names one your portal already holds. A row with an `affiliation` links the person to that organization as a member, and makes the organization when it does not exist, from ROR when `ror_id` is given. A row that would change a claimed person is refused, so an import never overwrites an account in use.

Every row is written as soon as you confirm the file, with no preview, and the import waits a second and a half after each row so that ORCID and ROR are not asked too often. A spreadsheet of three hundred people takes several minutes. **Export** writes the people on the list to a file, and anyone who can open the list may use it.

## Correcting a profile

When an import spelled a name wrong or a profile needs a photo and a biography, you correct it as a Community Manager on the portal's own pages. Open the person's page in the portal and choose **Edit profile**. The page offers you the fields a person would get for their own profile: given name, family name, display name, alternative names, photo, biography, languages and links. Choose **Save**, and the page returns you to the profile with "Your changes were saved."

You are offered **Edit profile** only while nobody can sign in to the profile and look after it themselves. That is the case when the account is deactivated, or when the profile is unclaimed and nobody has ever signed in to it. Once a person can sign in, only they edit their profile, and as a Community Manager you are no longer offered the page. A superuser and the other roles are never offered it, though a superuser can still change a person in the administration interface.

Your edit does not claim the profile, activate it or record who made it. If the person claims the profile while you have the page open, saving is refused and nothing is stored.

As a Community Manager you can also change a profile's names, biography and email address on its page under **Community**, then **Users**. The administration interface leaves the email address read-only for a person who can sign in, as [Changing an email address](accounts-and-signup.md#changing-an-email-address) explains.

## Invitations

An invitation asks a credited person to come and answer for their credits. It goes to the profile's email address, so give the profile an address first, and it lists the records the profile is credited on. You send it as a Community Manager or a superuser:

1. Open **Community**, then **Users**. Choose **Unclaimed** under **By Claimed Status** to find the profiles nobody has claimed.
2. Tick the people to invite.
3. In the **Action** menu, choose **Send an invitation to the selected people** and choose **Go**.

The list tells you how many invitations were sent, such as "2 invitations were sent.", and names any person it could not invite: one with no email address, and one who is claimed or deactivated.

The person follows the link and answers in one of three ways:

- **Set up an account.** They sign up with the invited address, and the profile becomes theirs. They do not have to confirm the address again, because the link proved it, and this works even when signup is [invitation-only](accounts-and-signup.md#who-may-sign-up).
- **It isn't them.** The answer waits on **Requests to review**, where you, as a Community Manager, mark it as dealt with and sort out the credit with the record's managers.
- **They don't want to be listed.** They say why: they did not take part, they took part but want no name shown, or something else. The answer waits on **Requests to review**, where you, as a Community Manager, either withhold the name or keep the profile as it is.

An invitation stays open for the time the [`CLAIM_TOKEN_MAX_AGE`](../../portal-developers/reference/settings.md#claim_token_max_age) setting gives, seven days unless your portal changed it. It closes earlier once the profile is claimed, deactivated or signed in to, or once a Community Manager has decided the answer. A person can change their answer until it is decided. As a superuser you can read every invitation with its answer on the **Invitations** screen under **Onboarding**. Nothing can be changed there.

## Withholding a name

A person who took part in the work but does not want to be named can have their name withheld. The profile then shows "Name withheld" everywhere it is read: on pages, in lists and searches, in citations, in the API and in every metadata export. Its credits stay, so the record still counts the work, and its email address and affiliations stay too.

You withhold a name as a Community Manager from **Requests to review**, by choosing **Withhold their name** on the person's answer to an invitation. The name, the biography, the photo, the links and the identifiers are moved off the profile into a record of their own, and a later sync with ORCID cannot bring them back. You can withhold the name only of a profile nobody can sign in to.

As a superuser you see every withheld profile under **Community**, then **Withheld profiles**, with who decided and when. The screen never shows the details that were withheld, and no screen gives them back. You also cannot merge a withheld profile with another person, so that its details stay where they are.

## Personal data

A person record is personal data: a name, often an email address, a biography, credits and affiliations. Three things follow from how FairDM stores it.

- No public page, citation, API response or metadata export shows a person's email address or anything about their account, such as whether they have a password.
- An address is shown only to people whose work needs it: everyone who can open the **Users** list, a Community Manager deciding a claim on **Requests to review**, and the managers of an organization when someone asks to manage it with an address at its domain.
- A ghost has no email address, so there is none to show or to lose.

When someone asks what your portal holds about them, you can produce as a superuser the record of the legal documents they have agreed to on the **Everything held about a person** screen, described in [Legal documents](legal-documents.md#what-a-person-agreed-to). The rest is on their page under **Users**, on their public profile and on the records they are credited on. If you try to delete a person who is credited on records, you are refused, and [Delete a credited person or organization](../how-to/delete-a-credited-person-or-organization.md) describes what to do instead.
