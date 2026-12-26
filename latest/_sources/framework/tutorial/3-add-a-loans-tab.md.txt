# 3. Add a Loans tab

A plugin is a Django view that FairDM hangs from a record, and it gives the record a tab.

This part adds the **Loans** tab to every sample, for the sample's team. It ends with the tab open on a sample's page. It builds on the `Loan` model [written in part 2](2-add-a-loan-model.md).

## Who counts as the team

The tab is for the people on the sample's team, so the addon needs a rule that says who they are. Create `loans/access.py`:

```{literalinclude} ../example/loans/access.py
:language: python
:caption: loans/access.py
```

`on_the_team` passes anyone who holds the view level on the sample, or on the dataset or project above it. The other two rules are for the next parts, and a person holds a level on a record through the credits that [decide who may do what](../guides/permissions.md).

## Write the tab

Create `loans/plugins.py`. FairDM imports the `plugins` module of every installed app when the portal starts, so this file is all the registration there is.

```{literalinclude} ../example/loans/plugins.py
:language: python
:caption: loans/plugins.py
:lines: 2-3, 5-11, 13, 15-24, 27, 29-
```

`@plugins.register(Sample, ...)` puts the tab on every sample, whatever its type, so the sediment samples get it. `Loans` combines FairDM's `Plugin` with its `FairDMListView`, which draws the title, the list, the pager and the message for an empty list from the settings you gave it. `check` hands the team rule to the plugin, so the tab is drawn for the team only. The [Plugins guide](../guides/plugins.md) covers what else a plugin can set, and the [Views guide](../guides/views.md) what a list view can.

## Draw one loan

A list view draws each item with a template named after the model, `<app_label>/<model_name>_list_item.html`, so `Loans` needs no setting to find this one. Create `loans/templates/loans/loan_list_item.html`:

```{literalinclude} ../example/loans/templates/loans/loan_list_item.html
:language: django
:caption: loans/templates/loans/loan_list_item.html
:lines: 1-7, 14-
```

The template is built from components FairDM's own pages use: a card, the borrower's name with their avatar, and a badge for the request's status. The [templates and components guide](../guides/templates-and-components.md) describes where they come from.

## Open the tab

1. Sign in at <http://localhost:8000/account-center/login/> as `data.curator@example.com`, with the password `password`. A Data Curator is on the team of every sample.
2. Open <http://localhost:8000/collections/samples/sedimentsample/> and select a sample.

The sample's page has a **Loans** tab, after **Contributors** and **Measurements**. Select it. The page is headed **Loans** and says **Nobody has asked to borrow this sample**. Its address is `/samples/<uuid>/loans/`, with the sample's own identifier.

Someone who is not on the team, such as `regular.user@example.com`, sees no tab. The list stays empty until the next part lets everyone signed in [ask for a loan](4-let-people-ask-for-a-loan.md).
