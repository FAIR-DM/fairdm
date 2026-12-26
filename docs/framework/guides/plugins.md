# Plugins

A plugin is a Django view that FairDM hangs from a record. It gets an address under the record, a tab in the record's navigation and the record itself, and it decides who may open it.

Every page a project, dataset, sample or measurement shows is a plugin, FairDM's own included. A sample's Overview, Contributors and Measurements tabs are plugins, and so are the pages that edit it. Adding a page to a record is therefore the same job FairDM does for itself, with no view of FairDM's to subclass and no URL configuration to change. This guide builds on the [tutorial](../tutorial/3-add-a-loans-tab.md) and takes the **Loans** tab of the loans addon, the example the framework guides share, further. The sample's team sees who has asked to borrow a sample, anyone signed in can ask, and the people who may edit the sample decide. Each request is a `Loan`, a model of the addon's own in `loans/models.py`:

```{literalinclude} ../example/loans/models.py
:language: python
:caption: loans/models.py
:start-at: from django.conf
:end-before: class Meta
```

## The Loans tab

The tab is a view combined with `Plugin`, and registered against the record type it belongs to:

```{literalinclude} ../example/loans/plugins.py
:language: python
:caption: loans/plugins.py
```

List `Plugin` first, so its permission check runs before the view's own `dispatch`. After it stands one of FairDM's base views, configured as it would be anywhere else. `Loans` is a [`FairDMListView`](../reference/base-views.md#fairdmlistview), so it already draws the page's title, the list, its pager and the message for an empty list. The tab sets the model, the title and that message, and writes no page template of its own. A list view can also be configured with a search, a sort and filters.

FairDM imports the `plugins` module of every installed app when the portal starts, so `loans/plugins.py` is all the registration there is. Registering against `Sample` puts the tab on every sample of every type, the sediment samples of the sediment cores portal included. FairDM serves the plugins of every model they are registered against. Its own five record types are served here:

| Record type | Address | URL namespace |
|---|---|---|
| `Project` | `/projects/<uuid>/` | `project` |
| `Dataset` | `/datasets/<uuid>/` | `dataset` |
| `Sample` | `/samples/<uuid>/` | `sample` |
| `Measurement` | `/measurements/<uuid>/` | `measurement` |
| `Contributor` | `/contributor/<uuid>/` | `contributor` |

A model of your own is served the same way, with no URL configuration to write: a plugin registered against `Station` is served at `/stations/<uuid>/<page>/`, beneath the model's plural name, in the `station` namespace. A model whose records are found by something other than `uuid` declares it with `registry.declare_addressing(Station, route="<str:code>", lookup={"code": "code"})`, which also takes a `prefix` when the plural name is not the address you want. A sample or measurement type has no address of its own and is served beneath `Sample` or `Measurement`, so register against that and narrow the plugin with `is_instance_of`. When the portal starts, `manage.py check` and `runserver` list where each plugin attached and name any registration that attached nowhere. To give `register` several record types, list each one: the Contributors tab is registered against all four core records with one decorator.

In the view, the record is `self.base_object`. It is fetched once for each request, as its own type, so on a sediment sample it is a `SedimentSample`. `get_queryset` narrows the list to the sample's own loans, and it has to: the view names `Loan`, so without it the list would read every loan of every sample. Each loan also carries `can_decide`, from the same `can_edit` rule the decision page applies, because the template that draws one loan is given the loan alone.

That template is the one thing the tab writes besides its view. A list view draws each item with `<app_label>/<model_name>_list_item.html`, so the view finds this one without a setting:

```{literalinclude} ../example/loans/templates/loans/loan_list_item.html
:language: django
:caption: loans/templates/loans/loan_list_item.html
```

The item writes no markup of its own. Every part of it is a component FairDM's own pages use:

- **`c-card`**, with its `c-card.body` and `c-card.footer` parts, holds one loan.
- **`c-contributor.item`** names the borrower with their avatar, linked to their page, and takes the purpose as its second line.
- **`c-badge`** shows where the request stands.
- **`c-button`** offers **Decide** at the end of the footer, to the people who may decide.

A page built from these components follows FairDM wherever they change, in layout, accessibility or theme. Markup written by hand stays as it was written. FairDM's own components, such as `c-contributor.item`, are listed with their attributes in the [components reference](../reference/components.md).

## Where the tab sits

The keywords given to `register` make the tab: `label` is its text, `icon` one of the portal's icon names and `order` its place. A sample's tabs are ordered by `order`, lowest first:

| Tab | Registered by | `order` |
|---|---|---|
| Overview | `fairdm.core.sample.plugins` | `0` |
| Contributors | `fairdm.contrib.contributors` | `150` |
| Measurements | `fairdm.contrib.collections` | `400` |
| Loans | `loans.plugins` | `500` |

A plugin registered with `menu=False` has no tab and keeps its address. The six pages that edit a record are registered that way, because they open from the Edit controls on the overview rather than from the tabs.

## Addresses and names

A plugin is served at the record's address followed by its own segment, and named after its class. `Loans` is served at `/samples/<uuid>/loans/` and named `sample:loans`. The `reverse` in `fairdm.plugins` builds the address from the record, whatever its type:

```pycon
>>> from fairdm.plugins import reverse
>>> reverse(sample, "loans")
'/samples/0b8f1c2e-…/loans/'
```

Set `name` to choose the name, and `url_path` to choose the segment. A `url_path` of `None` mounts the plugin at the record's own address, with no segment, as the overview is. In a template, `{% plugin_url %}` from the `plugin_tags` library builds the address for the record the page belongs to, as the template above does for the decision page.

## Who may open it

One function, {py:func}`~fairdm.contrib.plugins.access.can_open`, decides both whether the tab is drawn and whether the page opens. A tab is never shown for a page its reader would be refused, and a page that is not shown can't be reached by typing its address. `can_open` asks three things, in order:

1. **Can they see the record?** Anyone who may not see a project, dataset, sample or measurement is answered 404, whatever the plugin says. A plugin's rule can only narrow who gets in. This is [ADR 0055](../../adr/0055-no-page-opens-a-record-its-reader-may-not-see.md), and it holds for a plugin that states no rule at all.
2. **Does the plugin's `check` pass?** A function of the request and the record that returns a bool.
3. **Do they hold its `permission`?** A permission name, or a list of them that must all be held.

The addon keeps its rules together, one function for each, so each page names the rule it applies:

```{literalinclude} ../example/loans/access.py
:language: python
:caption: loans/access.py
```

The Loans tab is for the sample's team, so its `check` is `on_the_team`. `holds_level` asks the permission the record's own pages are opened with, so a level held on the sample's dataset or project counts, and so does a portal role that grants it. A visitor holds no level, on a public sample as on a private one, because the question is who is on the team rather than who may read the sample.

Someone the rule refuses gets no tab. If they type the address, a visitor is sent to sign in and a signed-in person is refused with 403. A person who may not see the sample gets the 404 from the first step instead.

:::{admonition} A check is a plain function
:class: warning

Write `check` as a function wrapped in `staticmethod`, as `Loans` does, or as a bool. A `classmethod` is truthy but can't be called, so it would let everyone in. Registration refuses one, and the portal doesn't start.
:::

A `permission` suits a rule that is already a Django permission. On a record it counts when the person holds it on that record, and a model-wide grant counts only when it comes from one of FairDM's portal roles. To narrow a plugin to one sample or measurement type, the check {py:func}`~fairdm.contrib.plugins.access.is_instance_of` passes only records of the types you give it.

## Pages under one tab

A tab often leads to more than one page. The Loans tab has a page to ask for a loan and one to decide on a request, and they belong to it through `extra_views`. Each is a plugin of its own, with a segment under the tab's:

```{literalinclude} ../example/loans/pages.py
:language: python
:caption: loans/pages.py
```

FairDM's create and update views draw the form themselves, so the addon has no template for either. `LoanRequest` fills in the sample and the borrower from the page rather than the form, so nobody can ask for a loan of another sample, or in another person's name.

A converter in `url_path`, such as `<int:pk>`, is how a page names something other than the record. `LoanDecision` names a loan, and narrows `get_queryset` to the sample's own loans as `Loans` does, so the address of another sample's loan answers 404.

The pages have no tabs of their own. Their addresses and names follow the tab's, with the page's name added:

| Page | Address | URL name |
|---|---|---|
| `Loans` | `/samples/<uuid>/loans/` | `sample:loans` |
| `LoanRequest` | `/samples/<uuid>/loans/request/` | `sample:loans-loan-request` |
| `LoanDecision` | `/samples/<uuid>/loans/<pk>/decide/` | `sample:loans-loan-decision` |

:::{admonition} A page takes no rule from its tab
:class: warning

Each page in `extra_views` is decided by its own `check` and `permission`, never by its plugin's. A page that states nothing is open to everyone who may see the record. This is deliberate, so that what guards a page can be read from the page itself, and [ADR 0012](../../adr/0012-every-page-states-its-own-access-rules.md) records why.
:::

The loans pages show what that makes possible. The request page checks `signed_in`, so a researcher from another institution can ask for a sample though the tab is only for the team. The decision page checks `can_edit`, and the tab asks the same function before it offers **Decide**. A person on the team with the view level sees the requests and isn't offered a page they would be refused.

## Mistakes stop the portal

A registration that can't work is refused when its module is imported, with a `PluginRegistrationError` that names the plugin, the record type and the problem. FairDM imports every `plugins` module at start-up, so the portal doesn't start, in development and in production alike. A second plugin on samples whose name is already taken, for example, is refused like this:

```text
fairdm.contrib.plugins.checks.PluginRegistrationError: Measurements registered against Sample: fairdm.contrib.collections.plugins.Measurements already uses the name 'measurements'
```

[`PluginRegistrationError`](../reference/plugins.md#pluginregistrationerror) subclasses Django's `ImproperlyConfigured`. Two plugins on one record type may not share a name, a segment or a URL name. A page in `extra_views` must be a plugin, must have a segment of its own and can't list pages of its own.
