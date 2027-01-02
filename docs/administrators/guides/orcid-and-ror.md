# ORCID and ROR

You need no account or key to let people on your portal look up researchers in ORCID and organizations in ROR. You need a server that can reach both registries, and a worker that keeps their records fresh.

ORCID gives researchers a lasting identifier, and ROR does the same for research organizations. A manager who credits Tomas Berg or the University of Bergen on a record searches the registries from its **Contributors** tab, so the person or organization arrives with its identifier, spelled as the registry spells it. Afterwards a background task fetches each identified profile's record and stores it, and does so again every week. When a sync has stopped updating, work through [Fix an ORCID or ROR sync](../how-to/fix-an-orcid-or-ror-sync.md).

## What your server needs

Your portal's server, not the visitor's browser, sends every request. It must reach these two addresses over HTTPS, so a firewall or proxy that limits outbound traffic has to let both through:

```text
pub.orcid.org
api.ror.org
```

The sync runs in the background, so you also need the worker, the Redis instance that carries its queue and the scheduler that runs beside the worker for the weekly refresh. Whoever deploys your portal runs all three. `check --deploy` reports `fairdm.E300` and `fairdm.E301` when the queue is not set up, as the [configuration checks](configuration-checks.md) describe. Signing in with ORCID is separate and needs your portal registered with ORCID, as [Accounts and signup](accounts-and-signup.md#signing-in-with-orcid) describes.

## When a registry is unavailable

A search shows at most ten matches, so a manager narrows it by typing more of the name. A registry that takes longer than five seconds to answer, fails or answers in a form your portal can't read is reported as unavailable. The tab for it then says that searching it is unavailable, and the manager can still pick someone your portal already holds or enter them by hand.

You change nothing and restart nothing. The search works again as soon as the registry answers. If managers report that a registry is always unavailable, check from your server that its address can be reached.

Your portal keeps each answer for five minutes, so a change made at the registry can take that long to show. Each person may search sixty times a minute. None of these values has a setting.

## What a match makes

A person added from ORCID gets the name and iD from their ORCID record and nothing else: no email address, no password and no account. That makes them a **Ghost**, as [Accounts and signup](accounts-and-signup.md#account-states) explains, and anyone who later signs in with that iD takes the profile over.

An organization added from ROR gets its name, other names and acronyms, city, country, location, links, ROR ID and the internet domains ROR lists for it. A person with an address at one of those domains can take control of its page when nobody manages it.

## The background sync

Saving an ORCID or ROR identifier on a profile, or changing its value, queues a sync. You see the outcome in three fields on the profile's page in the administration interface:

| Field | Shows |
|---|---|
| **Last synced** | The date of the last fetch that worked |
| **Sync status** | **Succeeded** or **Failed** for the last attempt, empty when none has been tried |
| **Sync error** | Why the last attempt failed |

On an organization's page you find them under **Synchronisation**, beside **Synced data**, the stored record. On a person's page they sit in the first section.

A sync stores the record, dates it and clears the error, and does little more. It fills in a person's name only when the name is blank and leaves their biography, links and alternative names alone. For an organization it also sets the city, country and location from the first place in its ROR record, unless its managers have corrected the place by hand (see below). Once an organization holds a stored record, you can no longer change its name, city and country here.

An organization with a ROR ID follows ROR for its place until a manager saves a changed city, country or map point on its editing page. From then on its syncs leave it alone, so the correction stays, and its page shows its managers a symbol saying the place no longer follows ROR. The managers choose **Sync with ROR** from the **Manage** menu to put ROR's place back and return the organization to the weekly refresh. Nobody else sees the symbol or the action.

A failed fetch leaves one of these errors in **Sync error**, with the registry's name in front:

| Sync error | What happened |
|---|---|
| ORCID has no record 0000-0002-1825-0097. | The registry does not know the identifier. The sync gives up |
| ORCID request failed: … | The request failed or timed out. The sync tries again up to three times, waiting longer each time |
| ORCID answered in a form not understood. | The answer could not be read. The sync gives up |
| ORCID asked for no requests for a while. | The registry refused because it was asked too often. The sync waits as long as the registry asks, then tries again |

Each worker runs at most ten syncs a minute, so a large batch takes a while, and each fetch has ten seconds to answer.

## The weekly refresh

The periodic task **Refresh profiles from ORCID and ROR** runs every Monday at 03:00 in your portal's time zone. Each run queues a sync for up to a hundred identified profiles that have never synced or last synced more than seven days ago, so a portal with more catches up over the following weeks. It skips an organization whose place its managers have corrected by hand.

As a superuser you open **Periodic Tasks**, then **Periodic tasks**, to reschedule it or switch it off by unticking **Enabled**. FairDM creates the task once and never changes it again, so a schedule you set stays. If you delete it, it comes back with the default schedule the next time the database is brought up to date.
