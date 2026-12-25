# Build your first addon

You can add a whole feature to a FairDM portal from a package of your own, and the portal needs one line of settings to take it. This tutorial builds that package.

The addon lets a portal lend its physical samples. A researcher asks to borrow a sample, the sample's team approves or declines, and the sample's page lists its loans. You build it in the sediment cores portal of the portal developer guides, and it is the example the framework guides share. Every file is given in full, and each part ends with something you can see.

## What you will build

By the end you have a `loans` addon that:

- is installed with one line in the portal's settings,
- adds a `Loan` model, with its own migration,
- puts a **Loans** tab on every sample, for the sample's team,
- lets anyone signed in ask to borrow a sample,
- lets the people who may edit the sample approve or decline each request.

## Before you start

You need the sediment cores portal running on your machine, with at least one sediment sample in it. [Create a portal from the portal template](../../portal-developers/how-to/create-a-portal-from-the-portal-template.md) generates it, and the [sample types guide](../../portal-developers/guides/sample-types.md) describes its sample type. Start it with `docker compose up --detach`, and create the development accounts, which the later parts sign in with:

```bash
docker compose exec django python manage.py create_dev_accounts
```

You write the addon in a folder named `loans`, beside the portal's `sediments` folder, so the portal can import it. Every command runs from the portal's folder.

## The five parts

1. [Set up the addon](1-set-up-the-addon.md), which ends with the portal reporting a layer of settings from your addon.
2. [Add a loan model](2-add-a-loan-model.md), which ends with its table in the database.
3. [Add a Loans tab](3-add-a-loans-tab.md), which ends with the tab on a sample's page.
4. [Let people ask for a loan](4-let-people-ask-for-a-loan.md), which ends with a request in the list.
5. [Let the team decide](5-let-the-team-decide.md), which ends with an approved loan.

```{toctree}
:hidden:

1-set-up-the-addon
2-add-a-loan-model
3-add-a-loans-tab
4-let-people-ask-for-a-loan
5-let-the-team-decide
```
