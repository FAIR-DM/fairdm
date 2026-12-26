# Fix an ORCID or ROR sync

When a profile's ORCID or ROR record stops updating, three fields on its page tell you how the last attempt went. Find what you see below, read the cause in one sentence, and apply the fix.

You'll find how the sync works, and what it changes, in [ORCID and ROR](../guides/orcid-and-ror.md). Open the profile first: a person under **Community**, then **Users**, where **Last synced**, **Sync status** and **Sync error** are in the first section, or an organization under **Community**, then **Organizations**, where they are under **Synchronisation**. For some fixes you need whoever runs the server, to read the worker's log or start a service.

## Sync status is empty

No sync has been tried, because the profile holds no ORCID or ROR identifier, or because the task was queued and no worker has taken it.

1. Check the profile holds the identifier. A person's identifiers are listed on their page, for a superuser, under **Identifiers**. An organization's page has no identifiers field, so an organization made by hand has no ROR ID until it is picked again from ROR on a record's **Contributors** tab.
2. When the identifier is there, ask whoever runs the server whether the background worker is running and can reach Redis. The [control room](../guides/control-room.md)'s **Celery** panel shows the workers. Run the checks too, which report `fairdm.E300` and `fairdm.E301` when the queue is not set up:

   ```bash
   docker compose exec django python manage.py check --deploy --tag deploy
   ```

3. Once the worker runs, queue the sync again. For an organization, tick it on the **Organizations** list and choose **Sync from ROR** in the **Action** menu. For a person, save the identifier again with its value corrected, which queues a sync. People have no list action for it.

## "has no record"

**Sync error** reads, for example, "ORCID has no record https://orcid.org/0000-0002-1825-0097." because the registry does not know the identifier as it is written. The sync gives up rather than asking again.

An ORCID value must be the iD alone, `0000-0002-1825-0097`, with no address in front of it, and the person's page refuses its next save with "Invalid ORCID format" while it is not. Correct the value under **Identifiers**, which queues a new sync. A ROR value may be the ID alone, `04aj4c181`, or its address, `https://ror.org/04aj4c181`. When the value is right, check it at the registry, because a record can be withdrawn or merged into another.

## "request failed"

**Sync error** begins "ORCID request failed:" or "ROR request failed:" because the portal's server could not reach the registry, or the registry did not answer within ten seconds.

The sync tries again up to three times, waiting longer each time, so a short outage clears itself. When it keeps failing, ask whoever runs the server to check it can reach `pub.orcid.org` and `api.ror.org` over HTTPS. A firewall or proxy that limits outbound traffic has to let both through.

## "asked for no requests"

**Sync error** reads "ORCID asked for no requests for a while." because the registry refused the portal for asking too often.

You don't need to do anything. The sync waits as long as the registry asks and tries again. A worker runs at most ten syncs a minute, so a large batch, such as after an import, takes a while to get through.

## Sync from ROR finds nothing

The **Organizations** list reads "No organizations with ROR identifiers found." because none of the organizations you ticked holds a ROR ID.

Pick the organization from ROR on a record's **Contributors** tab, which stores its ROR ID. When that makes a second organization, merge their members and credits by hand, since organizations have no merge action.

## Last synced stops changing

**Last synced** shows a date weeks old and **Sync status** reads **Succeeded**, because the weekly refresh is not running or has not reached the profile yet.

As a superuser, open **Periodic Tasks**, then **Periodic tasks**, and check that **Refresh profiles from ORCID and ROR** is **Enabled** and that its **Last Run Datetime** moves each week. When it does not move, the scheduler that runs beside the worker is not running, and whoever runs the server starts it. Each run refreshes at most a hundred profiles, so a portal with more catches up over several weeks.

## Registry changes not shown

The sync succeeded, but the person's name, biography or links still differ from their ORCID record, because the sync fills in a name only when it is blank and never touches the rest.

Correct the profile by hand, as [People and profiles](../guides/people-and-profiles.md#correcting-a-profile) describes, or ask the person to once they have claimed it. For an organization, the sync updates its city, country and location, and its name only when blank. Its name, city and country cannot be edited once it holds synced data, so a wrong name is corrected at ROR.
