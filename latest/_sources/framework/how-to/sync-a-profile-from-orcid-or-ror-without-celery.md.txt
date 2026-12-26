# Sync a profile from ORCID or ROR without Celery

A sync copies a person's ORCID record or an organization's ROR record onto the profile, and a Celery worker normally does it in the background. A portal with no worker, or a profile that needs refreshing at once, runs the sync by hand.

You run one in a shell. It builds on [Accounts and profiles](../guides/accounts-and-profiles.md), which explains what a profile keeps of a registry's record and when a sync is queued. The registries are the ones the portal asks when a manager adds a contributor, in [the lookup](../../administrators/explanation/how-the-orcid-and-ror-lookup-works.md) administrators know.

## Before you start

- The shell must run in the portal's environment, and the server must reach `pub.orcid.org` or `api.ror.org` over HTTPS.
- The profile must already hold the identifier. The task reads it from the profile's ORCID or ROR identifier.

A development portal with `REDIS_URL` unset runs tasks in the web process already, so a saved identifier syncs there without a worker and you don't need this how-to.

## Run the sync

1. Open a Django shell:

   ```bash
   docker compose exec django python manage.py shell
   ```

2. Find the identifier and call the sync task as an ordinary function:

   ```pycon
   >>> from fairdm.contrib.contributors.models import ContributorIdentifier
   >>> from fairdm.contrib.contributors.tasks import sync_contributor_identifier
   >>> from fairdm.core.vocabularies import ORCID
   >>> identifier = ContributorIdentifier.objects.get(
   ...     type_id=ORCID, value="0000-0002-1825-0097"
   ... )
   >>> sync_contributor_identifier(identifier.pk)
   True
   ```

   The call returns `True` when the sync succeeded, and `False` when the registry has no such record or answered in a form the task can't read. A network error raises `requests.RequestException`.

3. Check the profile:

   ```pycon
   >>> profile = identifier.related.get_real_instance()
   >>> profile.last_synced, profile.sync_status, profile.sync_error
   (datetime.date(2026, 12, 25), 'succeeded', '')
   ```

## Sync an organization

1. Look up the ROR identifier the same way, and call the task on it:

   ```pycon
   >>> from fairdm.contrib.contributors.models import ContributorIdentifier
   >>> from fairdm.contrib.contributors.tasks import sync_contributor_identifier
   >>> from fairdm.core.vocabularies import ROR
   >>> identifier = ContributorIdentifier.objects.get(type_id=ROR, value="04aj4c181")
   >>> sync_contributor_identifier(identifier.pk)
   True
   ```

2. Check the organization's place. It takes its city, country and point from the record's first place, as the map on its page reads them:

   ```pycon
   >>> organization = identifier.related.get_real_instance()
   >>> organization.city, organization.lat, organization.lon
   ('Karlsruhe', 49.0094, 8.4115)
   ```

## Rewrite the whole profile

1. Call the transform to overwrite the profile with the registry's record instead. `force=True` fetches even when the profile was synced today:

   ```pycon
   >>> from fairdm.contrib.contributors.utils.transforms import (
   ...     ORCIDTransform,
   ...     RORTransform,
   ... )
   >>> person, created = ORCIDTransform.update_or_create(
   ...     "0000-0002-1825-0097", force=True
   ... )
   >>> organization, created = RORTransform.update_or_create("04aj4c181", force=True)
   ```

:::{admonition} A rewrite loses the portal's corrections
:class: warning

The transform replaces a person's display name, first and last names and biography with ORCID's values, and a blank value in ORCID blanks the portal's biography. For an organization it replaces the name and the alternative names and sets the location. If no profile holds the identifier, the call creates one.
:::

## The result

After a sync, the profile's `synced_data` holds the registry's record, `last_synced` is today's date and `sync_status` is `succeeded`. A blank name is filled from the record, and nothing else on the profile changes. A sync that failed leaves the record and the date as they were, sets `sync_status` to `failed` and says why in `sync_error`, such as `ORCID has no record 0000-0002-1825-0097.`

If a sync doesn't update a profile and you don't know why, work through [Fix an ORCID or ROR sync that does not update](../../administrators/how-to/fix-an-orcid-or-ror-sync-that-does-not-update.md).
