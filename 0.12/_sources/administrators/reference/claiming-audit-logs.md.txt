# Claiming audit logs

When you read an entry in the claiming audit log, this page tells you what its method and its failure reason mean. The log records every attempt to claim a profile and every merge of two people, and nobody can change or delete an entry.

You read the log as a superuser, under **Community**, then **Claiming audit logs**, with the newest entry first. You can filter it by method and by success. [Accounts and signup](../guides/accounts-and-signup.md) and [Duplicates and merging](../guides/duplicates-and-merging.md) explain how claims and merges happen.

## Who is named

Each entry names up to three people:

- **Source person** is the profile being claimed, or the person you merged away. It is empty once a merge has deleted that person, or when no profile was found.
- **Target person** is the person that resulted. It is empty when the attempt failed before anyone was linked.
- **Initiated by** is whoever joined, merged or decided. It is empty for a claim made by signing in with ORCID or by confirming an address.

```text
Timestamp          Method                 Source person     Target person     Initiated by  Success
3 Mar 2026, 10:12  Admin-Initiated Merge  -                 Ingrid Halvorsen  Kari Lund     yes
2 Mar 2026, 16:40  ORCID Social Login     Ingrid Halvorsen  Ingrid Halvorsen  -             yes
```

## Methods

| Method | Written when |
|---|---|
| ORCID Social Login | Someone signs in with an ORCID iD that an unclaimed profile holds |
| Email Verification | Someone confirms the email address of an unclaimed profile |
| Claim Token Link | Someone follows a signed claim link. No page of your portal issues one, so only entries made by your portal's own code carry it |
| Admin-Initiated Merge | You merge two people in the administration interface, or a Community Manager joins a profile on **Requests to review** |
| Admin Manual Activation | Never written by FairDM. Reserved for your portal's own code |

A merge is written only when it succeeds. A join that fails is written with its reason.

## Failure reasons

The list doesn't show the reason for a failed entry, and you can't open an entry. The reason is stored with it, and whoever deploys your portal can read it from the database.

| Reason | Cause |
|---|---|
| Person is already claimed. | The profile was claimed, or signed in to, before the attempt |
| Person is deactivated (is_active=False). | The profile is deactivated, and a deactivated profile is never claimed |
| Person no longer exists. | The profile was deleted before the join |
| Person's name is withheld. | The profile's name is withheld, and such a profile is never joined |
| Claim token has expired. | The claim link is older than the [`CLAIM_TOKEN_MAX_AGE`](../../portal-developers/reference/settings.md#claim_token_max_age) setting allows, which whoever deploys your portal changes |
| No Person found for this claim token. | The claim link names a person who no longer exists |
| This profile has already been claimed. | The claim link names a profile claimed before it was used |
