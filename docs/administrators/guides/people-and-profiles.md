# People and profiles

Many of the people your portal credits have never signed in, and as a Community Manager you look after their profiles until they do. You correct them, invite their owners in and withhold a name when someone asks not to be listed.

A dataset can name a dozen people, and only some of them will ever use your portal. The rest still need to be credited correctly, cited under the right name and reachable when they turn up. Each of them has a profile that nobody can sign in to. This guide builds on [Accounts and signup](accounts-and-signup.md), which explains the four account states.

## Where profiles come from

Most profiles are made on a record's **Contributors** tab, by the people who manage the record. When they credit a colleague, they find the colleague in your portal, pick them from ORCID or type their name. Each route that makes a new person makes a profile with a name, an ORCID iD when it came from ORCID, no email address and no account. The user guide explains [adding a person to a record](../../users/guides/contributors.md#credit-a-person) from the manager's side.

As a superuser you have two more routes. The **Import** button on the **Users** list reads a spreadsheet, and **Add user** creates an account with a password, as [Creating an account](accounts-and-signup.md#creating-an-account) describes. To credit someone who has not joined, use the **Contributors** tab or the import, so that the profile stays one you can look after as a Community Manager.

## Importing a spreadsheet

You give the import a spreadsheet with these columns, any of which may be empty:

```text
uuid,name,first_name,last_name,orcid,ror_id,affiliation
,Ingrid Halvorsen,Ingrid,Halvorsen,0000-0002-1825-0097,,
,Tomas Berg,Tomas,Berg,,04aj4c181,University of Bergen
```

A row with an `orcid` finds the person who holds that iD, or makes them from their ORCID record. A row without one makes a new person, unless its `uuid` names someone your portal already holds. A row with an `affiliation` makes the person a member of that organization, and creates the organization when it does not exist, from ROR when you give a `ror_id`. A row that matches a claimed person is refused, so an import never overwrites an account in use.

Every row is written as soon as you submit the file, with no preview. The import waits a second and a half after each row, so a spreadsheet of three hundred people takes several minutes.

## Correcting a profile

When an import spelled a name wrong or a profile needs a photo and a biography, you correct it on the portal's own pages. Open the person's page and choose **Edit profile**. Choose **Save**, and you return to the profile with "Your changes were saved."

You see **Edit profile** on an ordinary member's profile, whether or not they sign in. You don't see it on your own profile as a Community Manager's right, or on the profile of a superuser or of someone who holds a role, though the person themselves edits their own. A superuser and the holders of other roles never see the button, though a superuser can still change a person in the administration interface.

Your edit does not claim the profile or activate it.

In the administration interface you can also change a profile's names, biography and email address, under **Community**, then **Users**. It leaves the whole page read-only for a superuser and for your own account. On a person who holds a role it leaves everything read-only except the roles, which only a Portal Administrator changes. [Changing an email address](accounts-and-signup.md#changing-an-email-address) explains the address. Changing an address and deactivating an account are written to the activity history, and if the history can't be written, nothing is changed.

## Invitations

An invitation asks a credited person to come and answer for their credits. It goes to the profile's email address, so give the profile an address first. It lists the records the profile is credited on. You send invitations as a Community Manager or a superuser:

1. Open **Community**, then **Users**. Under **By Claimed Status**, choose **Unclaimed**.
2. Tick the people to invite.
3. In the **Action** menu, choose **Send an invitation to the selected people** and choose **Go**.

You see how many invitations were sent, such as "2 invitations were sent.", and a warning for each person who could not be invited, such as someone with no email address, or someone who is claimed or deactivated.

The person follows the link and answers in one of three ways:

- **Set up an account.** They sign up with the invited address and the profile becomes theirs. They don't confirm the address again, because the link proved it, and this works even when signup is [invitation-only](accounts-and-signup.md#who-may-sign-up).
- **It isn't them.** The answer waits on **Requests to review**. You sort out the credit with the record's managers and mark the answer dealt with.
- **They don't want to be listed.** They say why: they did not take part, they took part but want no name shown, or something else. The answer waits on **Requests to review**, where you withhold the name or keep the profile as it is.

An invitation stays open for the time the [`CLAIM_TOKEN_MAX_AGE`](../../portal-developers/reference/settings.md#claim_token_max_age) setting gives, and whoever deploys your portal changes it. It closes earlier once the profile is claimed, deactivated or signed in to, or once you have decided the answer. A person can change their answer until you decide it. As a superuser you read every invitation with its answer under **Onboarding**, then **Invitations**. You can't change anything there.

## Withholding a name

A person who took part in the work but doesn't want to be named can have their name withheld. Their profile then shows "Name withheld" everywhere it is read: on pages, in lists and searches, in citations, in the API and in every metadata export. The credits stay, so the record still counts the work. So does the email address, which is never shown.

You withhold a name as a Community Manager, on **Requests to review**, by choosing **Withhold their name** on the person's answer to an invitation. The name, biography, links, identifiers and affiliations move off the profile into a record of their own, the photo file is deleted, and a later sync with ORCID can't bring them back. You can withhold the name only of a profile nobody can sign in to.

As a Community Manager or superuser you see every withheld profile under **Community**, then **Withheld profiles**, with who decided and when. That screen never shows the details that were withheld, and no screen gives them back. When the person asks to be forgotten, select their profile there and choose **Erase the kept details and email of the selected profiles**. After a confirmation page, the kept details and every email address held for them are deleted for good, the name can never be restored, and the credits stay. As with the rest of looking after accounts, you can't erase for a superuser, another role holder or yourself, and what you erase is recorded in the activity history, naming you and the person. You also can't merge a withheld profile with another person, so its details stay where they are.

## When someone asks

When a person asks what your portal holds about them, you open their page under **Users**, and you look at their public profile and the records they are credited on. As a superuser you also produce the record of the legal documents they agreed to on **Everything held about a person**, under **Compliance**, as [Legal documents](legal-documents.md#what-a-person-agreed-to) describes. If you try to delete a person who is credited on records, you are refused. [Delete a credited person or organization](../how-to/delete-a-credited-person-or-organization.md) says what to do instead.
