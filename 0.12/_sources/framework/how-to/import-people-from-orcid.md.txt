# Import people from ORCID

A portal can credit researchers who haven't signed up, by making a profile for each of their ORCID iDs. Imported data can then be attributed to people you know only by iD.

You write an import that reads a file of iDs and makes a profile for each. It builds on [Contributors and credit](../guides/contributors-and-credit.md), which explains the profiles a record can credit and how an unclaimed one is made. To import a spreadsheet of names and affiliations instead, use the **Import** button on the [Users list](../../administrators/guides/people-and-profiles.md#importing-a-spreadsheet).

The example is the sediment cores portal, which has a list of the researchers who cut its cores.

## Before you start

- The portal's server must reach `pub.orcid.org` over HTTPS.
- A background worker should be running. A new profile holds an ORCID identifier, and saving one queues a sync with ORCID that needs a worker. Without one, the profile keeps the name the import stored.

## Import the file

1. Save the iDs in a CSV file with one column named `orcid_id`. Each is the iD, or the address of the person's ORCID page:

   ```text
   orcid_id
   0000-0002-1825-0097
   0000-0003-1234-5678
   ```

2. Write the import. It asks ORCID for each person's public record, and `Orcid.profile` returns the person the portal already holds under that iD or makes an unclaimed one. A registry that can't be reached is reported and the file goes on:

   ```{literalinclude} ../example/cores/people.py
   :language: python
   :caption: cores/people.py
   ```

3. Open a Django shell in the portal's environment and run it on the file:

   ```bash
   docker compose exec django python manage.py shell
   ```

   ```pycon
   >>> from cores.people import import_people
   >>> import_people("orcids.csv")
   [('0000-0002-1825-0097', 'created'), ('0000-0003-1234-5678', 'kept')]
   ```

   An iD that ORCID doesn't know, or whose record has no public name, comes back as `'not found'`, and a registry that couldn't be asked as `'unavailable'`.

## The result

Each new person is an active profile with the name ORCID publishes, the iD as an ORCID identifier, no email address and an unusable password. That is a ghost: it can be credited on a record and nobody can sign in as it. Someone who later signs in with that iD claims the profile through a [profile claim](../../users/guides/your-profile.md).

A person the portal already holds under the iD is kept as it is, claimed or not, so running the file again changes nothing. The people appear in the people list in the administration interface, where the **Claimed Status** filter shows them as unclaimed.

The queued sync dates each profile and keeps ORCID's whole record on it. To fill in more than the name, [run a sync or rewrite the profile from ORCID](sync-a-profile-from-orcid-or-ror-without-celery.md#rewrite-the-whole-profile). To credit the new people on a record, use the [crediting service](../guides/contributors-and-credit.md#crediting-a-contributor).
