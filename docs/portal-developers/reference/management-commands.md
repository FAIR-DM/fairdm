# Management commands

FairDM adds management commands for backups, permissions, licences, vocabularies, development data and settings.

The sections below give each `manage.py` command FairDM adds to a portal, with the arguments it takes, what it does and when it refuses to run. Commands from Django and other packages are not among them. The accounts that the account commands create are in [Development accounts](development-accounts.md).

FairDM adds nine commands to every portal. The demo project in the FairDM repository adds four more, which a portal does not have.

| Command | Does |
|---|---|
| [`backup`](#backup) | Backs up the database and the media now |
| [`cleanup_permissions`](#cleanup_permissions) | Deletes permission rows that no model declares |
| [`create_dev_accounts`](#create_dev_accounts) | Creates one development account for each portal role and one holding none |
| [`generate_fake_data`](#generate_fake_data) | Fills a development database with projects, datasets, samples and measurements |
| [`migrate_locked`](#migrate_locked) | Runs `migrate` under a database lock |
| [`seed_licenses`](#seed_licenses) | Creates the recommended licences |
| [`show_config`](#show_config) | Reports where the portal's settings came from |
| [`upgrade_vocabularies`](#upgrade_vocabularies) | Converts a database that stored terms with django-research-vocabs |

## FairDM commands

The nine commands below ship in the `fairdm` package, so every portal has them.

### backup

```bash
docker compose exec django python manage.py backup
docker compose exec django python manage.py backup --database-only
docker compose exec django python manage.py backup --media-only
```

Writes the backups the scheduled tasks write, in the foreground, to the `dbbackup` storage in [`STORAGES`](settings.md#storages). With no option it writes one database backup and one media archive. `--database-only` writes the database backup alone, and `--media-only` writes the media archive alone. The two options exclude each other.

After each backup it removes the oldest of that kind beyond [`BACKUP_KEEP`](settings.md#backup_keep). Database backups and media archives are counted separately. A failed backup ends the command with an error and leaves the existing backups in place.

The command needs `pg_dump` for the database backup. The [container images](container-images.md) carry it, so the command runs in a running container, as [Back up a portal](../how-to/back-up-a-portal.md) does.

### cleanup_permissions

```bash
docker compose exec django python manage.py cleanup_permissions
docker compose exec django python manage.py cleanup_permissions --dry-run
```

Scans every installed model for the permissions it declares, in `default_permissions` and `Meta.permissions`. A proxy model counts under its own content type, and the permissions django-adminactions creates for each model count as declared. Prints the stale permission rows it finds, deletes them, and prints how many it deleted.

`--dry-run` prints the stale permission rows and deletes nothing. Looking up a model's permissions can still create a content type the database lacks, so a dry run is not read-only. Run it first on a portal with data you care about.

:::{admonition} Deleting a permission takes it from everyone
:class: warning

Deleting a permission also removes it from every group and person that held it. Read the list the command prints before you run it on a portal with data you care about.
:::

### create_dev_accounts

```bash
docker compose exec django python manage.py create_dev_accounts
```

Takes no arguments. Creates five accounts: one for each of the four portal roles and one that holds none. Each account is active and its email address is already confirmed.

- It refuses and creates nothing when the resolved environment is not `development`. The accounts share a published password, so the refusal is their safety.
- It runs in one transaction, so a refusal part-way leaves nothing behind.
- Running it again creates no duplicates. An account that already exists with the same name is left unchanged, and its role and confirmed email are applied again.
- An address that already belongs to a person with a different name is refused with an error. The command does not take that account over.

The check `fairdm.E501` reports these accounts on a portal that is not in development. It is one of the [configuration checks](../../administrators/reference/configuration-checks.md) a production portal runs when its web service starts. [Development accounts](development-accounts.md) lists the accounts with their roles and password, and [Signing in as each role](../guides/developing-and-testing.md#signing-in-as-each-role) signs in as each one.

### generate_fake_data

```bash
docker compose exec django python manage.py generate_fake_data --projects 5 --min-datasets 3
```

Fills the database with a hierarchy of fake records: people, organizations, projects, datasets, samples and measurements, with descriptions and dates on each record. Projects and datasets also carry credits. The projects and datasets it makes are private.

| Option | Type | Default | Sets |
|---|---|---|---|
| `--projects` | integer | 3 | The number of projects |
| `--min-datasets` | integer | 2 | The fewest datasets in a project |
| `--max-datasets` | integer | 4 | The most datasets in a project |
| `--min-samples` | integer | 5 | The fewest samples in a dataset |
| `--max-samples` | integer | 15 | The most samples in a dataset |
| `--min-measurements` | integer | 10 | The fewest measurements in a dataset |
| `--max-measurements` | integer | 30 | The most measurements in a dataset |
| `--people` | integer | 12 | The number of people created |
| `--organizations` | integer | 5 | The number of organizations created |
| `--clear` | flag | off | Deletes existing records first |

- It builds samples and measurements with the factories named in the `FAIRDM_FACTORIES` setting, which maps a model label to a factory's dotted path. It chooses among them at random. [A factory for each type](../guides/developing-and-testing.md#a-factory-for-each-type) writes one, and [`FAIRDM_FACTORIES`](settings.md#fairdm_factories) describes the setting.
- When no sample factory is listed, it creates no samples. When no measurement factory is listed, it creates no measurements. It never falls back to the base `Sample` or `Measurement`, which cannot be created.
- A measurement is made on one of the samples created for its dataset.
- Each project is owned by one of its credited organizations when it has one.
- It runs only in development. On any other environment, including a misspelled one and the empty string, it raises a `CommandError` and creates and deletes nothing. The rule is the one the development accounts follow, which [Environment rule](development-accounts.md#environment-rule) gives.

```{admonition} Clearing deletes real people too
:class: warning

`--clear` deletes every measurement, sample, dataset, project, credit, person and organization in the database, including real people and your own account. Never use it on a development database copied from a portal that holds real data.
```

### fairdm_start_checks

```bash
docker compose exec django python manage.py fairdm_start_checks
```

Takes no arguments. Runs the checks that read the database or run `gpg` (`fairdm.E500`, `fairdm.E501` and `fairdm.E701`) and stops with one error naming every one that fails. It ignores `SILENCED_SYSTEM_CHECKS`, and does nothing when `DJANGO_ENV` is `development`. The container image's `web` command runs it after `migrate_locked`. A container started with another command, or a portal that does not use the image, runs it before it serves. See [Container images](container-images.md#start-sequence).

### migrate_locked

```bash
docker compose exec django python manage.py migrate_locked
```

Takes no arguments. It takes a PostgreSQL advisory lock on the default database, runs `migrate` without prompting, and releases the lock when `migrate` ends, whether it succeeded or not. A second `migrate_locked` that starts meanwhile waits for the lock, then finds no migration left to apply.

The lock belongs to one database session, so the command needs a direct connection to PostgreSQL. Behind a connection pooler in transaction mode, such as PgBouncer, each statement can reach another session and the lock holds nothing, so point `DATABASE_URL` at the database itself for this command.

If the lock cannot be released after a failed `migrate`, the command logs a warning and the migration error is the one you see.

The container image's `web` command runs it in place of `migrate --noinput`, so several web containers that start together do not run the same migrations at once. See [Container images](container-images.md#start-sequence).

### seed_licenses

```bash
docker compose exec django python manage.py seed_licenses
```

Takes no arguments. Creates the three licences FairDM recommends if they do not exist: `CC0 1.0`, `CC BY 4.0` and `CC BY-SA 4.0`. It reads their text and canonical addresses from the fixture that `django-content-license` ships. It does not create the no-derivatives and non-commercial variants that fixture also holds. A portal that wants one adds it itself.

- It is safe to run again. A licence is matched by name, and one that already exists is left unchanged, even if you edited it.
- When it cannot read the fixture, it prints a warning on standard error, creates nothing and exits normally.
- Run it on every deployment, beside `sync_vocabularies`, so an existing portal gets the licences on its next one. A portal does that with a [start step](container-images.md#start-sequence).

### show_config

```bash
docker compose exec django python manage.py show_config
docker compose exec django python manage.py show_config DEBUG
```

Takes one optional argument, the name of a setting.

- With no argument it lists every layer `fairdm.setup()` considered, in the order they were applied, each marked `found` or `absent`.
- With a name it prints the setting's value and the layer that produced it, as `NAME = value (layer)`. A setting the portal's settings module changed after `setup()` returned is reported as `portal settings module`, and one nothing produced as `unattributed`.
- The value passes through Django's setting cleanser first, so a secret such as a key or password is masked.

The layers are the ones [Settings](../guides/settings.md) explains.

### upgrade_vocabularies

```bash
docker compose exec django python manage.py upgrade_vocabularies
docker compose exec django python manage.py upgrade_vocabularies --database=archive
```

Takes `--database`, the alias of the database to convert, `default` unless given. It converts a database that stored terms with django-research-vocabs, which FairDM used before it stored them by their vocabulary addresses, and is run once, before `migrate`. It skips a model whose table does not exist yet, because `migrate` creates that table with the new schema.

- A database that holds nothing from django-research-vocabs is reported and left unchanged, so a new portal never needs it.
- When the tables of django-controlled-vocabularies are missing, it creates them and stops, so that `sync_vocabularies` can load the vocabularies before it runs again.
- It stops, and changes no stored term, while any of FairDM's five vocabularies is not loaded.
- It matches each stored type name and sample status to the concept of its field's vocabulary whose `skos:notation` is that name. It matches a keyword or role from one of FairDM's own vocabularies by notation in the same way, and one from any other vocabulary by the address django-research-vocabs held for it.
- It matches every value before it writes anything. If any value has no match, it lists every one with its field and how many rows hold it, and changes nothing.
- Otherwise it stores every term by its address in one transaction, moves the keywords and roles into tables that point at the loaded concepts, drops the tables of django-research-vocabs and removes its migration records.

## Demo project commands

The commands below belong to the demo project in the FairDM repository, in `demo/management/commands/`. A portal built on FairDM does not have them. They load development data for the demo's screens.

All five refuse to run, and create nothing, when the resolved environment is not `development`. They sign in through accounts whose password is published, which is why.

| Command | Argument | Does |
|---|---|---|
| `seed_overviews` | None | Seeds a project, datasets, samples and measurements that reach every state of the four record overview pages. Signs them in through `regular.user`, `staff.user` and `super.user` at `example.com` |
| `seed_profiles` | None | Seeds the person and organization pages and an organization's Members tab in every state they answer for, and five more accounts around the organization `regular.user` owns. Runs `seed_overviews` first when its records are missing |
| `seed_contributors` | `--keep-records` | Seeds every state of a record's Contributors tab on a project, a dataset, a sample and a measurement |
| `seed_organization_management` | None | Seeds an organization `regular.user` owns, with a person waiting to be listed as a member, a person waiting to manage it, an administrator, a member and a group within it. Seeds an organization with a registry identifier and domains and no manager, where `regular.user` has a verified address at its domain, one with managers, one with no managers and no domains, and a waiting and a declined request by `regular.user` The class is `OrganizationManagementSeed` in `demo.seed.organization_management`. Run `sync_vocabularies` first on a new database, because the seed reads the registry identifier type. |
| `seed_review_requests` | None | Seeds the "Requests to review" page: two claims by name, one where the claimant has a verified address at the domain of an organization the profile is credited at and one where they have none, a request to manage an organization nobody manages, and two answers to an invitation, one asking not to be listed and one saying it isn't them. Signs in through `community-manager.user` at `example.com`. The class is `ReviewRequestsSeed` in `demo.seed.review_requests` |
| `seed_record_lists` | None | Seeds a dataset with several sample and measurement types, one that is public but not published, a private one and an empty one, a measurement on another dataset's sample, a project that owns them all, a private project, a sample measured by several methods in its own dataset, a partner dataset, an unpublished one and a private one, and credits on a project, a dataset, a sample and a measurement for `regular.user` |
| `seed_record_search` | `--large` | Seeds the records the record search fields are tried against. `--large` adds a public dataset of 100,000 samples |

- Running one again replaces only the records it created. `seed_record_search` adds only what is missing.
- `seed_contributors --keep-records` adds what a newer seed needs to the records an earlier run made, without replacing them, so their addresses stay the same.
- [Development accounts](development-accounts.md) lists the accounts these commands create and their rights.
