# Accounts and signup

You decide who may make an account on your portal, and you can create, stop and restore accounts yourself. On a FairDM portal the person credited on a dataset and the person who signs in are one record, so an account is a profile someone can sign in to.

Your portal often credits people before they have an account: an import names the authors of an old dataset, or a manager adds a colleague to a record's contributors. Those people exist as profiles that nobody can sign in to. When the real person arrives, they take over the profile that already holds their credits rather than starting a second one. This guide covers the account side of that. You find profiles that are only credited, and how to look after them, in [People and profiles](people-and-profiles.md).

## Account states

You see each person's state in the **Account state** column of the **Users** list.

| State | The person |
|---|---|
| **Ghost** | Was made only to be credited. They have no email address, and nobody can sign in to them |
| **Invited** | Has an email address and has not been claimed |
| **Claimed** | Has been taken over by the person they describe, or created by signing up |
| **Inactive** | Has been deactivated, whatever else is true of them |

You see the first state that fits, taken in the order **Inactive**, **Claimed**, **Invited**, **Ghost**. You can't set a state by hand. It follows each time from whether the account is active, whether it is claimed and whether it has an email address.

:::{admonition} An account made with createsuperuser is not "Claimed"
:class: note

The superuser account your portal's developer made with `createsuperuser` shows as **Invited**, because nothing marked it claimed. It still signs in and is in use, and wherever it matters, such as who may edit a profile, the portal asks whether a person can actually sign in rather than reading the state.
:::

## Who may sign up

Three things decide whether a visitor can make an account for themselves.

**The `allow_signup` switch.** The switch is off on a new portal. While it is off, your portal accepts no signup at all, by email or by ORCID, and the signup page reads "We are sorry, but the sign up is currently closed." You turn it on as a superuser:

1. In the administration interface, open **django-waffle**, then **Switches**.
2. Choose `allow_signup`. If it is not listed yet, choose **Add switch** and give it that name.
3. Tick **Active** and choose **Save**.

Untick **Active** to close signup again. Accounts that exist keep working.

**Invitation-only signup.** Whoever deploys your portal turns it on with the [`FAIRDM_INVITATION_ONLY_SIGNUP`](../../portal-developers/reference/settings.md#fairdm_invitation_only_signup) setting. With it on and the switch on, the signup page takes only people whose address your portal already knows to be theirs, such as someone who follows an invitation and chooses to set up an account, and refuses everyone else. Use it if your portal serves a known group, and send invitations as [People and profiles](people-and-profiles.md#invitations) describes.

**The sign-up links.** The home page offers **Create account** while the [`ACCOUNT_ALLOW_REGISTRATION`](../../portal-developers/reference/settings.md#account_allow_registration) setting is on, which whoever deploys your portal can change. It only hides the links, and the signup page still opens for anyone who has its address, so close signup with the switch.

## What a visitor goes through

A visitor signs up with an email address and a password, and confirms the address with a code your portal emails to them. A production portal always asks for that confirmation, because a signup with the address of an unclaimed profile takes that profile over, and only a confirmed address proves it is theirs. Until the code is entered, the profile looks as it did to everyone else.

Afterwards the visitor is taken through a few steps that set up their profile, including one headed "Is this you?" that offers profiles your portal already holds under their name. A profile that holds their ORCID iD or a confirmed address of theirs joins their account at once. One that matches only by name waits for you, as Community Manager, on [Requests to review](requests-to-review.md).

## Signing in with ORCID

People can sign in with their ORCID iD once you have registered your portal with ORCID, which you do as a superuser. Register your portal as an application in ORCID's developer tools, with this redirect address and your portal's address in place of the example:

```text
https://cores.example.org/account-center/orcid/login/callback/
```

ORCID gives you a client ID and a secret. In the administration interface, open **Social Accounts**, then **Social applications**, and choose **Add social application**. Set **Provider** to ORCID, give it a **Name**, enter the client ID and the secret, add your portal's site under **Sites** and save. The sign-in page offers ORCID from then on.

Signing in with an iD that an unclaimed profile holds claims that profile. A deactivated profile is never claimed this way, and signing in does not reactivate it.

## Creating an account

You create an account when signup is closed, or to set someone up before they arrive. You need the superuser account, because no role holds the right to add people.

1. Open **Community**, then **Users**, and choose **Add user**.
2. Enter the person's **First name**, **Last name** and **Email address**. They sign in with the address.
3. Enter a password under **Password** and again under **Password confirmation**. It has to pass the portal's password checks.
4. Choose **Save**. The person's page opens.

The new account shows as **Invited**. The person confirms their address the first time they sign in, which marks the account **Claimed**. To spare them that for an address you have already checked, add a row under **Email addresses** on their page with the address, and tick **Primary** and **Verified**.

A new account holds no role and is credited on nothing, so it sees what any signed-in person sees. [Give it a role](portal-roles.md#giving-someone-a-role) if it needs one.

## Deactivating an account

Deactivating stops an account without deleting the person, so their credits, their affiliations and the history of their records stay. As a Community Manager, a Portal Administrator or a superuser, you do it on the person's page: untick **Active** under **Account** and save.

A deactivated person can't sign in and no route can claim them. They are left off the team page, and they no longer count as someone who can manage a record. As a Community Manager you can then [correct their profile](people-and-profiles.md#correcting-a-profile).

To reactivate the account, tick **Active** again and save. The person returns to the state their other fields give: **Claimed** if they had claimed the profile, **Invited** or **Ghost** if not. To find deactivated people, choose **No** under **By active** on the **Users** list.

## Changing an email address

A password reset goes to a person's email address, so whoever changes the address of an account could take it over. As a Community Manager or Portal Administrator you change the address of an ordinary member, including one who signs in. You don't change the address of a superuser, of a person who holds a role, or of your own account. A superuser does those. When you change the address on a person's page, their old address is removed from the addresses they sign in with, so a password reset no longer reaches it. The new address becomes their primary one and stays unverified until they confirm it.

Each change is written to the activity history with your name and the person's. If the history can't be written, nothing is changed and you see an error. A superuser reads the history under **Actions**, in the activity stream section of the administration interface. A portal without the activity addon has no history, and changing an address works all the same.

Setting someone's password is not account care. Members reset their own password by email, and only a superuser sets one on the person's page.

You can give a profile nobody has ever held the address an invitation goes to. A password reset is never sent to such a profile, because it would hand it a password without anyone claiming it.

## The record of claims

Every attempt to claim a profile, and every merge of two people, goes into the claiming audit log. As a superuser you read it under **Community**, then **Claiming audit logs**, and nobody can change or delete an entry. Each entry records how the claim was made and, when it failed, [what stopped it](../reference/claiming-audit-logs.md).
