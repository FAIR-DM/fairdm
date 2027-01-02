# Fix an ORCID or ROR sync

When a profile's ORCID or ROR record stops updating, three fields on its page tell you how the last attempt went. Find what you see below, read the cause and apply the fix.

Open a person under **Community**, then **Users**, where **Last synced**, **Sync status** and **Sync error** sit in the first section. For an organization, open **Community**, then **Organizations**, where the fields sit under **Synchronisation**. Some fixes need whoever runs your server, to read the worker's log or start a service. What a sync stores and when it runs is in [ORCID and ROR](../guides/orcid-and-ror.md).

## Sync status is empty

No sync has been tried, because the profile holds no ORCID or ROR identifier, or because the task was queued and no worker took it.

1. Check the profile holds the identifier. As a superuser you see a person's identifiers under **Identifiers** on their page. An organization's page has no identifiers field, so an organization made by hand has no ROR ID until someone picks it again from ROR on a record's **Contributors** tab.
2. When the identifier is there, ask whoever runs your server whether the background worker is running and can reach Redis. The **Celery** panel in the [control room](../guides/control-room.md) shows the workers. The checks report `fairdm.E300` and `fairdm.E301` when the queue is not set up:

   ```bash
   docker compose exec django python manage.py check --deploy --tag deploy
   ```

3. Once the worker runs, queue the sync again. For an organization, tick it on the **Organizations** list and choose **Sync from ROR** in the **Action** menu. A person has no list action, so you save their identifier again, which queues a sync.

## "has no record"

**Sync error** reads, for example, "ORCID has no record 0000-0002-1825-0097." because the registry does not know the identifier as it is written. The sync gives up rather than asking again.

An ORCID value must be the iD alone, `0000-0002-1825-0097`, with no address in front of it. While it is not, the person's page refuses your next save with "Invalid ORCID format". Correct the value under **Identifiers**, which queues a new sync. A ROR value can be the ID alone, `04aj4c181`, or its address, `https://ror.org/04aj4c181`. When the value is right, check it at the registry, because a record can be withdrawn or merged into another.

## "request failed"

**Sync error** begins "ORCID request failed:" or "ROR request failed:" because your server could not reach the registry, or the registry did not answer within ten seconds.

The sync tries again up to three times, so a short outage clears itself. When it keeps failing, ask whoever runs your server to check that it reaches `pub.orcid.org` and `api.ror.org` over HTTPS. A firewall or proxy that limits outbound traffic has to let both through.

## "asked for no requests"

**Sync error** reads "ORCID asked for no requests for a while." because the registry refused your portal for asking too often.

You do nothing. The sync waits as long as the registry asks and tries again. A worker runs at most ten syncs a minute, so a large batch, such as after an import, takes a while to get through.

## Sync from ROR finds nothing

The **Organizations** list reads "No organizations with ROR identifiers found." because none of the organizations you ticked holds a ROR ID.

Pick the organization from ROR on a record's **Contributors** tab, which stores its ROR ID. If that makes a second organization, you merge their members and credits by hand, because organizations have no merge action.

## Last synced stops changing

**Last synced** shows a date weeks old and **Sync status** reads **Succeeded**, because the weekly refresh is not running or has not reached the profile yet.

As a superuser, open **Periodic Tasks**, then **Periodic tasks**. Check that **Refresh profiles from ORCID and ROR** is **Enabled** and that its **Last Run Datetime** moves each week. When it does not move, the scheduler that runs beside the worker is not running, and whoever runs your server starts it. Each run refreshes at most a hundred profiles, so a portal with more catches up over several weeks.

## Registry changes not shown

The sync succeeded, but a person's name, biography or links still differ from their ORCID record, because a sync fills in a name only when it is blank and never touches the rest.

Correct the profile by hand, as [People and profiles](../guides/people-and-profiles.md#correcting-a-profile) describes, or ask the person to once they have claimed it. For an organization, the sync updates its city, country and location, and its name only when blank. Its name, city and country are read-only once it holds synced data, so you correct a wrong name at ROR.

If a city, country or point still differs from ROR's, its managers corrected the place by hand, and the sync leaves it alone from then on. They choose **Sync with ROR** from the **Manage** menu on the organization's page to take ROR's values back.
