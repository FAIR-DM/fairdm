# ORCID and ROR

Your portal looks people up in ORCID and organizations up in ROR, and keeps their records up to date for you. You need no account or key for it, only a server that can reach the two registries.

ORCID gives researchers a lasting identifier, and ROR does the same for research organizations. Your portal uses them in two ways. When a manager credits someone on a record, your portal searches the registries for them, so the person or organization is added with their identifier and spelled as they spell it themselves. Afterwards, a background task fetches each identified profile's record and stores it, and does so again every week. This guide explains both, what you need for them to work and what you look at when they do not. When a sync has stopped updating, work through the causes in [Fix an ORCID or ROR sync](../how-to/fix-an-orcid-or-ror-sync.md).

## What the server needs

Your portal's server, not the visitor's browser, sends every request. It needs to reach two addresses over HTTPS:

```text
pub.orcid.org
api.ror.org
```

If your portal sits behind a firewall or a proxy that limits outbound traffic, it must allow both. Nothing else is involved for the lookup and the sync. Signing in with ORCID is a separate thing, which needs your portal registered with ORCID, as [Accounts and signup](accounts-and-signup.md#signing-in-with-orcid) describes.

The sync runs as a background task, so it also needs your portal's background worker and the Redis instance that carries its queue. The weekly refresh needs the scheduler that runs beside the worker. Whoever deploys your portal runs all three, and `check --deploy` reports `fairdm.E300` and `fairdm.E301` when the queue is not set up, as the [configuration checks](configuration-checks.md) describe.

## Searching the registries

On a record's **Contributors** tab, a manager who adds a person or an organization can search the portal, ORCID or ROR. The search in ORCID or ROR works like this:

- **At most ten matches.** The page says when the registry holds more, and the manager narrows the search by typing more of the name. An iD, or the address of one, finds exactly one record.
- **Only what can be credited.** ORCID searches return people who have made their name public, and ROR searches return organizations ROR lists as active.
- **Five seconds to answer.** A registry that takes longer, fails or answers in a form the portal cannot read is reported as unavailable, and the page carries on.
- **Answers kept for five minutes.** A repeated search, or a record looked at a moment before, sends no second request in that time, so a change made at the registry can take five minutes to show. A failure is never kept, so the next search asks again.
- **Sixty searches a minute.** Each person may search the registries sixty times a minute, which keeps your portal's single address under the registries' own limits.

You can't change any of these values with a setting.

When a registry cannot be reached, the tab for it says that searching it is unavailable and offers nothing to choose. The other ways to add a contributor keep working: the manager can pick someone the portal already holds or enter them by hand. You don't need to switch anything off or restart, and the search works again as soon as the registry answers. If managers report that a registry is always unavailable, check from your portal's server that its address can be reached.

## What a match makes

A person added from ORCID gets the name and iD from their ORCID record, and nothing else: no email address, no password and no account. That makes them a **Ghost**, as [Accounts and signup](accounts-and-signup.md#account-states) explains. Anyone who later signs in with that iD takes the profile over.

An organization added from ROR gets its name, its other names and acronyms, its city, country and location, its links, its ROR ID and the internet domains ROR lists for it. A search by any of its names then finds it, and a person with an address at one of its domains can take control of its page when nobody manages it.

## The background sync

Saving an ORCID or ROR identifier on a profile, or changing its value, queues a sync. The worker fetches the profile's record from the registry and stores it. You see the outcome in three fields on the profile's page in the administration interface:

| Field | Shows |
|---|---|
| Last synced | The date of the last fetch that worked |
| Sync status | **Succeeded** or **Failed**, for the last attempt. Empty when no fetch has been tried |
| Sync error | Why the last attempt failed |

On an organization's page you find them under **Synchronisation**, beside **Synced data**, the stored record itself. On a person's page you find the three in its first section.

A sync does less than its name suggests. It stores the record, dates it and clears the error. It fills in a person's name only when the name is blank, and leaves their biography, links and alternative names alone. For an organization it also sets the city, country and location from the first place in its ROR record, and fills a blank name. Once an organization holds a stored record, you can no longer change its name, city and country in the administration interface.

A failed fetch records one of these errors, with the registry's name in front:

| Sync error | What happened |
|---|---|
| ORCID has no record 0000-0002-1825-0097. | The registry does not know the identifier. The sync gives up |
| ORCID request failed: … | The request failed or timed out. The sync tries again up to three times, waiting longer each time |
| ORCID answered in a form not understood. | The answer could not be read. The sync gives up |
| ORCID asked for no requests for a while. | The registry refused because it was asked too often. The sync waits as long as the registry asks, then tries again |

Each worker runs at most ten syncs a minute, so a large batch takes a while, and each fetch has ten seconds to answer.

## The weekly refresh

A periodic task named **Refresh profiles from ORCID and ROR** runs every Monday at 03:00. Each run queues a sync for up to a hundred identified profiles that have never synced or last synced more than seven days ago. If your portal has more than a hundred such profiles, it catches up over the following weeks.

As a superuser, you find the task under **Periodic Tasks**, then **Periodic tasks**, where you can reschedule it or switch it off by unticking **Enabled**. FairDM creates the task once and never changes it again, so a schedule you set stays. If you delete it, it is created again with the default schedule the next time the database is brought up to date.
