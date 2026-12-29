# Development accounts

FairDM's development commands create accounts with a published password, one for each portal role.

The sections below give each command's accounts with their addresses and roles, the environment rule that limits the commands to development, and the check that reports the accounts anywhere else. Each command refuses to run outside development because every account has the same published password, a choice that [ADR 0022](../../adr/0022-development-accounts-are-a-command-that-refuses.md) records. To sign in as each role, follow [Signing in as each role](../guides/developing-and-testing.md#signing-in-as-each-role).

Every account below uses the password `password`. Sign in at `/account-center/login/` with the address.

## The commands

| Command | Ships with | Accounts | For |
|---|---|---|---|
| `create_dev_accounts` | The `fairdm` package | Five at `example.com`, one for each portal role and one holding none | Seeing what each [portal role](../../framework/reference/portal-roles.md) can do |
| `seed_overviews` | The demo application only | Four at `example.com`: `regular.user`, `regular.user2`, `staff.user` and `super.user` | Opening the overview pages as a team member, as a new team, as a staff member and as an administrator |
| `seed_contributors` | The demo application only | `regular.user`, `staff.user` and `super.user`, and the Data Curator account of `create_dev_accounts` | Opening a record's Contributors tab in every state it has, and stepping in on a record as a data curator |
| `seed_profiles` | The demo application only | Five more at `example.com` around the organization `regular.user` owns | Opening and saving an organization's editing page as each kind of person around it |

`seed_record_search` also needs the development environment, but it creates records and no accounts. All four seed commands ship with the demo application only, as [Management commands](management-commands.md#demo-project-commands) shows.

Run a command with `docker compose exec -e DJANGO_ENV=development django python manage.py <command>`.

## create_dev_accounts

```bash
docker compose exec -e DJANGO_ENV=development django python manage.py create_dev_accounts
```

| First name | Last name | Email | Role |
|---|---|---|---|
| Portal | Administrator | `portal.administrator@example.com` | Portal Administrator |
| Data | Curator | `data.curator@example.com` | Data Curator |
| Community | Manager | `community.manager@example.com` | Community Manager |
| Portal | Developer | `portal.developer@example.com` | Developer |
| Regular | User | `regular.user@example.com` | None |

Each account is active and claimed, and its email address is confirmed, so there is no verification link to follow. The command is idempotent:

- An address that does not exist is created.
- An address that exists with the same first and last name is left unchanged. The role is added to it and its address is confirmed again.
- An address that belongs to a person with a different name stops the command with a `CommandError`, and the command creates nothing.

`regular.user@example.com` is also the account the seed commands sign in through. Whichever command runs first creates it, and the others leave it as it is.

The accounts are declared in `fairdm.management.commands.create_dev_accounts` as {py:data}`~fairdm.management.commands.create_dev_accounts.DEV_ACCOUNTS`, with the password in {py:data}`~fairdm.management.commands.create_dev_accounts.DEV_ACCOUNT_PASSWORD` and the addresses in {py:data}`~fairdm.management.commands.create_dev_accounts.DEV_ACCOUNT_EMAILS`.

## seed_overviews

```bash
docker compose exec -e DJANGO_ENV=development django python manage.py seed_overviews
```

| Email | Rights |
|---|---|
| `regular.user@example.com` | None beyond its team. Listed at the manage level on the showcase project |
| `regular.user2@example.com` | None beyond its team. Listed at the manage level on an empty project and its one dataset, so a new team's first visit can be judged |
| `staff.user@example.com` | A staff account. Listed at the manage level on the seeded projects and datasets that have a team |
| `super.user@example.com` | A superuser |

The command creates an account only when its address is missing. An existing account keeps its password, names and rights. Running the command again replaces only the projects and datasets it created before, which are the ones that carry a seeded name and were created by `super.user`.

## seed_profiles

```bash
docker compose exec -e DJANGO_ENV=development django python manage.py seed_profiles
```

The command adds five accounts, each with the password `password`, around the organization `regular.user` owns:

| Email | Holds for that organization |
|---|---|
| `admin.user@example.com` | A current administrator affiliation. May open and save the editing page |
| `member.user@example.com` | A current ordinary member affiliation. Is refused the editing page |
| `former-admin.user@example.com` | An administrator affiliation that has ended. Is refused the editing page |
| `community-manager.user@example.com` | The Community Manager role. May open and save the editing page of any organization and of any person who is not a superuser or the holder of a shipped role |
| `data-curator.user@example.com` | The Data Curator role. Is refused the editing page of every profile it does not own |

The command runs `seed_overviews` first when the showcase project is missing. Running it again replaces what it created.

## seed_contributors

```bash
docker compose exec -e DJANGO_ENV=development django python manage.py seed_contributors --keep-records
```

The command loads a project, datasets, a sample and a measurement that reach every state a record's Contributors tab answers for. It signs them in through `regular.user`, `staff.user` and `super.user`. It prints the address of each record's tab.

One dataset is private, belongs to no project, and has no manager who can sign in. The person managing it has no account. The command creates `data.curator@example.com` when it is missing, with the Data Curator role and the password `password`, and does not list it on the dataset. It creates only that account of the five in `create_dev_accounts`.

| Option | What it does |
|---|---|
| `--keep-records` | Adds what the command needs to the records an earlier run made, without replacing them, so their addresses stay the same. Running it again changes nothing |

## Environment rule

Every command above runs only in an environment for which FairDM ships a non-production override. The set is {py:data}`fairdm.conf.environment.NON_PRODUCTION_ENVIRONMENTS`, which holds `development`. The environment is the value of the `DJANGO_ENV` setting, and it defaults to `production`. [`fairdm.setup()` resolves it](configuration.md#the-resolved-environment) before any layer applies.

On any other environment, including a misspelled one and the empty string, the command raises a `CommandError` and creates nothing.

:::{admonition} The password is published
:class: warning

These accounts share a password that is published in this documentation. The refusal above and the check below are their whole safety. Do not create them on a portal that holds real data.
:::

## fairdm.E501

`fairdm.E501` is a deployment check, tagged `deploy` and `web_start`, so `check --deploy` runs it and the container image runs it once when the `web` service starts. It runs when the environment is not in `NON_PRODUCTION_ENVIRONMENTS`. It reports an error that names every address it finds among:

- the five addresses of `create_dev_accounts`
- `regular.user`, `staff.user` and `super.user` of `seed_overviews`
- the five addresses of `seed_profiles`

It guards against a database copied down from production, a dump restored the wrong way round, and an environment variable changed under a database that already holds these accounts. A portal outside development that holds one of the addresses refuses to start:

```text
?: (fairdm.E501) Development account(s) present on a portal outside development: data.curator@example.com.
    HINT: These accounts share a password published in the documentation. Remove them, or confirm
    this portal really is in development.
```

The [configuration checks](../../administrators/reference/configuration-checks.md) list it with the other checks a production portal runs.
