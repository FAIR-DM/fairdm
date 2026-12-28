# 2. Add a loan model

A `Loan` is one request to borrow a sample, with the person who asked and where the request stands.

This part writes the model and creates its table. It ends with the migration applied to the portal's database. It builds on the addon [set up in part 1](1-set-up-the-addon.md).

## Write the model

Open `loans/models.py` and give it these lines:

```{literalinclude} ../example/loans/models.py
:language: python
:caption: loans/models.py
:start-at: from django.conf
```

The model is a plain Django model, with two links worth noticing. `sample` points at FairDM's `Sample`, the base of every sample type, so a loan can be made for a sediment sample or for any type a portal adds later. `borrower` points at `settings.AUTH_USER_MODEL`, which is FairDM's `Person`. Writing it as the setting keeps the addon working in a portal that swaps the user model.

Every field has a `verbose_name` and a `help_text`, as the fields of the portal's own sample type do.

## Create the table

Ask Django to describe the model in a migration:

```bash
docker compose exec django python manage.py makemigrations loans
```

```text
Migrations for 'loans':
  loans/migrations/0001_initial.py
    + Create model Loan
```

The command wrote `loans/migrations/0001_initial.py`. Apply it:

```bash
docker compose exec django python manage.py migrate
```

The output ends with a line for the new migration, `Applying loans.0001_initial... OK`.

The migration depends on a migration of FairDM's `sample` app, the one that held the latest `Sample` table when you ran the command. Commit the file with the addon, so a portal that installs the addon gets the same table.

## Check the table

Show the migrations of the addon:

```bash
docker compose exec django python manage.py showmigrations loans
```

```text
loans
 [X] 0001_initial
```

The `X` means the table exists. [Add a Loans tab](3-add-a-loans-tab.md) puts what it holds on a sample's page.
