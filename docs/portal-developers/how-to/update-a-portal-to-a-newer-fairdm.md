# Update a portal to a newer FairDM

A portal moves to a newer FairDM together with the portal template of the same release, which brings the FairDM pin, the base image and the PostGIS tag in one change.

This guide updates the sediment portal, resolves conflicts with its own changes and deploys the result. It builds on the portal made in [Create your portal](../tutorial/1-create-your-portal.md) and on its production stack from the [deployment guide](../guides/deployment.md). The steps take the portal from its current release to `v0.12.0`. Read the release's changelog first, which says whether an existing portal needs to do anything.

## Update the repository

1. Take a backup of the production portal, on the server, so you can go back:

   ```bash
   docker compose exec django python manage.py backup
   ```

2. Commit every change, since Copier refuses to update a repository with uncommitted changes. Then update from the template of the new release, on a branch of its own:

   ```bash
   git switch --create update-fairdm
   uvx copier update --trust --vcs-ref v0.12.0
   ```

   Copier reads `.copier-answers.yml`, generates the portal again from the release it came from and from the new one, and applies the difference to your files. It asks no questions unless the new template asks a new one.

3. Resolve the conflicts. Where the template and you changed the same lines, Copier leaves conflict markers in the file:

   ```bash
   git grep --line-number '^<<<<<<< '
   ```

   Each conflict shows your lines between `<<<<<<< before updating` and `=======`, and the template's between `=======` and `>>>>>>> after updating`. Keep what both need and delete the three marker lines.

4. Lock the dependencies again, so `uv.lock` holds the new FairDM, then start the development stack and run the tests:

   ```bash
   uv lock
   docker compose up --detach
   docker compose exec django pytest
   ```

5. Commit the update, open a pull request and merge it once its checks pass. Merging to `main` publishes the new image.

The `sediments` app, its migrations and everything assigned after `fairdm.setup()` are yours, and the template changes them only where its own example did. A file you changed that the template didn't keeps your change. A file the new template no longer has is removed unless you changed it, and a file you deleted stays deleted.

## Deploy it

On the server, pull the new image, start it and run the steps an update needs. The `django` container migrates the database as it starts:

```bash
docker compose pull
docker compose up --detach
docker compose exec django python manage.py sync_vocabularies
docker compose exec django python manage.py seed_licenses
```

If the update changed `compose.production.yaml`, copy the new one to the server too, and compare the new `.env.example` with the server's `.env` for variables the release added. `.copier-answers.yml` now records the new release, so the next update starts from it.

:::{admonition} A new PostgreSQL version needs a restore
:class: warning

When the update moves the PostGIS tag to a new major version of PostgreSQL, the new image can't read the database files on the volume. Take a backup, start the new database empty and [restore the backup](restore-a-portal-from-a-backup.md) into it.
:::

:::{admonition} Don't merge Dependabot's bump on its own
:class: note

Dependabot opens a pull request when FairDM publishes a release. Run `copier update` on that branch, as above, rather than merging the bump alone, which would move FairDM without its image and database.
:::

## Update code that uses a removed or moved name

A release can remove or move a name that a portal imports. Search the portal's code for each name below and change it.

1. Find the old import path of the location code, then replace it. The modules `coverage`, `db`, `forms`, `managers` and `resources` moved, and nothing stays at the old path:

   ```bash
   git grep --line-number 'fairdm.utils.location'
   ```

   Replace `fairdm.utils.location` with `fairdm.location`, so `from fairdm.utils.location.forms import LocationField` becomes `from fairdm.location.forms import LocationField`. A portal that lists an app for the location code in `INSTALLED_APPS` lists `fairdm.location`.

2. Find the other removed names, which the release's changelog lists in full under **Removed**:

   ```bash
   git grep --line-number --extended-regexp 'fairdm\.utils\.permissions|fairdm\.utils import .*(OBJECT_PERMS|assign_all_model_perms|remove_all_model_perms)|fairdm\.core\.utils import .*(CORE_PERMISSIONS|UUID_RE_PATTERN|model_class_inheritance_to_fieldsets)|contributors\.utils import|get_direct_contributors|get_all_contributors|get_affiliated_organizations|PersonCreateView|PersonCreateForm|OrganizationProfileForm|OrganizationMember\b|ContributorFilter|has_perms|has_permission|edit_url|superuser_required|FixtureUploadForm|upload_fixture_view|DATE_PATTERNS|STATUS_PATTERNS|RELATION_TYPES|FieldInspector|MyFormatter|PolymorphicQuerySet|DatasetPublishConfirm|BaseSerializerMixin|LatitudeField|LongitudeField'
   ```

   Import the contributor transforms from `fairdm.contributors.utils.transforms` and `plugin_url` from `{% load plugin_tags %}`. Where a template used `{% has_permission %}` or `|has_perms`, ask the question in the view instead, or use `holds_level` from `plugin_tags`.

3. If the portal's own models or code ask `has_perm()` for `add_contributor`, `modify_contributor`, `modify_metadata`, `can_publish`, `change_project_metadata`, `change_project_settings`, `change_dataset_metadata` or `change_dataset_settings`, ask for a level on the record instead. These permissions no longer exist, and a person's rights on a record come from their contribution level. `dataset.import_data` stays.

4. Apply the migrations. Each of `project`, `dataset`, `sample` and `measurement` has one that changes its model options:

   ```bash
   docker compose exec django python manage.py migrate
   ```

   The permission rows the removed permissions leave in the database do nothing. List them, then delete them:

   ```bash
   docker compose exec django python manage.py cleanup_permissions --dry-run
   docker compose exec django python manage.py cleanup_permissions
   ```

5. If the portal's administrators load fixtures at `/admin/upload-fixture/`, tell them that a production portal now refuses it with a 403 page. Load a fixture on the server instead:

   ```bash
   docker compose exec django python manage.py loaddata fixture.json
   ```

## The result

The sediment portal runs FairDM `v0.12.0` on the new image. `.copier-answers.yml` records that release, the tests pass, and the portal serves its records as before, with any new migration applied. Your own changes are still in the files, and the next update starts from this release.
