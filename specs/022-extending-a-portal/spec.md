# FS-022: Extending a portal

**Serves**: G3 (Addons and community-specific views attach to the core models without changes to the framework), G18 (The framework grows through addons while the core stays small), G17 (A domain schema built by one community installs as a package in another portal), G5 (A modern, extensible interface that every portal gets by default, with no frontend work)

A portal, or an addon several portals share, needs pages and settings that FairDM does not ship: an analysis page on samples, a curation form on datasets, an action on a record's page, a panel only the record's team sees, a package of settings and apps that any portal turns on with one line. A developer adds a page to a record by writing a Django view and registering it with one decorator: FairDM serves it beneath the record's address, gives it a tab, hands it the record, and refuses a registration that cannot work before the portal starts. The developer decides who sees the tab and who may open the page in one place, so a page that is not shown cannot be reached and a page that cannot be reached is not shown. Several pages can share one tab, a template can ask whether the viewer is on the record's team, and an overview page takes an action or a panel through its named blocks. An addon is a package whose settings, apps, middleware and addresses a portal enables by naming it, and every page a developer writes sits on FairDM's base view classes, which put it in the portal's shell. On a portal a visitor moves between a record's pages from its tabs and sees only the ones they may open. A plugin attaches to any model it is registered against, with a start-up report of where each attached. Schema packages that a portal picks up once installed, against a stated and checked contract, are declared here and not built yet.

## User stories

### US-1 — A developer adds a page to a record by registering a view — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer writes a view class that summarises a sample's analysis history, combines it with `Plugin`, and registers it against `Sample` in their app's `plugins.py`. They restart, and the page is served at a predictable address with a tab on every sample, without editing a URL configuration or a template.

**Acceptance scenarios**

1. **Given** a view class that combines `Plugin` with `FairDMTemplateView` and is registered with `plugins.register(Sample)` in the `plugins` module of an installed app, **When** the portal starts, **Then** the page is served at a segment derived from its class name beneath the sample's address, `/samples/<uuid>/analysis/` for `Analysis`, under the URL name `sample:analysis`, with no other step.
2. **Given** that registration, **When** a sample's page is requested, **Then** the sample's tabs carry an entry pointing at the plugin.
3. **Given** a plugin that sets `url_path`, **When** its address is generated, **Then** that segment is used in place of the derived one. **Given** `url_path = None`, **Then** the plugin is served at the record's own address.
4. **Given** a plugin registered against two record types, **When** each record type's page is requested, **Then** each serves the plugin against its own records, independently of the other.
5. **Given** a project, a dataset, a sample, a measurement, a person or an organisation, **When** a plugin is registered against its model (`Project`, `Dataset`, `Sample`, `Measurement` or `Contributor`), **Then** the plugin is served beneath that record's address.
6. **Given** a sample or measurement type a portal registered, **When** a plugin is registered against `Sample` or `Measurement`, **Then** it is served for records of that type as well, under the base type's URL namespace.
7. **Given** a model of the portal's own that declares with `registry.declare_addressing` how its records appear in an address when that is not their `uuid`, **When** a plugin is registered against it, **Then** the plugin is served and finds its record by the declared lookup, and `reverse(record, name)` fills that lookup in.
8. **Given** a package that ships a plugin class without registering it, **When** a portal registers a subclass of it, **Then** the subclass is served as any other plugin.

### US-2 — A developer's view reaches its record and keeps its own behaviour — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1013 (v0.12.0)

Issue: https://github.com/FAIR-DM/fairdm/issues/885

The developer registers an existing update view as a plugin. The view already resolves its own object, renders its own form and redirects on success. Registering it changes none of that, and the view can also reach the record its page hangs from.

**Acceptance scenarios**

1. **Given** a plugin whose view resolves its own object, by naming its own model, setting `queryset` or defining `get_queryset` or `get_object`, **When** the page is served, **Then** the view's own resolution is used, and its form handling and template selection are its own.
2. **Given** any plugin, **When** its page is served, **Then** the record named by the address is the view's `base_object` and is in the template context as `base_object`, separate from the view's own `object`, and `object` in the context is the view's own object or, when it has none, the record.
3. **Given** an address naming a record that does not exist, **When** the page is requested, **Then** the response is 404.
4. **Given** a plugin page, **When** it renders, **Then** its breadcrumb trail leads with the record type's list page, then the record, then the page's own title, and every entry but the last is a working link.
5. **Given** a plugin that adds its own template context, **When** the page renders, **Then** both its context and what FairDM supplies are present.
6. **Given** a plugin that declares the stylesheets and scripts its page needs in an inner `Media` class, **When** the page renders, **Then** those assets are included in the response.

### US-3 — A developer restricts a page so that what is shown and what opens are the same — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer restricts a curation plugin to people who may curate. They state the rule once, on the plugin. A person who does not qualify sees no tab and, on typing the address, is refused.

**Acceptance scenarios**

1. **Given** a plugin whose `check` excludes the current person, **When** the record's page is requested, **Then** no tab for the plugin appears.
2. **Given** the same plugin and person, **When** the plugin's address is requested directly, **Then** the request is refused: a person who is not signed in is sent to sign in, and a signed-in person is refused with a permission error.
3. **Given** a plugin whose `permission` names a permission the person does not hold on the record, **When** the record's page is requested, **Then** no tab for it appears and its address is refused. **Given** a list of permissions, **Then** every one is needed.
4. **Given** a plugin narrowed to one sample type with `check = staticmethod(is_instance_of(CoreSample))`, **When** a sample of another type is viewed, **Then** the plugin is neither listed nor reachable for that sample.
5. **Given** a plugin with no `check` and no `permission`, **When** anyone who may see the record views it, **Then** the plugin is listed and reachable.
6. **Given** a permission held on the record through the person's level on it, or held through one of the shipped portal roles, **When** a plugin asks for it, **Then** it counts. **Given** the same permission granted to the person outside those roles, **Then** it does not count on any record.
7. **Given** a plugin on projects, datasets, samples or measurements, whatever `check` it states, `True` included, **When** its address names a record the reader may not see, **Then** no tab is shown and the page answers 404. **Given** a reader who may see the record, **Then** the plugin's own `check` or `permission` decides. **Given** `PrivateRecordNotFoundMixin` listed before `Plugin`, **Then** a request the plugin's own rule refuses for a record that is not public answers 404, and one for a public record is refused as usual.
8. **Given** a `check` that raises instead of answering, **When** the record's tabs are drawn, **Then** that tab is left out, the error is logged and the page still renders.

### US-4 — A developer's registration that cannot work stops the portal from starting — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1013 (v0.12.0)

Issue: https://github.com/FAIR-DM/fairdm/issues/886

The developer mistypes a registration: two plugins claiming one path, a decorator with no model, a path segment a URL cannot carry. The portal refuses to start and names the plugin, the record type and the problem, rather than starting and quietly serving one of them.

**Acceptance scenarios**

1. **Given** two plugins registered against one record type claiming the same name, **When** the portal starts, **Then** it refuses and names both plugins and the record type.
2. **Given** two plugins registered against one record type claiming the same path segment, or generating the same URL name, **When** the portal starts, **Then** it refuses and names the collision.
3. **Given** a registration naming no model, **When** the portal starts, **Then** it refuses and names the plugin.
4. **Given** a registration naming something that is not a Django model, **When** the portal starts, **Then** it refuses and says what was passed.
5. **Given** a `url_path` that is not a route a URL can carry, **When** the portal starts, **Then** it refuses and names the segment.
6. **Given** a plugin whose additional views claim the same segment, or one with no `url_path`, or one that is not a plugin, is the plugin itself or declares additional views of its own, **When** the portal starts, **Then** it refuses and names the problem.
7. **Given** a `check` that is neither a bool nor something that can be called, such as a `classmethod`, **When** the portal starts, **Then** it refuses, rather than letting everyone in.
8. **Given** the same plugin name registered against two different record types, **When** the portal starts, **Then** it starts, because names are unique for each record type rather than across them.
9. **Given** the same plugin class registered twice against one record type, **When** the portal starts, **Then** it refuses with the same error as two plugins claiming one name.
10. **Given** any refusal, **When** it is raised, **Then** it is raised as the registering module is imported, so it stops every start, a production start included, with a `PluginRegistrationError` reading `<plugin> registered against <model>: <problem>`.

### US-5 — A developer gives a plugin several pages under one tab — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer builds a notes feature on samples: a list, a page to add a note and a page to edit one. They declare the add and edit pages on the plugin. All three share one address prefix and one tab, and each states who may open it.

**Acceptance scenarios**

1. **Given** a plugin that lists views in `extra_views`, **When** the portal starts, **Then** each is served at its own segment beneath the plugin's path, under the URL name `<plugin>-<view>`.
2. **Given** that plugin, **When** the record's page is requested, **Then** exactly one tab appears for the plugin and none for its additional views, and the plugin's tab is marked as the current page on each of their addresses.
3. **Given** an additional view whose `url_path` holds a route converter, such as `<int:pk>/edit`, **When** it is served, **Then** it addresses an object of its own beneath the record, such as one note.
4. **Given** an additional view that declares a permission its plugin does not, **When** a person lacking it requests that view, **Then** the request is refused while the plugin's own page remains open to them.
5. **Given** an additional view that states no rule of its own, **When** a person whom its plugin refuses requests it, **Then** it opens: an additional view takes nothing from its plugin, so each states its own `check` or `permission`.
6. **Given** an additional view, **When** it is served, **Then** it reaches the record on the same terms as the plugin itself.
7. **Given** the plugin's template, **When** it links to an additional view with `{% plugin_url 'notes-note-edit' pk=note.pk %}`, **Then** the link leads to that view for the current record.

### US-6 — A developer sets a page's tab, or leaves it out — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer registers a plugin reached only from a button on another page, and does not want a tab for it. They decline the tab at registration. On another plugin they set the label, the icon and the position of the tab, and the tabs show all three.

**Acceptance scenarios**

1. **Given** a plugin registered with `menu=False`, **When** the record's page is requested, **Then** no tab appears and the plugin remains reachable at its address.
2. **Given** plugins registered with `order`, **When** the tabs are drawn, **Then** they appear in that order, lowest first, rather than in the order of registration.
3. **Given** a plugin registered with a `label` and an `icon`, **When** the tabs are drawn, **Then** both are used.
4. **Given** a plugin registered with neither, **When** the tabs are drawn, **Then** its tab carries a name derived from the plugin's name and FairDM's default icon.
5. **Given** a plugin class that declares a `menu` dictionary, **When** the tabs are drawn, **Then** the dictionary has no effect, because the decorator is the only place a tab is declared.

### US-7 — A developer shows part of a page only to the record's team — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer extends a dataset's page and adds an edit link to one of its blocks. In the template they ask whether the viewer holds the edit level on the dataset and show the link only when they do. They write no view and pass no flag into the context.

**Acceptance scenarios**

1. **Given** a viewer who holds the edit level on a record, **When** a template asks `{% holds_level "edit" object as can_edit %}`, or for the view level, **Then** the answer is yes, and for the manage level it is no.
2. **Given** a viewer who holds a level on a record above, **When** a template asks for that level on the record below, **Then** the answer is yes.
3. **Given** a viewer who holds the matching permission through a shipped portal role, **When** a template asks for the level on any record, **Then** the answer is yes.
4. **Given** a visitor who is not signed in, **When** a template asks for any level on a record, public or private, **Then** the answer is no.
5. **Given** something that is not a project, dataset, sample or measurement, or no record at all, **When** a template asks for a level on it, **Then** the answer is no.
6. **Given** a level that does not exist, **When** a template asks for it, **Then** rendering fails and names the level.

### US-8 — A user moves between a record's pages from its tabs — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

A visitor opens a sample and finds its overview first, then the pages the portal adds to it, as a row of tabs in the header. They choose one, and the page opens with that tab marked. A tab they may not open is not there.

**Acceptance scenarios**

1. **Given** a record whose type has pages added to it, **When** a person opens the record, **Then** its tabs are drawn in the page's header in their set order, the current one marked and underlined in the colour of the record's type, and on a narrow screen the row scrolls sideways instead of wrapping.
2. **Given** a page reached from inside a tab, such as a form to add an item, **When** it opens, **Then** the tab it belongs to is marked as the current page.
3. **Given** a page the person may not open, **When** the record's tabs are drawn, **Then** it has no tab. **When** they type its address, **Then** they are refused: sent to sign in when signed out, told they lack permission when signed in, or told the page is not found where the page answers so for a private record.
4. **Given** a record the person may see but none of whose added pages they may open, **When** they open the record, **Then** its page opens with only the tabs they may open.
5. **Given** a page added to a record, **When** it opens, **Then** its breadcrumb trail leads back to the list of that record type and to the record itself.

### US-9 — A developer adds an action or a panel to a record's overview page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer gives their sample type an "Import data" button and a panel of its own. They fill the overview page's named blocks in the type's template, draw the panel with FairDM's shared panel, and the page's team sees the action where the thing it changes is shown.

**Acceptance scenarios**

1. **Given** a template that fills `overview.manage` with `{{ block.super }}` and a button guarded by `can_manage`, **When** the record's page is drawn for its team, **Then** the button sits beside the header's Edit. **When** a visitor opens it, **Then** they see no button.
2. **Given** a panel drawn with `c-overview.panel` and the action's address as `edit_url`, **When** the page is drawn, **Then** the panel shows the action as its Edit control beside its "See all" link. **Given** an empty `edit_url`, **Then** it shows no control.
3. **Given** `c-overview.edit` drawn inside any other element, **When** its address is empty, **Then** it draws nothing, so a template leaves the address empty for anyone who may not use the action.
4. **Given** a template that fills `overview.side` with `{{ block.super }}` and a card of its own, **When** the page is drawn, **Then** the card is added after FairDM's and every card FairDM draws is kept.
5. **Given** a block that needs data FairDM does not compute, **When** the developer subclasses the record's `Overview` plugin and adds the data in `get_context_data`, or overrides one of its methods, **Then** the block can draw it and the rest of the page is unchanged.

### US-10 — A developer packages shared setup as an addon that a portal enables with one line — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer has several portals that need the same apps, middleware and settings. They put them in a package with a setup module, and each portal enables the package by naming it in its `fairdm.setup()` call.

**Acceptance scenarios**

1. **Given** a package whose `__init__.py` sets `__fdm_setup_module__` to the dotted path of a single-file module, **When** a portal calls `fairdm.setup(addons=["my_addon"])`, **Then** the module runs with the portal's settings in scope, and `show_config` names `addons` as the layer that set each setting it assigns.
2. **Given** a setup module that adds to `INSTALLED_APPS` and `MIDDLEWARE` with `+` or `+=`, **When** the portal starts, **Then** the addon's apps and middleware are installed beside FairDM's, and the plugins in an added app's `plugins` module are registered with no other step.
3. **Given** an addon package with a `urls` module, **When** the portal starts, **Then** FairDM includes it at the site root through `fairdm.conf.urls`, and the portal adds nothing to its own URL configuration.
4. **Given** a setup module that raises partway through, **When** settings are built, **Then** none of what it wrote is kept, because the module runs against a private copy of the settings that is merged only when it runs to the end. Where the addon's settings sit in the order, and whether the portal starts, are FS-001's.

### US-11 — A developer builds a portal page on FairDM's base views — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer writes an About page, a form for a model of their own and a confirmation page that deletes one. They subclass FairDM's base views, and every page sits in the portal's shell and describes itself to search engines and link previews.

**Acceptance scenarios**

1. **Given** a view that subclasses `FairDMTemplateView`, `FairDMListView`, `FairDMTableView`, `FairDMDetailView`, `FairDMCreateView`, `FairDMUpdateView` or `FairDMDeleteView` from `fairdm.views`, **When** its page is drawn, **Then** it sits in the portal's application shell with its heading and breadcrumb trail, and its context carries a `meta` object describing the page.
2. **Given** a `FairDMTemplateView` that names no template, **When** it is drawn, **Then** it renders `page_view.html`.
3. **Given** a create or update view with no `success_url`, **When** its form is saved, **Then** it redirects to a safe `?next=` address if there is one, otherwise to the object's `get_absolute_url()`, and a model with neither is refused as misconfigured. **Given** a literal path or a shorthand such as `"list"` or `"detail"`, **Then** that page is used.
4. **Given** a `FairDMDeleteView` over an object that something else relies on through a protected or restricted relation, **When** the page is drawn, **Then** it says so, lists what is in the way and offers no Delete. **Given** `require_confirmation`, **Then** Delete works only once the object's name is typed.
5. **Given** a view behind a record's page that lists `RelatedObjectMixin` first, **When** its address carries the record's `uuid`, **Then** the record is its `base_object`, and an unknown `uuid` answers 404.
6. **Given** a change FairDM makes in its layer of the views, **When** a portal's views extend the FairDM classes, **Then** they receive the change with no edit of their own.

### US-12 — A developer's plugin attaches to any model registered with the portal — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1013 (v0.12.0)

Issue: https://github.com/FAIR-DM/fairdm/issues/887

A portal or an addon defines its own record type, such as a station, and registers it. A plugin registered against it is served beneath its records with nothing else written, and at start-up the developer can see where each plugin attached.

**Acceptance scenarios**

1. **Given** a model a portal or an addon defines and registers, **When** a plugin is registered against it, **Then** the plugin is served beneath the model's records with no URL configuration edited by hand.
2. **Given** a portal starting, **When** its plugins are registered, **Then** a report lists every registered plugin and where it attached.
3. **Given** a plugin registered against a model with no attachment point, such as a sample type, which is served beneath `Sample`'s address, **When** the portal starts, **Then** the report names the model and the plugin and says where to register it instead.

### US-13 — A developer installs a schema package and the portal picks it up — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1031 (v0.12.0)

Issue: https://github.com/FAIR-DM/fairdm/issues/888

A community packages its domain schema. Another portal installs the package and has the schema, its types and its pages, without naming the package in configuration, and the package is checked against what an addon may rely on.

**Acceptance scenarios**

1. **Given** an installed schema package, **When** the portal starts, **Then** the package is found and applied without the portal listing it in `addons`.
2. **Given** an addon that relies on something outside the stated contract for what an addon may rely on, **When** the portal starts, **Then** a check reports it.
3. **Given** the reference schema package FairDM publishes, **When** it is installed in a portal, **Then** it works, and FairDM's own tests keep it working.
4. **Given** the developer documentation, **When** a developer reads it, **Then** it covers authoring, publishing and installing a schema package.

## Behaviour

### Plugins

- A plugin is a Django class-based view combined with `Plugin` (`fairdm.contrib.plugins`, re-exported as `fairdm.plugins`), listed before the view class. `plugins.register(*models, label=None, icon="circle", order=0, menu=True)` registers it against each model and returns the class unchanged. `FairDMConfig.ready()` imports the `plugins` module of every installed app (`fairdm/apps.py`), so a registration there is found with nothing else written.
- A plugin's `name` (by default its class name, slugified) is its URL name, unique for each record type. Its `url_path` is the segment beneath the record's address: `""` uses the name, `None` mounts it at the record's own address, any other string is used as given and may hold a route converter. URL names are flat, `<name>` and `<plugin>-<view>` for an additional view, in the record type's namespace.
- FairDM mounts the plugins of five record types: `Project` (`/projects/<uuid>/`, `project`), `Dataset` (`/datasets/<uuid>/`, `dataset`), `Sample` (`/samples/<uuid>/`, `sample`), `Measurement` (`/measurements/<uuid>/`, `measurement`) and `Contributor` (`/contributor/<uuid>/`, `contributor`). A registered sample or measurement type shares its base type's. Every other model a plugin is registered against is served beneath its plural name, `/stations/<uuid>/` for `Station`, in a namespace named for the model, with no URL configuration written; `registry.declare_addressing(model, route, lookup, prefix=None)` changes the default route `<str:uuid>`, lookup `{"uuid": "uuid"}` and prefix, and `reverse(record, name)` fills the lookup in from the record.
- Each mount is bound to its own model, so a plugin registered against several serves each independently. The record is `base_object`, read through the model's `all_objects` manager where it has one so that a private record reaches a reader with a level on it, and 404 when it does not exist. `self.object` stays the view's own. `get_context_data` adds `base_object`, `object`, `breadcrumbs` (the record type's list, the record, `page_title`), `plugin_menu`, `record_kind` and `plugin_media` (from an inner `Media` class).
- `extra_views` lists a plugin's additional views, each a `Plugin` with a non-empty `url_path` and no `extra_views` of its own, read through `get_extra_views()`. They share the plugin's prefix and its one tab, and the `plugin_url` template tag (`{% load plugin_tags %}`) reverses them for the current record.
- FairDM's own record pages are plugins: each record's `Overview` is its first tab (`order=0`, `url_path = None`), and the six shared editing pages, the import pages and the activity pages are registered with `menu=False` (FS-009, FS-018).

### Who sees a tab and who opens a page

- `can_open(view_class, request, obj)` is the one decision: the reader may see the record (`record_is_visible`, the rule of the record's own overview for a project, dataset, sample or measurement, memoised on the request), the view's `check` passes and every permission in its `permission` is held. `Plugin.handle_no_permission` answers 404 when the record is not visible to the reader. `Plugin.has_permission` asks it when the page is opened, and `menu_check` asks it when the tab is drawn, hiding the tab and logging the error when a check raises. It reads only the `check` and `permission` of the view it is given: an additional view takes nothing from its plugin, so every page states its own rule (`docs/adr/0012-every-page-states-its-own-access-rules.md`).
- `check` is `True`, `False` or a function `check(request, obj)`, read with `inspect.getattr_static` so a plain function, a lambda and a `staticmethod` all behave alike; `is_instance_of(*model_classes)` builds one that narrows a plugin to record types and passes when there is no record.
- `has_perm(request, permission, obj=None)` asks Django's `user.has_perm` once and remembers the answer for the request. On a project, dataset, sample or measurement the answer comes from the person's level on the record, held on it or on the record above (FS-008), and a model-wide permission counts only through a shipped portal role (FS-003).
- A refused request sends a signed-out person to sign in and refuses a signed-in one, as Django's `PermissionRequiredMixin` does; `PrivateRecordNotFoundMixin` answers a refused request for a record that is not public with 404, so the address does not confirm the record exists.
- `holds_level(request, level, obj)`, and the template tag of the same name in `plugin_tags`, say whether the viewer holds `"view"`, `"edit"` or `"manage"` on a project, dataset, sample or measurement, asked as `view_<model>`, `change_<model>` and `delete_<model>` through `has_perm`. A visitor holds none; anything else answers no; an unknown level raises `ValueError`.

### Refused registrations

- `PluginRegistrationError` (a subclass of `ImproperlyConfigured`, in `fairdm/contrib/plugins/checks.py`) is raised by the decorator, so a portal cannot start carrying a registration that cannot work. A registration is refused when no model is given or a value is not a Django model class; when `check` is neither a bool nor callable; when `url_path` is not a valid route; when another plugin on the record type has the same name, the same `url_path` or a colliding URL name; and when an `extra_views` entry is not a `Plugin`, is the plugin itself, declares `extra_views`, has `url_path = None`, or claims another entry's segment.

### Tabs

- The registry builds one menu for each record type, `<Model>Menu`, with one entry for each plugin registered without `menu=False`, in `order`, labelled by `label` (or the plugin's name with hyphens as spaces, in title case) with `icon` (or `"circle"`). A class attribute does not configure the entry.
- `fairdm/templates/base.html` draws the menu in the header's `app.header.tray` block with `PluginMenuRenderer` (`menus/tabs.html`, `menus/tab.html`): one row that never wraps and scrolls sideways on a narrow screen, the active tab underlined in the colour of the record's type, boosted with htmx. A plugin's tab is marked current on every address it mounts, its additional views' included.

### Actions and panels on an overview page

- A record's overview page has no central editing menu (`docs/adr/0044-each-part-of-a-record-is-edited-from-the-panel-that-shows-it.md`). An action on the whole record goes in the `overview.manage` block beside the header's Edit; an action on one part goes on the panel that shows it, as `c-overview.panel`'s `edit_url` or a `c-overview.edit` control, which draws nothing for an empty address.
- An overview page is extended in three ways (`docs/adr/0023-an-overview-page-is-extended-through-blocks-plugin-methods-and-type-templates.md`): a portal template fills the page's `overview.` blocks, for what the page shows; a subclass of the record's `Overview` plugin overrides one method of `RecordOverviewPlugin`, for what it computes; and a sample or measurement type's own template, for a type's own fields. The blocks and the shared panels are FS-009's, and a type's template FS-015's.
- Actions and panels are added through templates and plugins only. There is no registration through which an addon adds an action or a card to a page FairDM draws, and none through which it removes or replaces one of FairDM's pages.

### Addons

- `fairdm.setup(addons=[...])` names the addon packages. For each, `load_addons` (`fairdm/conf/addons.py`) imports the package, reads the module path in its `__fdm_setup_module__` attribute, which must name a single file, and `fairdm.setup()` runs that module as layer 3 of the settings, against a private copy of the uppercase settings that is merged back only when the module returns. Its place in the order and what happens when it fails are FS-001's.
- An addon adds its apps and middleware by assigning `INSTALLED_APPS` and `MIDDLEWARE` in its setup module. `discover_addon_urls` finds a `urls` module in each addon package, and `fairdm/conf/urls.py` includes each at the site root.
- An addon is found only because the portal names it. What an addon may rely on is described in prose in the documentation and is not checked.

### Base views

- `fairdm.views` holds seven classes, each django-meta's `MetadataMixin` ahead of one django-mvp view: `FairDMTemplateView` (`MVPTemplateView`, default template `page_view.html`), `FairDMListView` (`MVPListView`, 25 a page), `FairDMTableView` (`MVPTableView`, 100 a page), `FairDMDetailView`, `FairDMCreateView`, `FairDMUpdateView` and `FairDMDeleteView`. django-mvp puts each page in the application shell with its title, lead, width, breadcrumbs and info dialog, and resolves a model's other pages for `success_url` and the back link; `MetadataMixin` adds `meta`, with `title`, `description`, `image` and `keywords`. A share image from the static files comes from `get_meta_image()`, never from `static()` in the class body.
- `FairDMListView` leads a list's breadcrumb trail with the icon of the record type it lists and draws none for a list at the top of the navigation. Searching, sorting and filtering a list or a table are FS-010's.
- `FairDMDeleteView` shows what deleting takes with it when `show_related_objects` is set, refuses an object that a protected or restricted relation holds, and with `require_confirmation` asks for the object's name. Its back link uses `?back` only when it stays on the site.
- `RelatedObjectMixin` (`fairdm/views/mixins.py`) fetches the record from the address's `uuid` for a view behind a record's page that is not a plugin, and adds it as `base_object`. A view reached through a registered address is better written as a plugin.
- A portal's views extend the FairDM classes, never the django-mvp or Django views beneath them, so a change FairDM makes in its layer reaches them all.

### Schema packages and the addon contract

- A package that holds a community's schema joins the `fairdm.schemas` entry point group in its `pyproject.toml`, the entry's value naming its addon package. `fairdm.setup()` reads the group without importing anything and loads each package it finds as an addon, after the addons named in `addons=`, in the order of the entry points' names. A package that is named and also announces itself is loaded once, where the portal named it. Setting the environment variable `FAIRDM_DISCOVER_SCHEMAS` to `false` loads only the named addons. A discovered package is held to the rules for any addon, so one that fails is skipped in `development` and stops every other environment (FS-001).
- What an addon may rely on is `ADDON_CONTRACT` in `fairdm/conf/contract.py`: the public modules and the names each offers, a module that lists `*` offering every name. A listed submodule is a name of its parent. Anything else may change in a release.
- The `fairdm.W900` system check reads the files of every addon `fairdm.setup()` loaded, found or named, without running them, and leaves out `migrations` and `tests` folders. It warns once for each import of a FairDM name outside the contract, naming the addon, the module, the name, the file and the line. It never stops the portal.
- The reference schema package is `examples/fairdm-example-schema/`: a snow sample type, a density measurement type and a page, with its own `pyproject.toml`, installed in the development environment. FairDM's own tests start with it loaded through the entry point, check that its types are registered and its page opens, and run the contract check over it. It is not published to PyPI.
- The developer documentation's guide to schema packages covers writing, publishing and installing one.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **A plugin is an ordinary Django view registered with one decorator.** The registry supplies its address, its tab and its record. No container class groups plugins, no template lookup chain of FairDM's own replaces Django's, and no render-error isolation is needed, because each plugin is a page and not a panel.
- **The decorator is the only place a tab is declared**, and a registered plugin gets one unless it declines with `menu=False`.
- **What is shown is what opens.** The tab and the page ask one function, so they cannot disagree, and a check that raises hides the tab rather than breaking the page.
- **Every page states its own access rule** (ADR 0012). An additional view inherits nothing from its plugin; repeating a rule is intended.
- **No page opens a record its reader may not see.** The record's visibility is applied before any page's rule, so a page that states no rule, or `check = True`, fails closed on a private record. A page's own rule can only narrow it.
- **A registration that cannot work is refused when it is made**, at import, so a production start fails on it as a development start does.
- **One plugin class is registered once on a record type** (ruled 2026-12-16). A second registration of the same class is refused like a name clash; today it is accepted (#901).
- **Any Django model can take plugins.** FairDM serves every model a plugin is registered against, the person and organisation pages among them, from the registry. A model that is served beneath another's address, such as a sample type, has no attachment point of its own, and the start-up report says so.
- **Every record has a page of its own, measurements included** (ADR 0007), so measurements take plugins. There is no location record to attach to (ADR 0032).
- **Permission questions go to Django's one permission call**, answered from the person's level on the record and from the shipped portal roles.
- **Each part of a record is acted on from the panel that shows it** (ADR 0044), and an overview page is extended through blocks, plugin methods and type templates (ADR 0023). Addons do not register actions or cards, and do not remove or replace FairDM's pages.
- **Addons keep a thin slice in portal setup** (FS-001): their place in the order and what a broken one does. What an addon may rely on, how an installed schema package is found and how it is packaged belong here (ADR 0056). An addon's settings are applied to a private copy, so a failing one leaves nothing behind.
- **Portal views extend FairDM's base views**, a thin layer over django-mvp's, so every page gets the shell and its metadata from one place.

## Out of scope

- `fairdm.setup()`, where an addon's settings sit in the order and what a broken addon does: FS-001.
- The header and application shell around the tabs: FS-002. The page that names who holds each portal role, and the roles' rights: FS-003.
- The plugins FairDM ships and what each shows: the overview page's anatomy, its block names and shared panels, the six editing pages and recent activity are FS-009's; a record's own page FS-011 to FS-014; the person's and organisation's pages and the Members tab FS-004 and FS-005; the Samples and Measurements tabs FS-013 and FS-014; the import pages FS-018.
- A sample or measurement type's own overview template, and changing its generated form, table, filter set, serializer or admin: FS-015.
- Who holds which level on a record, and what is public: FS-008.
- Searching, sorting and filtering list and table views: FS-010.
- Panels on the signed-in dashboard: FS-021. The setting-up steps a new person is shown: FS-006.
- Development data for the record tabs: FS-024.
- Hiding the tab strip when a record has only one tab, a separate piece of work.
- An addon removing or replacing one of FairDM's pages on a record type, or adding an action or a card to one through a registration (https://github.com/FAIR-DM/fairdm/issues/401, closed without being built).
- Plugins drawn in the browser without a request to the server, and a registry or index of published schema packages.

## Code

- `fairdm/contrib/plugins/` (`base.py`: `Plugin`, `finish_trail`; `registration.py`: `PluginRegistry`, `registry`; `access.py`: `can_open`, `has_perm`, `holds_level`, `is_instance_of`, `menu_check`, `record_is_visible`, `resolve_check`; `checks.py`: `PluginRegistrationError`; `mixins.py`: `PrivateRecordNotFoundMixin`; `menus.py`: `PluginMenuRenderer`; `utils.py`: `reverse`, `slugify`; `templatetags/plugin_tags.py`: `plugin_url`, `holds_level`; `templates/menus/`); `fairdm/plugins.py`; `fairdm/apps.py`
- The mount of every registered model: `PluginRegistry.mounted_urls` in `fairdm/contrib/plugins/registration.py`, included by `fairdm/conf/urls.py`; the start-up report: `fairdm/contrib/plugins/report.py`; `fairdm/templates/base.html` (`app.header.tray`)
- Overview pages: `fairdm/core/plugins.py` (`OverviewPlugin`, `RecordOverviewPlugin`, `TypedOverviewPlugin`), `fairdm/templates/overview/page.html`, `fairdm/templates/cotton/overview/panel.html`, `edit.html`
- Addons: `fairdm/conf/addons.py` (`load_addons`, `discover_addon_setup_modules`, `discover_addon_urls`), `fairdm/conf/setup.py`, `fairdm/conf/urls.py`
- Base views: `fairdm/views/base.py`, `fairdm/views/mixins.py` (`RelatedObjectMixin`); from django-mvp: `mvp.views`; from django-meta: `MetadataMixin`
- Tests: `tests/test_contrib/test_plugins/`, `tests/test_conf/test_addons.py` (with the addon packages beside it), `tests/test_views/test_base.py`
- Docs: `docs/framework/how-to/extending-pages/` (`create-a-plugin.md`, `add-pages-to-a-plugin.md`, `restrict-a-plugin-to-some-users.md`, `create-an-addon.md`, `extend-an-overview-page.md`, `add-an-action-to-an-overview-page.md`), `docs/framework/reference/plugins.md`, `overview-plugins.md`, `docs/framework/reference/base-views.md`, `docs/framework/guides/views.md`, `docs/contributing/change-the-base-views.md`, `docs/portal-developers/reference/configuration.md` (Addons); ADRs 0007, 0012, 0023, 0025, 0032 and 0044 in `docs/adr/`
