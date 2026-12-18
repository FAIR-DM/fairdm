# Profile claims

This page explains how a person takes over a profile that was created for them before they had an account, why FairDM offers the routes it does, and what each route changes. It covers the routes a person can use in a portal today. It does not cover how to run a merge or correct a profile, which are tasks for administrators, or the account states themselves, which are in [Accounts and credits](../../administrators/explanation/accounts-and-credits.md).

## Why profiles are claimed

A portal is often filled before its users arrive. Datasets are imported, and the people who collected them are credited from publications, spreadsheets or a registry. Those credits need a person to attach to, so the portal creates a profile for each one. The profile has a name, may have an ORCID iD or an email address, and has no account behind it. It is **unclaimed**.

When the real person turns up, there are two ways it could go wrong. They might register a second, separate account, leaving their past work credited to a profile they cannot reach. Or someone else might take over the profile. Claiming is the rule that joins the two safely. The person proves they are the profile's owner, and the existing profile becomes their account. Their past credits are already on it, so their history is intact and they have one identity instead of two.

Claiming is only for a profile someone else created. A person who signs up with an address no profile holds creates their own profile, so it is claimed from the start, with email or with ORCID and whichever value `ACCOUNT_EMAIL_VERIFICATION` has. Nothing about that sign-up goes through the routes below or the audit log.

## What claiming changes

A successful claim marks the profile claimed and active, so the person can sign in to it. It changes nothing else about the profile's credits, affiliations or identifiers. Whichever route is used, the attempt is written to an audit log. The log records the method used, the profile concerned, whether it succeeded and, for a failure, the reason. Entries are never changed or deleted.

A profile that has been deactivated cannot be claimed by any route, and a sign-up never takes one over, with ORCID or with its email. The attempt fails, and the profile stays as it is with no login attached to it. An administrator must reactivate it first. A profile that is already claimed also refuses a second claim.

## The routes

### Signing in with ORCID

If an unclaimed profile holds the ORCID iD that you sign in with, the portal links the two. The profile becomes your account, and the ORCID login is connected to it.

An ORCID iD is proof only for a profile that is still unclaimed. The identifier on a claimed profile is never treated as a credential, because an identifier can also be written by an administrator or an import, and it would not prove who is signing in. Someone whose ORCID iD matches a claimed profile is not signed in to it. They go through the ordinary sign-up flow, like anyone with no matching record.

The email address entered during an ORCID sign-up claims nothing, because only the iD is proof on this route. An address that any account already holds is treated as taken, whether that account is active or not. No account is created, and the owner of the address gets an email saying that an account already exists.

### Confirming an email address

The portal claims an unclaimed profile when the email address the profile holds is confirmed, and only while email verification is mandatory, which a production portal requires. On a development portal, where verification can be turned off, nothing is claimed, because an unconfirmed address proves nothing about who owns it.

Signing up with that address reaches this route. The sign-up becomes the profile instead of creating a second account, and the portal emails a code to the address. The profile stays unclaimed and gets no password until the code is entered, so nobody can sign in to it before then. Entering the code confirms the address, gives the profile the password chosen at sign-up and claims the profile, and the claim is written to the audit log. Until the code is entered the sign-up changes nothing a visitor to the profile sees: the names stored on the profile stay as they are, and a name the profile lacks is filled from the form. The person corrects their name at the name step after entering the code. Someone who does not hold the address never receives the code, so the sign-up gives them nothing. The email an ORCID sign-up asks for never takes a profile over: the address is treated as taken.

Only a profile that is active, unclaimed and has never been signed in to is taken over this way. For any other profile the portal treats the address as taken, as for any account, and a person in that position asks an administrator to merge the records, as described below.

### Saying which profiles are yours while setting up

The "Is this you?" step lists the profiles that may be yours: those that hold your ORCID iD, those that hold an email address you confirmed, and those whose name matches yours. A profile found by your ORCID iD or a confirmed email is proof enough, so choosing it joins it to your account at once with the merge service, and your account ends up holding its credits. The account is the record that survives, because it holds the login. A profile found only by name is not proof, because two people can share a name, so choosing it files a claim with your comment for a community manager to decide. A community manager never decides their own claim: another one does. Profiles you do not choose record nothing.

### Answering an invitation

Someone who credits a person by email can have the portal send that person an invitation. The email lists what the person was credited on, and its page offers three answers: set up an account, say it is not them, or ask not to be listed with a reason. Setting up an account opens the ordinary sign-up with the address already filled in and confirmed, because the invitation reached it. The sign-up becomes the profile and claims it without a second code. The other two answers go to a community manager. The invitation replaces the claim link that used to be issued from the administration.

### Merging into an existing account

Sometimes a person has already registered by the time anyone notices the imported profile, or the same researcher appears twice in the portal. An administrator who holds the right to change people merges the two records. They choose the record to discard and the one to keep. The kept record's account stays as it was, claimed or not and active or not, and the discarded record is deleted. A record that holds a portal role, or has a request to manage an organisation waiting, cannot be discarded until the role is taken away or the request decided.

A merge moves everything the discarded record held onto the kept one:

- Its credits on records. Where both people are credited on the same record, one credit remains, at the higher of the two levels, with the roles of both, and named in the citation when either was.
- Its external identifiers, unless the kept person already holds one of that type.
- Its affiliations. Where both belong to the same organization, one affiliation remains, with the higher membership.
- Its email addresses and its linked social accounts. The address the discarded record was credited under becomes an unconfirmed address of the kept one.
- Its permissions stored on objects other than projects, datasets, samples and measurements, which gain their rights from credits instead.
- Its profile text and image, when the kept profile has none.

Any active sessions of the discarded person are ended. A merge cannot be undone, which is why the choice of which record to keep matters.

Merging belongs to administrators because it destroys an identity. Rather than limiting it to superusers, FairDM ties it to the permission to change people, which the Portal Administrator and Community Manager roles hold. See [ADR 0021](../../adr/0021-claims-and-merges-belong-to-a-named-role.md).

To help an administrator find records that need merging, the administration page of an unclaimed person lists other people with a similar name. The list is only a pointer. Nothing is claimed or merged because two names look alike, since two people can share a name.

## Why a claim needs proof

Each route requires something only the real owner holds: the ORCID login, access to the email inbox, or a decision by an administrator who knows both records. None of them lets a visitor claim a profile on a guess. A profile found by name alone is never claimed, which is also why the portal matches people by identifier and not by name when it credits them.

Password reset is not a route. A reset would put a password on a profile on the strength of the address it holds, and an address on an unclaimed profile may be mistyped, so it is not proof of who the profile belongs to. The reset page answers for an invited profile as it does for an address it does not know, sends no mail, and refuses a reset link that was sent earlier. An account that already has a password resets it as usual, claimed or not, because a reset then gives it nothing new.

A deactivated profile refuses every route for a reason of the same kind. Deactivation is a decision about the account, and claiming would otherwise undo it as a side effect of signing in.

## Related pages

- [Profile claiming](../../framework/reference/people-and-accounts/profile-claiming.md) lists the functions and exceptions.
- [Claiming audit logs](../../administrators/reference/claiming-audit-log.md) describes the log an administrator reads.
- [How to merge two person records](../../administrators/how-to/merge-two-person-records.md) walks through a merge.
- [How to set up your profile](../set-up-your-profile.md) describes the "Is this you?" step.
- [How to claim your profile with ORCID](../account/claim-your-profile-with-orcid.md) is the user guide for the first route.
- [Settings](../../framework/reference/settings-and-deployment/settings.md) lists the settings that affect claiming.
