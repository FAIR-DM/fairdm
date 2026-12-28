# Changelog

All notable changes to the FairDM project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

<!-- scriv-insert-here -->

## [v0.12.0] - 2026-12-28

### Added

- A portal template. `uvx copier copy --trust gh:FAIR-DM/fairdm my-portal` asks for the portal's name, its Python package, its domain and its GitHub owner, and generates a portal that pins FairDM at the release it came from, with an example sample type and measurement type, a development stack, a production stack, a Dockerfile, CI that publishes the image to `ghcr.io/<owner>/<package>`, and Dependabot for the FairDM pin. `copier update --vcs-ref v<version>` moves a portal to a later release with its base image and PostGIS tag.
- The template's production stack, `compose.production.yaml`: Traefik with a Let's Encrypt certificate and HTTP sent to HTTPS, the portal, a worker, one beat, PostGIS, Valkey, and SeaweedFS as an optional bucket for groups with no S3 provider.
- How-to guides for creating a portal from the template, deploying it with the production stack, reading its logs, and updating it to a newer FairDM. Both deployment guides name every step of a portal's setup and say which to repeat on each deployment.

- The People and Organizations lists can be sorted by name and by date added, each way, with the same sort control the Projects and Datasets lists draw. Organizations also sort by country name.

- A DOI on a project, dataset, sample or measurement is checked for its form, `10.<registrant>/<suffix>`, as a sample's IGSN already was, and a value in the wrong form is refused with a message that names the form expected. A DOI pasted with `https://doi.org/` or `doi:` in front is stored without it. `fairdm.core.identifiers.validate_identifier()` makes the same check for code that stores an identifier itself.
- When a DOI, or an IGSN in its DOI form, is entered or changed on a record's identifiers page, the portal asks doi.org whether it knows it and shows a warning if it does not. The identifier is still saved, and nothing is said when doi.org cannot be reached.

- A plugin registered against any model is served beneath that model's records, such as `/stations/<uuid>/`, with no URL configuration written. When the portal starts, `manage.py check` and `runserver` list where every plugin attached and name any registration that attached nowhere.

- A portal finds an installed schema package when it starts, without naming it in `addons`. A package announces itself in the `fairdm.schemas` entry point group of its `pyproject.toml`, and `fairdm.setup()` loads it after the addons the portal names. Setting `FAIRDM_DISCOVER_SCHEMAS=false` switches this off.
- `ADDON_CONTRACT` in `fairdm.conf.contract` lists the modules and names an addon may rely on, and the new `fairdm.W900` check warns, naming the module and the name, for each import an addon makes outside it.
- `examples/fairdm-example-schema/` is a reference schema package with a snow sample type, a density measurement type and a page. FairDM's tests install it and keep it working. It is not published to PyPI.
- A guide to schema packages covers writing, publishing and installing one.

- Searching a list or the header finds a word typed in part or with a letter wrong, and puts the closest matches first. Project and dataset names, short identifiers and external identifiers carry trigram indexes, and the migration enables the `pg_trgm` extension.
- Every API list takes `q`, the search the portal's own list runs, returning the records the caller may see, closest first. Each list's entry in the interactive documentation names the fields it matches.

- A portal serves a sitemap at `/sitemap.xml` that lists the address of every public project, dataset, sample and measurement, so a search engine can find records no page links to. Records a visitor who has not signed in may not open are left out.
- The administrator documentation has a page on what a portal tells search engines and other programs about its records, and how to check it with a browser and `curl`.

- FairDM ships a German message catalogue, so a visitor who chooses German reads FairDM's own menus, buttons, headings and messages in German without the portal translating them. A portal's own `project/locale/` still overrides any string. The German text is machine-drafted and awaits a native speaker's review. A guide for portal developers and a contributor page explain how the catalogues work and how to add a language.

- `fairdm.contrib.formats.publication.what_is_missing()` tells a publication addon which elements a publisher requires that a dataset lacks, read from the DataCite JSON the portal serves. It reports each missing element against the dataset and reports nothing when none is missing. The DataCite schema ships with FairDM, and an addon registers a `PublisherSchema` of its own for another publisher.
- The portal developer documentation has a Publication addons guide. It says which formats an addon reads, what is reported missing and where a DOI the publisher returns is recorded.

### Changed

- Pull request checks skip draft pull requests, and skip the test suite when only documentation or a release changed. Changes are recorded as files in `changelog.d/` instead of lines in `CHANGELOG.md`; run `uvx scriv create` to add one.

- The "What every portal comes with" cards on the documentation home page show at most two to a row, so each card is wide enough to read.

- `DJANGO_SUPERUSER_EMAIL` has no default. Until it is set, `ADMINS` and `MANAGERS` are empty, so server-error email no longer goes to `super.user@example.com`.

- `ALLOWED_HTML_ATTRIBUTES` is a dictionary from a tag to the attributes kept on it, rather than a list.
- `SECURE_HSTS_PRELOAD` is off by default, because an entry on the browsers' preload list takes months to undo. Set `DJANGO_SECURE_HSTS_PRELOAD=True` to turn it on.
- `base.html` loads django-tomselect's script with `defer`, so it no longer holds up every page while it downloads. An autocomplete control drawn with a list's filters waits for it.

- The portal developer documentation is rebuilt around ten guides, one for each part of a portal a developer writes: sample types, measurement types, fields, registering a type, forms, tables, filters and the admin, the API, the home page and the portal's look, settings, deployment, and developing and testing. They replace the how-to guides for the data model, forms, filters, the API, the look of the portal, settings, deployment and development, and the explanations in the Framework section that covered the same ground.
- Every guide builds one example portal for sediment cores, whose code lives in `docs/portal-developers/example/` and is tested, so the examples on the pages run against the current FairDM.
- The reference pages a portal developer writes against move from the Framework section to the portal developer section, with an example for each entry: model fields, sample, measurement, model configuration, form and filter mixins, home page, entrance pages, `fairdm.setup()`, settings, management commands, container images, test factories and development accounts.
- The deployment guide now runs the portal template's production stack, absorbing the page on deploying with it and the page on deploying a single container. The developing and testing guide runs the template's development stack.
- The how-to guides are "Create a portal from the portal template" and "Update a portal to a newer FairDM", which move out of the settings and deployment folder, and six for specialised tasks: backing up and restoring a portal, moving its files and backups to S3, counting API callers behind a proxy, running a background worker and adding a start step to a container.

- `docker/portal.Dockerfile` is replaced by the template's `Dockerfile`, whose `FAIRDM_IMAGE_VERSION` defaults to the image version FairDM declares.

- The documentation standard and writing style describe the layout the portal developer documentation now uses: guides as the main body, a numbered tutorial, how-to guides for specialised tasks only, reference pages with an example for every entry, and one tested example project that every page builds.

- `CONTRIBUTING.md` has a "What we accept" section. It says which changes are welcome straight away, which need an issue with the `ready` label before any code is written, what FairDM configures and what belongs in an addon or a portal, and when an issue or pull request is closed.

- The fields each kind of record is searched by are defined once, in `fairdm.core.searching.SearchFields`. `SEARCH_FIELDS` in `fairdm.core.sample.filters` and `fairdm.core.measurement.filters` is gone: read `SearchFields.sample` and `SearchFields.measurement`.
- `PartialDateFilter` and `PartialDateFilterField` are in `fairdm.core.filters`, not `fairdm.core.measurement.filters`. `SampleFilterMixin` and `MeasurementFilterMixin` share their `dataset`, `description`, `date_after` and `date_before` filters through `fairdm.core.filters.DatasetRecordFilterSet`.

- Searching the names, local IDs and UUIDs of samples and measurements, the names and alternative names of people and organisations, and the identifier values of samples reads trigram indexes instead of every row, and projects have indexes on `visibility` and `status`. Project and dataset search still reads the rows, because it matches across the identifier table. The migrations install PostgreSQL's `pg_trgm` extension, so the database user that runs them must be able to create it (the database owner can, from PostgreSQL 13), or the extension must be created beforehand with `CREATE EXTENSION pg_trgm`. A registered type's own `search_fields` are not indexed. `fairdm.db.indexes.trigram_index` builds the index for a field of your own.

- The writing style now asks that every code block declares its imports and that prose never names the module a block imports from, that a reference entry links to its generated API entry from its name or signature, and that a page's lead states its point while the opening paragraph says what the page builds, does or lists. The documentation standard recommends include ranges that begin at the imports instead of `:pyobject:`, and says which command form to use: `docker compose exec django python manage.py …` for a portal from the template and `uv run` only for a checkout of FairDM.
- The portal developer and framework pages follow those rules: code blocks show their imports, links sit on the entries they describe, leads state the point of the page, every how-to guide ends with a result, and the framework reference is grouped by subject.

- `generate_viewset` and `model_to_slug` moved from `fairdm.api.viewsets` to `fairdm.api.endpoints`. Import them from there.
- The OpenAPI schema describes a person or organization reference as one `ContributorReference` component, in place of the identical `PersonReference` and `OrganizationReference`.
- The import job page names rows the import leaves out "Left out", as each row does, rather than "Skipped".
- The admin site offers the "Export as fixture" action however its URLs are included.

- The identity context processor exposes the portal identity as `identity.portal` instead of `identity.dataset`. A portal template that reads `identity.dataset` should read `identity.portal`.
- The dataset form labels its fields "Cover image", "Licence" and "Data publication", and the dataset list introduces itself as every dataset in the portal the visitor can see, rather than the published ones.
- `Contribution` is named "contribution" in the administration interface rather than "contributor".
- The project and dataset lists share their layout through `fairdm.views.mixins.RecordCardListMixin`.

- The portal developer tutorial builds the sediment cores portal that every guide uses, in four parts. It generates the portal from the portal template, replaces the template's starter sample type with `SedimentSample`, adds `GrainSizeMeasurement`, and ends with a project, a dataset, a sample and a measurement shown in a listing, on the sample's page and in the API. Every block of code on the pages is included from the example, and tests check the values the pages quote.
- The how-to guide "Create a portal from the portal template" is replaced by the first part of the tutorial. The steps for putting a portal on GitHub moved to the deployment guide, and the table of files the template writes moved to the developing and testing guide.

- The portal developer tutorial is finished, in seven parts. Part 5 gives the sediment portal a sample form, a grain size table, a filter set, an administration page and an API serializer of its own. Part 6 gives its home page and sign-in page its own words, theme and a section of its own. Part 7 puts it on a server with the production stack the portal template writes, and ends with the portal answering over HTTPS and `manage.py check --deploy` reporting no errors. Every part now ends with screenshots of what you should see, and tests check the values the pages quote.
- The deployment guide no longer lists the steps of a first deployment, which the last part of the tutorial teaches. It keeps what each part of the server setup is for.

- The Projects and Datasets lists offer the same sorts in the same order: name, date added and recently updated. Records with the same name or date now always appear in the same order, so a page never repeats or skips one.

- A DOI or an IGSN in its DOI form links to doi.org with the value encoded, so a value that holds a space, `?` or `#` opens the right page.

- `manage.py` no longer sets `DJANGO_ENV=development` for you, so an unset `DJANGO_ENV` means production there as everywhere else. The development compose stack sets it, and outside Docker you run `export DJANGO_ENV=development` first.
- The checks for missing portal roles (`fairdm.E500`), development accounts (`fairdm.E501`) and an unusable backup key (`fairdm.E701`) read the database or run `gpg`. They run once when the image's `web` service starts, after `migrate`, with the new `manage.py fairdm_start_checks`, and no longer in every process the portal starts. Like the start-up guard, it ignores `SILENCED_SYSTEM_CHECKS`, so these checks cannot be silenced. A portal that does not use FairDM's image, or a container started with another command, runs that command before it starts serving.
- The container image's user owns only the static files, the uploaded media and the backups. The code, the Python environment and the start steps belong to root. The images run under `tini`, install `libgdal36` in place of `gdal-bin`, and carry a health check for the `web` command. A container that runs the worker or beat disables it.
- `docker-compose.yml` publishes PostgreSQL and Redis on `127.0.0.1` only.
- `FAIRDM_INVITATION_ONLY_SIGNUP` can be set as an environment variable.

- A list's `q` filter is `fairdm.core.searching.RankedSearchFilter` in place of django-mvp's `SearchFilter`. A registered type's own `search_fields` are matched the same way.

- A contributor card's counts of credits ("3 datasets") no longer mark their count and noun as one translatable string, which gettext could not extract.

- The "Ready to publish?" checklist reads its creator, abstract, methods, contact, licence and collection period items from the same requirements an addon is told about. A dataset whose only creators are left out of its citation now shows as missing a creator.

- The testing page explains how to run the browser tests: that they are skipped when Chromium is not installed (and fail in CI), and the commands that install it with its system libraries, in the development image or on your own machine.

- The user documentation is rewritten for the researcher using a portal. It opens with three tutorials (setting up your profile, starting a project, sharing a dataset), followed by guides built around what you want to do, troubleshooting pages headed by what you see, and reference for the contributor roles, access levels, import file columns, metadata formats and API endpoints.

- `fairdm.db.models.Model` no longer includes django-lifecycle's `LifecycleModelMixin`, which none of the core models used. Two things follow for portal models built on it:
  - `@hook` methods stop running unless the model lists the mixin itself, as `class MyModel(LifecycleModelMixin, Model)`.
  - `save()` and `delete()` are no longer wrapped in a savepoint. If your code catches an exception from a record's `save()` or `delete()` inside a transaction (every request is one, with `ATOMIC_REQUESTS`), wrap that call in `transaction.atomic()`, or the transaction cannot run further queries. Projects and datasets keep a savepoint around `delete()`, so catching `PublishedDatasetProtect` or `PublicDatasetsProtect` works as before.

- Projects, datasets, samples and measurements now take their `contributors`, `dataset`, `local_id`, `visibility` and `created_by` fields from shared abstract models, and samples and measurements take their `location`, `location_elevation` and `location_uncertainty` fields from one. The columns do not change. Fields declared on the shared models come first, so the order of fields in forms, admin pages and exports generated from the model changes, with the location fields before `dataset` and `local_id`. What else changes is below.
- A contribution can be filtered by its record on every kind, as `Contribution.objects.filter(sample=sample)`, with `project`, `dataset`, `sample` or `measurement`. Before, only `dataset` worked.
- `local_id` is indexed on samples as it already was on measurements. Upgrading adds two indexes to the sample table (Postgres builds a second one for `LIKE` lookups), and writes to that table wait while they build. `visibility` is indexed on projects through the field, not a separate named index. Projects and datasets name the `created_by` reverse relation `created_projects` and `created_datasets` as before.
- The `dataset` field of a sample or a measurement is described as the dataset the record belongs to, and the help text of `local_id` and `visibility` is the same on every kind that has them. Projects, samples and measurements carry an `IDENTIFIER_TYPES` address as datasets do.
- `Project.VISIBILITY` is removed. Use `Project.VISIBILITY_CHOICES`, the name datasets already used. In Python the old name raises `AttributeError`, but in a template it fails silently: `{% if project.visibility == project.VISIBILITY.PUBLIC %}` is then never true, so search your templates for `VISIBILITY.` and change each one.

- The admin inlines for the descriptions, dates and identifiers of projects, datasets, samples and measurements are all built on `OneRowPerTypeInline`, which you can import from `fairdm.core.inlines` together with `ContributionInline` and `DatasetListFilter`. Each allows one row per type its vocabulary offers. The project inlines for dates and identifiers are stacked like the others, not tabular.
- The project and dataset description and date models no longer carry a second index on `type`, or on projects a second `unique_together` on the related record and type, which the unique constraint already provides.
- `ProjectFactory`, `DatasetFactory`, and the sample and measurement factories create descriptions and dates from one shared implementation. `descriptions=2` and `dates__types=[...]` work as before.
- `Sample.get_inheritance_chain()` and `Measurement.get_inheritance_chain()` come from `fairdm.utils.models.PolymorphicMixin` and work as before. Portal-ID letters are declared once in `fairdm.contrib.CORE_MAPPING`, which the model `uuid` prefixes and the permalink routes read.

- The location code moved from `fairdm.utils.location` to the app `fairdm.location`, which keeps its label and its two migrations: `coverage`, `db`, `forms`, `managers` and `resources`. Nothing stays at the old path, so change `from fairdm.utils.location.forms import LocationField` to `from fairdm.location.forms import LocationField`, and the same for every other module.
- The administration's fixture upload at `/admin/upload-fixture/` answers 403 on a portal that runs in production, and answers 403 to anyone who is not an active superuser instead of sending a role holder to the sign-in page. Its page text can be translated. A portal in development loads fixtures as before.
- The four record models no longer declare `add_contributor`, `modify_contributor`, `modify_metadata`, `can_publish`, `change_project_metadata`, `change_project_settings`, `change_dataset_metadata`, `change_dataset_settings` and the sample `import_data`. A person's rights on a record come from their contribution level, and nothing checked these. `dataset.import_data` stays. A migration in each of `project`, `dataset`, `sample` and `measurement` changes the model options. The permission rows they leave behind do nothing, and `python manage.py cleanup_permissions` deletes them.
- `FairDMTemplateView` no longer sets `template_name`, so a view that names none shows django-mvp's placeholder page instead of `page_view.html`.
- `fairdm.templatetags.fairdm.MyFormatter`, the pint formatter, is now `fairdm.utils.units.QuantityFormatter`. FairDM installs its own formatter when it starts, so every quantity prints the same wherever it is formatted.
- The API viewsets no longer check for a signed-in user a second time inside `perform_create`, `perform_update` and `perform_destroy`. The permission classes answer 401 before them, as the API reference documents.
- `FieldInspector.get_safe_fields()` is gone. The registry's factories ask for `get_default_fields()`, which it only forwarded to.

- The user and administrator documentation now speaks to the reader about their own work throughout, and every tutorial step, label and message in it matches what a running portal shows. The scripts in the API guide and the addresses, filters and status codes in the API endpoints reference have been run against a portal and corrected, and the role permissions and configuration checks the administrator pages state match the current code.

- `portal_id_prefix()` and `CORE_MAPPING` moved from `fairdm.contrib` to `fairdm.core.portal_ids`. Change `from fairdm.contrib import portal_id_prefix` to `from fairdm.core.portal_ids import portal_id_prefix`, and the same for `CORE_MAPPING`.
- The Code Quality check runs import-linter. Its contract stops `fairdm.core` from gaining an import of a `fairdm.contrib` app; the imports it already has are listed and are removed app by app.

- The permission backends are in one module, `fairdm.backends`, and django-guardian is registered once. A portal that sets `AUTHENTICATION_BACKENDS` itself changes three entries:
  - `fairdm.core.permissions.PolymorphicObjectPermissionBackend` becomes `fairdm.backends.PolymorphicObjectPermissionBackend`, which now also answers `manage_organization` on an organisation. Remove `fairdm.contrib.contributors.permissions.OrganizationPermissionBackend`.
  - `fairdm.contrib.contributors.permissions.RecordLevelBackend` becomes `fairdm.backends.RecordLevelBackend`.
  - `fairdm.permissions.PortalRolePermissionBackend` becomes `fairdm.backends.PortalRolePermissionBackend`.

- The autocomplete app moved from `fairdm.contrib.autocomplete` to `fairdm.autocomplete`, because the core's forms and filters are built on it. Change imports such as `from fairdm.contrib.autocomplete.fields import DatasetChoiceField` to `from fairdm.autocomplete.fields import DatasetChoiceField`. A portal that lists the app in `INSTALLED_APPS` itself lists `fairdm.autocomplete`. Its app label, URL names and templates are unchanged.

- The plugin app moved from `fairdm.contrib.plugins` to `fairdm.plugins`, because every record page is built on it. `fairdm.plugins` already re-exported its public names, so code importing from there is unaffected. Change imports from submodules, such as `fairdm.contrib.plugins.access`, to `fairdm.plugins.access`, and a portal that lists the app in `INSTALLED_APPS` itself lists `fairdm.plugins`. The app label, template tags and templates are unchanged.

- The contributors app moved from `fairdm.contrib.contributors` to `fairdm.contributors`, because every record is credited through it and its levels decide who may change a record. Change imports such as `from fairdm.contrib.contributors.models import Person` to `from fairdm.contributors.models import Person`, and a portal that lists the app in `INSTALLED_APPS` itself lists `fairdm.contributors`. The app label `contributors`, its migrations, database tables, URL names and templates are unchanged.
- A migration points stored schedules of the contributors app's tasks, such as the weekly refresh from ORCID and ROR, at the new module path. A running beat scheduler picks the change up without a restart. A task already queued under the old path when you upgrade is not run; the weekly refresh runs again at its next slot.

- The project and dataset overview pages no longer put `activity` or `import_chooser` in their context. The templates get them from template tags that come with the activity and import apps, and the pages look the same. A portal template that overrides `project/project_detail.html` or `dataset/dataset_detail.html`, or their `overview.activity` or `overview.data` block, and reads either value now calls the tag first. For the Recent activity panel, add `{% load recent_activity_tags %}` and then `{% recent_activity project as activity %}`, or `{% recent_activity dataset as activity %}` on a dataset page. For the Import data button on an empty dataset, add `{% load import_tags %}` and then `{% import_chooser dataset as import_chooser %}`. The tag gives `None` to a viewer who may not import.

- Tested with the latest releases of the packages FairDM is built from, including django-literature 0.6.1, django-mvp-accounts 0.6.5 and django-mvp-compliance 0.6.9.

### Removed

- `fairdm.core.forms.BaseForm`, a form base class nothing used. Forms build on `fairdm.forms.ModelForm`.
- `SECURE_BROWSER_XSS_FILTER`, which Django no longer reads.

- `update_or_create_contribution`, `Contribution.starting_level` and the `DEFAULT_ROLES` attribute of projects and datasets. Credit through `Crediting` or `add_to`, which start a person at the view level.

- `fairdm.api.throttling` is now `fairdm.throttling`, with the same classes. A portal that lists them in `REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"]` changes `fairdm.api.throttling.AnonBurstThrottle` to `fairdm.throttling.AnonBurstThrottle`, and likewise for the other three. `DefaultRateMixin` moved there from `fairdm.contrib.autocomplete.throttling`.

- `Contribution.get_update_url()`, which reversed a URL name nothing defines and raised `NoReverseMatch` whenever it was called. A record's credits are edited on its Contributors tab, at `fairdm.contrib.plugins.reverse(record, "contribution-list")`.

- The environment variables `DJANGO_CACHE`, `DJANGO_READ_DOT_ENV_FILE`, `DJANGO_SECURE`, `FAIRDM_ALLOW_PUBLIC_REGISTRATION`, `USE_DOCKER` and `DJANGO_SUPERUSER_PASSWORD`, which FairDM did not read. Django's own `createsuperuser` still reads `DJANGO_SUPERUSER_PASSWORD`.

- The project status **Searching for collaborators** is gone, together with the notice it put at the top of a project's page. Every project that had it is now **In progress**. A project's `status` in the REST API runs from `0` to `3`, and a request that sends `4` is refused with a validation error.

- `fairdm.core.abstract.BaseModel.get_direct_contributors`, `get_affiliated_organizations`, `get_all_contributors` and `get_absolute_url`, and `GenericModel.get_update_url`, which always raised. `get_direct_contributors` matched credits by `object_id` alone and mixed records of different kinds that share a primary key. Project, dataset, sample and measurement still define their own `get_absolute_url`.
- `fairdm.db.models.PolymorphicQuerySet` and `PolymorphicManager`, and the empty module `fairdm.db.managers`.
- `fairdm.core.utils.UUID_RE_PATTERN`, `fairdm.core.utils.CORE_PERMISSIONS` and `fairdm.core.utils.model_class_inheritance_to_fieldsets`.
- The `_metadata` dicts on `Project` and `Dataset`, and `verbose_name_plural` on the sample and dataset app configurations.
- `fairdm.core.apps` (`FairDMCoreConfig`, with its placeholder DOI), `fairdm.core.admin` (`DescriptionInline`, `DateInline`), `fairdm.core.project.serializers` (`ProjectSerializer`) and `fairdm.core.project.receivers`.
- `fairdm.utils.permissions` (`assign_all_model_perms`, `remove_all_model_perms` and `OBJECT_PERMS`), and the three names `fairdm.utils` loaded from it: `fairdm.utils.assign_all_model_perms`, `fairdm.utils.remove_all_model_perms` and `fairdm.utils.OBJECT_PERMS`.
- `fairdm.contrib.import_export.views.DatasetPublishConfirm`, a publish confirmation page that no URL reached.
- The `has_perms` filter and the `has_permission` tag of the `fairdm` template tag library.
- The `edit_url` tag, which reversed a route no URL defines, and the second `plugin_url` tag of the `fairdm` library. Load `plugin_url` from `plugin_tags`.
- `fairdm.contributors.forms.organization` (`OrganizationProfileForm`; the one in `forms.profile` stays), `forms.forms` (`UserIdentifierForm`, `UserIdentifierFormSet`, `AffiliationForm`), `forms.widgets` (`OrcidInputWidget`) with `widgets/orcid.html`, and `forms.contribution` (`PersonCreateForm`, `UpdateContributionForm`).
- `fairdm.contributors.views.PersonCreateView`, `fairdm.contributors.filters.ContributorFilter`, which called a `persons()` that does not exist, and `fairdm.contributors.tasks.detect_duplicate_contributors`.
- The names `fairdm.contributors.utils` re-exported: `CSLJSONTransform`, `DataCiteTransform`, `ORCIDTransform`, `RORTransform`, `SchemaOrgTransform`, `contributor_to_csljson`, `contributor_to_datacite`, `contributor_to_schema_org`, `csljson_to_contributor`, `current_user_has_role`, `fetch_orcid_data_from_api`, `fetch_ror_data_from_api`, `get_or_create_from_orcid`, `get_or_create_from_ror`, `update_or_create_from_orcid`, `update_or_create_from_ror`, `clean_ror`, `contributor_from_orcid_data` and `contributor_from_ror_data`. Import the transforms from `fairdm.contributors.utils.transforms`.
- `fairdm.contributors.models.OrganizationMember` (an alias of `Affiliation`) and `forwards`, and `fairdm.contrib.identity.forms`.
- `Contributor.get_identifier_icon`, `profile_image`, `get_credit_counts`, `get_recent_contributions` and `DEFAULT_IDENTIFIER_ICON`, and `Person.as_geojson` and `Organization.as_geojson`.
- `fairdm.api.serializers.BaseSerializerMixin`, and `default_app_config` in `fairdm.autocomplete` and `fairdm.contrib.collections`, which Django finds without it.
- `FieldInspector.get_all_field_names`, `get_date_fields`, `get_choice_fields`, `get_relation_fields`, `get_text_fields`, `get_boolean_fields`, `get_numeric_fields`, `get_file_fields`, `suggest_widget`, `suggest_filter_type`, `get_default_list_fields`, `get_default_filter_fields`, `group_fields_for_admin` and `get_field_info`, and the class constants `FieldInspector.DATE_PATTERNS`, `STATUS_PATTERNS` and `RELATION_TYPES`, in `fairdm.utils.inspection`.
- `fairdm.contrib.admin.views.superuser_required`, `fairdm.contrib.admin.sites.FixtureUploadForm` (the form is now `fairdm.contrib.admin.views.FixtureUploadForm`) and `fairdm.contrib.admin.sites.CustomAdminSite.upload_fixture_view` (the route is served by `fairdm.contrib.admin.views.FixtureUploadView`).
- `fairdm.plugins.utils.class_to_slug`, `check_has_edit_permission` and `sample_check_has_edit_permission`.
- `fairdm.forms.fields.LatitudeField` and `LongitudeField`.
- The `FAIRDM_CONFIG["home"]` entry, which named dashboard cards that do not exist.
- Templates nothing renders: `layouts/base.html`, `pages/spectacular.html`, `fairdm/plugin.html`, `cards/compact.html`, `cards/large.html`, `forms/widgets/array_select2.html`, `icons/missing_image - Copy.svg`, `api/docs/api_description.md`, `api/docs/dataset_list.md`, `api/docs/project_list.md`, `api/docs/sample_list.md`, `sample/sample_type_detail.html` and `admin/base_site.html`, and the components `c-components.object-card`, `c-link` and `c-project.create-button`.

### Fixed

- Staff accounts that are not superusers are no longer offered the operations dashboard link in the administration index, which they could not open.
- `createsuperuser` asks again when the email prompt is left blank, instead of ending with a traceback.
- Registering the same plugin class twice against one record type stops the portal from starting with the name-clash error, instead of listing the plugin twice.

- `DJANGO_SECURE_HSTS_SECONDS` sets `SECURE_HSTS_SECONDS`. It was declared and never read, so the HSTS lifetime stayed at 60 seconds.
- An `ALLOWED_HOSTS` entry with a leading dot, such as `.example.org`, adds `https://*.example.org` to `CSRF_TRUSTED_ORIGINS` instead of the invalid `https://.example.org`.

- The documentation site shows the current FairDM mark as its browser tab icon instead of an old one.

- Crediting a contributor with `Contribution.add_to`, `Contributor.add_to` or `add_contributor` now applies the same rules as the Contributors tab. A superuser, the account that stands for visitors and a role the record's type does not offer are refused, and nothing is saved.
- Saving a new credit for a superuser, or moving a credit to one, is refused outside debug mode. The check compared the wrong value and never ran. A person made a superuser after being credited keeps their credits, and they can still be edited.
- A contributor who holds credits can no longer be deleted. Delete or move their credits first, or merge the profile into another. An organization people are credited from is deleted once they are credited from another organization or none and it is removed from the record. Before, deleting them left credits that named nobody. Upgrading deletes any credits that already name no contributor.
- The help text of a contributor's configuration and of a person's claimed flag now describes what the field holds.

- Undoing the removal of a credit puts back whether the person is in the citation, and is refused when it is sent to a different record from the one the credit was removed from.

- The sample list's type filter offers the sample types the portal has registered, and nothing else. It listed every model of the `fairdm_core` and `demo` apps, measurement types included, and none from a portal's own apps.

- A record is found by the same fields in its list, in the field that chooses it and in the header search. A measurement is found by its local ID in the list and the header search, a project by its identifiers in the field that chooses a project, and a person or an organisation by an alternative name in the people and organisations lists. A registered sample or measurement type's own `search_fields` are searched by the field that chooses its records, once narrowed to the type, as well as by its list.

- Merging two people no longer reads every stored session to sign the discarded person out, and a failure to copy their object permissions rolls the merge back instead of being logged and passed over.

- Claiming a deactivated profile says the profile is deactivated, not banned. Its audit log reason reads "Person is deactivated (is_active=False)."
- The portal identity's logo fields no longer recommend SVG, which the image field refuses.
- Strings in the registry, the measurement configuration, plugin pages, permission names, the home page, the fixture upload page, the claiming messages and the project deletion guard can be translated.
- Superusers and the anonymous account are left out of contributor lists by django-guardian's `ANONYMOUS_USER_NAME`, rather than a fixed `"AnonymousUser"`.

- A portal generated from the portal template shows its own name in development, the name Copier asked for, instead of "FairDM Demo". The local `.env` now sets `DJANGO_SITE_NAME`, as `.env.example` already did for production.

- A plugin whose view names a model of its own now finds its object through that model instead of the record type it is mounted on.
- Registering two plugins with the same name on one record type now names both plugins and the record type in the error.

- A measurement type built on `BaseMeasurementConfiguration` can supply its own `table_class`, `form_class` or `filterset_class` without resetting the base's field list to `None`; the other components still carry the fields every measurement has.
- A type's display name and description default to its model's verbose name. A measurement type is no longer named "Measurement", and the description no longer reads "Configuration for <Model>".
- `fairdm.E501` also reports `regular.user2@example.com`, which the demo's seed data creates with the published password.

- A published dataset can no longer be deleted, public or private. Its delete page says why and offers no way to confirm, the REST API answers `409` with the reason, and the administration interface offers no delete for it. A project that holds a published dataset cannot be deleted either, and its delete page names the published datasets. An unpublished dataset is deleted as before. The refusal is the `fairdm.core.dataset.models.PublishedDatasetProtect` exception, raised before any dataset is deleted, however the deletion is reached.

- A production portal now stops with an error naming the addon when an addon cannot be imported, defines no `__fdm_setup_module__`, or has a setup module that cannot be found. Before, it logged a line and started without the addon. A portal run with `DJANGO_ENV=development` still logs a warning and skips it.
- `manage.py show_config SETTING` names `portal settings module` for a setting your settings module assigned or changed after `fairdm.setup()`, instead of naming the layer before it.
- `fairdm.setup()` no longer replaces the `__file__` of your settings module.
- `manage.py cleanup_permissions` no longer deletes the permissions of proxy models or the ones django-adminactions creates. It takes a new `--dry-run` option that lists the stale permissions and deletes nothing. A dry run can still create a content type the database lacks.
- Several web containers that start at once no longer run the same migrations at the same time. The image's web start runs the new `manage.py migrate_locked`, which takes a PostgreSQL advisory lock around `migrate`.
- The wheel no longer contains the `demo` project.
- Clearing the cache no longer empties the Celery task queue. The cache keeps the database in `REDIS_URL`, the broker uses database `1` and the results database `2`. Set `CELERY_BROKER_URL` or `CELERY_RESULT_BACKEND` to use other addresses.

- `generate_fake_data --clear` works in a database that holds a published dataset. It unpublishes every dataset in the same transaction before deleting, where it used to fail with `PublishedDatasetProtect` and roll back the whole clear.

- A loop of three or more samples, such as A as a child of B, B of C and C of A, is refused when the last link is saved. Only a direct loop between two samples was refused before.

- The `unit` filter returns a value that is neither a string nor a unit unchanged, instead of raising `UnboundLocalError`.

### Security

- Markdown rendering keeps only the tags, attributes and link schemes in `ALLOWED_HTML_TAGS`, `ALLOWED_HTML_ATTRIBUTES` and `ALLOWED_URL_SCHEMES`. By default images and plain `http:` links are removed, so a description can no longer load an image from another server or link off HTTPS. Add `img` to `ALLOWED_HTML_TAGS` and its attributes to `ALLOWED_HTML_ATTRIBUTES` to allow images again.
- The `unit` filter returns plain text, and the quantity field widget no longer marks it safe, so a unit symbol is escaped in the unit list instead of inserted as HTML.
- A form's `Meta.help_text` is escaped before it is shown above the fields. To keep markup in it, pass it through `mark_safe`.
- The base images are rebuilt from the newest Python and operating-system packages and published as a patch release every Monday, and an image release is refused while the runtime image has a CRITICAL or HIGH vulnerability that has a fix.
- Breaking for portal images: the base images no longer contain pip. It was never used, since uv installs every package, and it carried old copies of msgpack, urllib3 and setuptools with known vulnerabilities. A portal Dockerfile that runs `pip install` installs with `uv pip install` or `uv sync` instead.

- **A plugin page refuses a record it cannot look up.** An error raised while a plugin page looks up its record now propagates, and a page mounted on a record type whose `get_base_object()` finds no record answers 404. Until now any such error was treated as "no record", the visibility check let a missing record through, and the page opened. Nothing FairDM ships raised one, but a portal's own plugin could. A page mounted on no model still opens without a record.

- Upgrade sqlparse to 0.6.1, which fixes GHSA-xmww-55xg-h3vc in its output filters.

- The site search refuses a visitor who is not signed in once they pass its limits, and runs no search. The results page at `search/` allows 30 searches a minute and answers `429 Too Many Requests` with a `Retry-After` header. The search dialog's results allow 120 requests a minute, as the dialog asks again while a person types, and say in the dialog when to try again. Both share a limit of 1000 a day. The rates are the `search_anon_burst`, `search_panel_anon_burst` and `search_anon_day` entries of `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`. A signed-in person is not limited.
- An API caller who is not signed in may ask for at most 100 records a page. `FAIRDM_API_ANON_MAX_PAGE_SIZE` sets the cap, and `FAIRDM_API_MAX_PAGE_SIZE` still applies to everyone when it is lower.

- A production portal stops with the new check `fairdm.E802` when a control-room settings dictionary it assigns leaves out `REQUIRE_SUPERUSER: True` and names no `ALLOWED_GROUPS`. The control-room package's own default lets every staff account in, and assigning a whole dictionary dropped FairDM's rule without any message.

## [v0.11.0] - 2026-12-21

### Fixed

- **The People list no longer offers Active and Staff filters, and its City and Country filters work.** Anyone could list staff or deactivated accounts with them. City and Country looked for fields an affiliation does not have, and answered a server error. They now match the city and country of the organisation a person is affiliated with. Every filter is a toolbar dropdown: City, Country (a searchable list with flags) and Affiliation (an organisation search). Affiliation carries the organisation's public `uuid` in the address. The Organizations list gets City and Country dropdowns the same way.
- **An organisation's card counts only credits on records anyone may see, and only its current members.** Private records no longer show up in the counts, and people whose membership has ended or is pending are no longer counted as members. `Contributor.get_credit_totals()` now counts public records only.
- **A list's record filter keeps its choice after the list redraws, and shows the chosen record by name.** Record fields take `search_in_list = False` for a control that is its own search box, and a field whose `to_field_name` is not the primary key now draws the records chosen in it.
- **A missing or broken image is logged.** FairDM's templates draw thumbnails with a new `thumbnail_url` filter in the `fairdm` library. Where the image file is missing or cannot be read, it leaves the image out, as before, and now logs a warning naming the file, and so does the avatar resolver. In development, where `THUMBNAIL_DEBUG` is on, the page still stops with the error. `fairdm.contrib.contributors.utils.get_contributor_avatar`, which nothing called and which raised on a missing file, is removed.

### Security

- **`generate_fake_data` refuses to run outside development.** On any environment but `development` it stops with an error before it creates or deletes anything. Until now it ran anywhere, and with `--clear` it deleted every person and organisation in the database, real accounts included.
- **The Security Scan check fails when a locked dependency has a known vulnerability with a published fix.** It is a required check on every pull request, release pull requests included, so a release cannot merge while the lock carries one. Vulnerabilities with no fix yet, and bandit's findings, are listed in the job summary and do not fail it. Until now neither scanner could fail the check.

- **Only a superuser changes the email address of, or merges away, a person somebody can sign in to.** A Community Manager or Portal Administrator sees the email address and the email address list read-only on such a person in the administration, and anything they post to them is ignored. The merge page refuses to discard such a person for anyone but a superuser and returns to the person's page with a message, and `merge_persons` raises `ClaimingError` when `initiated_by` may not discard the person. A person counts as somebody's account when they are a superuser or staff member, are claimed, have signed in, have a password or have a connected sign-in such as ORCID, whether or not the account is active now (`Person.holds_an_account()`). Profiles nobody can sign in to are edited and merged as before. Until now these roles could change the address of, and merge away, any account, superusers' included.
- **FairDM requires Django 6.0.11 and Django REST framework 3.18.2.** Earlier releases have published security fixes a portal installing FairDM could otherwise go without: Django 6.0.10 and 6.0.11 fix nine vulnerabilities, among them a SQL injection through `range` and `in` lookups (CVE-2026-132092), and Django REST framework 3.18.2 fixes three (CVE-2026-114136, CVE-2026-114137, CVE-2026-114138). Update Django and Django REST framework in your portal's lock file.
- **A plugin page never opens a project, dataset, sample or measurement its reader may not see.** The record's visibility is applied before the plugin's own `check` and `permission`, and a reader who may not see the record is answered 404. Until now a plugin that stated no rule, or `check = True`, served private records to anyone who had the address, and the starter plugin in the documentation did exactly that. The rule is public as `fairdm.plugins.record_is_visible`. The plugin how-tos read related records through `visible_to(request.user)`.
- **Breaking for upgrades: a production portal refuses to start unless email verification is mandatory and it can send email.** `ACCOUNT_EMAIL_VERIFICATION` other than `"mandatory"` stops the start with `fairdm.E800`. The SMTP backend with no `EMAIL_HOST`, or Django's console, dummy, file or in-memory backend, stops it with `fairdm.E801`. Development settings are unaffected. Before upgrading, set `EMAIL_HOST` and the other `EMAIL_*` variables the deployment guide now lists, and remove any assignment of `ACCOUNT_EMAIL_VERIFICATION`. Until now a portal deployed as the guide described started with no mail server, so sign-up and password reset failed, and nothing stopped a portal from turning verification off.
- **Breaking for upgrades: a production portal refuses to start until it is told how many proxies stand in front of it.** Set the new `NUM_PROXIES` environment variable, `0` when nothing stands in front of the portal, or assign `REST_FRAMEWORK["NUM_PROXIES"]` in the settings. The check `fairdm.W601` is replaced by `fairdm.E601`, which stops a production start and also refuses `None`; remove `fairdm.W601` from `SILENCED_SYSTEM_CHECKS` if you added it. Until now the check was a warning under `check --deploy` only, so a portal deployed without the count let a caller avoid the API and search limits by sending a different `X-Forwarded-For` header on every request.
- **Only a Community Manager or a superuser merges people and sends invitations.** The Users list no longer offers the two actions, and the merge page refuses, to a Portal Administrator or a staff member who holds the permission to change people without the Community Manager role. A Portal Administrator who needs them is given the Community Manager role as well.
- **A Portal Administrator gives people the four portal roles and no other group.** For anyone but a superuser, the **Groups** field on a person's page offers only the shipped roles, and a group the portal made for itself, which can hold any permission, stays as it was when the page is saved. `PortalRoles.groups()` returns the shipped roles' groups.
- **An Excel or OpenDocument file is refused when all of its parts together unpack larger than the limit, not only its first sheet.** A workbook's shared strings and styles are read whole beside the sheet, so a small upload could unpack to hundreds of megabytes inside the web request. `FileReader.SHEET_ENTRIES` is removed.
- **The People import in the administration finds a row's person by `uuid` or ORCID iD only.** An `id` column no longer picks the person, so a row cannot reach a claimed person that way and overwrite their name.
- **Signing in with an ORCID account that is already connected to a person signs that person in.** Until now, when an unclaimed profile also held the iD, the sign-in moved the ORCID account to that profile and claimed it, so the person lost their ORCID sign-in and the profile became an account under their control.
- **A sign-up with the address an unclaimed profile was credited under takes the profile over only once the address is proven.** The profile gets the password chosen at sign-up when the emailed code is entered, not before, and with `ACCOUNT_EMAIL_VERIFICATION` other than `"mandatory"`, as in development, the profile is not taken over at all. Until now the password was written onto the profile at once, and without mandatory verification the visitor was signed in as the profile, with its access, without proving they held the address.
- **A Community Manager cannot approve or decline their own profile claim.** `Reviewing.approve_claim` and `decline_claim` refuse a claim the deciding person filed, and another Community Manager decides it. Until now a Community Manager could approve their own claim to a profile that matched their name and take over its records.

### Changed

- **The documentation is built on every pull request, and a warning fails the build.** Until now it was built only on `main` and for releases, and its warnings were never shown: the test settings it loads turn logging off, which silenced Sphinx too. The build now turns logging back on, and the broken links, missing anchors and duplicate headings it then reported are fixed. A builtin class in a signature, such as `type[Model]`, is no longer linked to an unrelated `type` field elsewhere in the API reference.
- Update fairdm-docs to 0.0.3 and sphinx-daisyui to 0.4.0.
- **Pages load FairDM's own Tailwind build, `css/fairdm-tailwind.css`, in place of django-mvp's prebuilt stylesheet.** django-mvp-tables 0.4 and django-literature 0.5 ship no stylesheet and add their rules to a project's build instead, so without it every table lost its layout. The build holds every class django-mvp's prebuilt stylesheet has, so a portal's own templates keep their look. A portal that overrides the `styles` block of `base.html`, `mvp/error_base.html` or `mvp_accounts/entrance/base.html` and calls `{{ block.super }}` gets the new stylesheet with no change.
- **Requires django-literature 0.6**, up from 0.5. The requirement is now `>=0.6.0,<0.7.0`. The lock file moves to django-literature 0.6.0, django-mvp 0.52.1, django-cotton 2.10.0 and django-mvp-accounts 0.6.4

### Fixed

- **A portal runs its background tasks on FairDM's Celery application without a module of its own to load it.** FairDM now loads the application when Django starts. A portal built from the tutorial ran every task on Celery's unconfigured default, so in development, where tasks should run at once, an uploaded import answered with a server error and stayed at "checking".
- **A merge leaves the survivor's account as it was, and keeps what both people held.** Merging two profiles nobody has claimed leaves the survivor unclaimed, and merging into a deactivated account leaves it deactivated. Where both people are credited on one record, the remaining credit holds the roles of both and is named in the citation when either was. Where both belong to one organisation, the remaining affiliation takes the higher membership, so an owner stays the owner. The survivor's primary affiliation and primary email address stay primary, and the address the discarded person was credited under becomes an unconfirmed address of the survivor. `merge_persons` refuses to discard a person who holds a portal role or has an organisation request waiting. Until now the survivor was always marked claimed and active, which stranded merged ghost profiles and lifted deactivations, and the discarded person's roles on shared records and organisation ownership were lost.
- **A sample or measurement type with a quantity field answers through the API.** Its list and record endpoints returned a server error for any `QuantityField` or `DecimalQuantityField`. A quantity is now returned as `{"value": 35.14, "unit": "m"}`, in the field's base units, and accepted in the same shape in any unit the field allows. The API schema describes it.

## [v0.10.0] - 2026-12-14

### Changed

- **DataCite JSON gives a record's page as `url`, a project's JSON-LD gives its creators and publisher, and a measurement's JSON-LD is a `Dataset`.** The DataCite JSON of a project, dataset, sample and measurement carries its page address as `url`, beside the permalink related identifier. A project's JSON-LD gives `creator` and `publisher` by the rules its citation uses, and everyone else credited as `contributor`. A measurement's JSON-LD is a schema.org `Dataset` with its measurement type as `measurementTechnique` where it was a `Thing` with `additionalType`; a sample stays a `Thing`.
- **A record's JSON-LD and DataCite give its address, its people's identifiers and the records around it.** Every kind's JSON-LD carries its page address as `@id` and `url`. A dataset's, sample's and measurement's JSON-LD names its creators and other contributors with their ORCID iD or ROR ID and affiliation, its publisher, the project or dataset it belongs to as a node with an `@id`, and a sample's or measurement's location. A dataset's DataCite names its project with `IsPartOf`, and a measurement's names its sample with `IsDerivedFrom`, each only for a reader who may open it. `jsonld.project_data` and `jsonld.contributor_data` now take the request, and `jsonld.creators_of` is replaced by `jsonld.people_of`.
- **The schema.org description in a sample's and a measurement's page head is there now.** Every record page carries one, where only projects, datasets, people and organizations had it. A sample's and a measurement's names its type and its dataset and carries no measured value.
- **A dataset's published DataCite XML is the dataset's DataCite XML format, in schema 4.7.** The publisher is the name of the current site, where it was the portal's identity page name. The publication year is the year the dataset's citation gives, where it was the day the XML was written. A dataset with no DOI has its permalink as the identifier, with the type `URL`, where it had none. The `publishing/datacite44.xml` template and its `publishing/datacite/contributor.xml` partial are removed, so a portal that extended them has no template left to extend. See [Publication and DOIs](docs/users/guides/publication.md).
- **`fairdm.core.project.transforms.to_json_ld`, `ProjectSchemaOrgTransform` and the dataset overview plugin's `get_schema_org` are removed.** Use `fairdm.contrib.formats.writers.jsonld.project_data` for a project's schema.org description and `fairdm.contrib.formats.writers.jsonld.JsonLd(overview, page).describe()` for a dataset's, a sample's or a measurement's. The citation text address now answers with the content type `text/x-bibliography; charset=utf-8` where it answered `text/plain`. `get_api_url()` on a record returns `None` where it raised `NoReverseMatch` for a class with no API route.
- **A community manager's Requests to review page lists the newest profile claim and invitation answer first.** An organization a person can manage is found by a link, and its row shows its registry ID in place of its other names.
- **The Community menu lists "Manage an organisation" after Team, for anyone signed in, and "Requests to review" after it.** The home page's Finish onboarding card asks for the ORCID iD before where the person works.
- **Breaking for upgrades: a production portal keeps its uploaded files and its backups on S3, and
  refuses to start without a bucket.** The production settings no longer fall back to the local
  disk: `STORAGES["default"]` and `STORAGES["dbbackup"]` are S3 storages whatever the `S3_*`
  variables hold, and a production portal with no `S3_BUCKET_NAME` stops at start-up with the new
  `fairdm.E702`. Backups go to the media bucket under `backups/`, or to `BACKUP_S3_BUCKET_NAME`
  when it is set. A portal that kept its files on a volume copies them into the bucket and sets the
  `S3_*` variables; the database does not change. See
  [Move a portal's files and backups to S3](docs/portal-developers/how-to/move-a-portals-files-and-backups-to-s3.md).
  A portal that needs other storage assigns `STORAGES` in its own settings. `fairdm.W700` now only
  reports a portal whose own settings keep production backups on the local disk. Development keeps
  media and backups on the local disk. See
  [Deployment](docs/portal-developers/guides/deployment.md)
  and [ADR 0053](docs/adr/0053-a-production-portal-keeps-its-files-and-backups-on-s3.md).
- **FairDM requires django-mvp 0.48, django-mvp-tables 0.2, django-mvp-accounts 0.6, django-mvp-charts 0.3.7, django-mvp-community 0.1.10, django-mvp-compliance 0.6.5 and django-literature 0.4.4.** Update them together. django-mvp-accounts 0.6 keeps the `api` extra.
- **The Samples and Measurements tables fill the page under the app header.** The record tabs of a dataset, project, person and organization, and the portal's sample and measurement listings, draw the table edge to edge on a white ground, with no card around it. A template of your own that extends `collections/listing.html` or `record_lists/records.html` overrides the blocks of `table_view_fill.html`.
- **A row of tabs, one for each type, replaces the type menu above a listing.** Every registered sample type, or measurement type, has a tab with its number of records in a badge, and the tab of the type shown is marked. Choosing one swaps the page in place. A type that holds no records has a tab too, with a count of 0, and its table says "No <type> here yet". A record's Samples and Measurements tabs always answer 200 for a registered type, so a project's or contributor's tab no longer answers 404 for a type only a private dataset holds. There is no title bar: the export menu, and on a dataset's tab the Import button for a person who may import, sit in the toolbar. The `<c-list.type-heading>` component is removed, and so is FairDM's own `<c-tabs>` component. Use django-mvp's `<c-tabs>`, and `<c-list.type-tabs>` for a row of type tabs.
- **A record's Samples and Measurements tabs show the same table as the portal's listing of that type.** The tab no longer takes the dataset icon column out of a dataset's own tab, and a project's or contributor's tab no longer leads with separate dataset and sample columns. A measurement's sample is linked only where the viewer may open it, and the cell reads "Unpublished" otherwise. `SampleColumn` is removed. The dataset filter is still left out of a dataset's own tab and its toolbar.
- **The Import button on a dataset's tab opens the import page of the type shown.** The dialog that lists the kind's types now appears only where no type of the kind is registered.
- **A registration's `search_fields` are searched as well as the name, not instead of it.** Every sample is searched by its name, local ID and UUID, and every measurement by its name and UUID. A registration that listed `search_fields` now also finds records by name, local ID and UUID. One that repeated `name` in the list can drop it. `ModelConfiguration.get_search_fields()` returns the base fields followed by the registration's.
- **`SampleFilterMixin` declares the common filters of every sample type.** Its `status`, `dataset`, `q`, `description`, `date_after` and `date_before` filters moved from `SampleFilter`, which now declares only `polymorphic_ctype`. A filter set of your own built on the mixin gets them with no change. One that copied them from `SampleFilter` can drop the copies.
- **The Samples and Measurements tables draw `toolbar_filters` in their toolbar and the other filters in the filter panel.** `SampleFilterMixin` names `q`, `status` and `dataset`, and `MeasurementFilterMixin` names `q`, `dataset` and `sample`. A filter set of your own that sets `toolbar_filters` overrides them.
- **A generated filter set has no `name` filter.** The search already covers the name, so a registration that listed `name` among its filter fields gets one search box and not a second text box.
- **The tables pin the dataset column and show coordinates to five decimal places.** The dataset icon and the name stay in view while a wide table scrolls sideways. Latitude and longitude read like `41.90000`. The files the export menu writes keep the stored values.
- **A table view's filter fields have ids that start `id_filter_`.** A stylesheet or script that selects a filter field by its `id_<name>` id selects `id_filter_<name>` now.
- **A template that extends `table_view.html` overrides different blocks.** `page.summary`, `page.side`, `page.panel`, `page.actions`, `page.footer`, `page.controls`, `page.filters`, `page.refinements`, `page.header`, `page.eyebrow`, `page.heading`, `page.lead`, `page.info` and `page.content-wrapper` are gone, and `page.title` is empty. Override `page.title_bar`, `page.toolbar`, `page.pager`, `page.table` or `page.table_container`. Buttons beside Add go in the `actions` slot of `<c-mvp-tables.table.title-bar>`, and buttons before Filters go in the `actions` slot of `<c-mvp-tables.table.toolbar>`. `<c-mvp-tables.toolbar>` is removed. See [Base views](docs/framework/reference/base-views.md).
- **A table view takes `table_fit` and `table_filters_as`, and `template_name = "table_view_fill.html"` draws the table straight on the page.** `FairDMTableView` no longer needs a template of its own, since the default page draws the table.
- **A card header takes its badges in its default slot and its end-aligned content in `end`.** In a portal's own templates, `<c-slot name="badges">` on `<c-card.header>` and `<c-modal.header>` is removed (put its content directly inside the header) and `<c-slot name="actions">` becomes `<c-slot name="end">`. A link card takes `href` and `label` on `<c-card>` and no longer takes `href` on its header. The `mvp-card-*`, `mvp-modal-*` and `mvp-box-layout` classes are removed.
- **django-mvp no longer draws a dock, so FairDM draws its own.** `MobileFooterMenu`, `DockMenu`, the `"dock"` renderer, `layout.dock` and `<c-mvp.dock.item>` are removed from django-mvp. FairDM's `base.html` fills `{% block app.dock %}` with `<c-app.dock />`, and the dock's items are `<c-app.dock-item>`, which takes the same `section`, `active`, `current-icon` and `toggle` attributes `<c-mvp.dock.item>` took. A portal that overrides `cotton/app/dock.html` should use it, or daisy-cotton's `<c-dock.item>`. `layout.navbar.mobile.sidebar_toggle` is `False`, because the dock carries the sidebar's button.
- Update django-flex-menus to 0.4.7 and fairdm-docs to 7ede0db.
- The profile edit forms take the same rule for links as the setting-up step: `https://` only and
  at most three links, with more already stored kept. The website field takes `https://` only too.
- The home page's setting-up card, the setting-up steps' tab titles and navigation name, the
  Your identity page's wording and its sign-in links, and the organization search results on the
  manage-an-organization pages read as in the approved onboarding design.
- After confirming a profile, the home page's setting-up card stays while there is no linked ORCID iD,
  no organization and no answer that the person works independently, and no longer asks to confirm
  again.
- A record tab or listing gives a registered table its rows as a `TableQuerysetData`, not a
  queryset, so a table cannot call `select_related()` or `prefetch_related()` on `data` in its
  `__init__`: add the related records to the model's queryset instead, as
  [Load related records for a table](docs/framework/guides/templates-and-components.md)
  describes. The tab keeps the table's own `Meta.exclude` beside the columns it hides itself, and
  a table that leaves out `name` is led by the dataset only.

### Added

- **Every record page offers its metadata in other formats.** A Metadata button in the header of a project, dataset, sample, measurement, person and organization page opens a viewer with a tab for each format the record has: JSON, JSON-LD, DataCite JSON, DataCite XML, and the citation as text, BibTeX and RIS. Each tab shows the text its own address serves, with its media type, a link to the format's specification, and Copy, Open and Download. A page address ending `#metadata-<key>` opens the viewer on that format, and `#cite` on the citation. A person and an organization have no DataCite XML or citation. See [How to read a record's metadata in another format](docs/users/guides/metadata-formats.md).
- **A record's API address gives the record in any of its formats.** Add `?format=<key>` or send the format's media type in `Accept`, and the record's address answers with that format. The same address now exists for the samples and measurements of every registered type. A record's page redirects with `303 See Other` to the format's address when asked for one by `?format=` or `Accept`, and every page answers with a `Link` header naming the formats it has. See [How to read a record in another metadata format](docs/users/guides/metadata-formats.md).
- **A portal adds a metadata format with `fairdm.contrib.formats.registry.formats.register`.** A `MetadataFormat` names the format's key, media type, family, the kinds of record that have it, a writer and, optionally, `spec_url`, the address of its specification. The format then appears in the viewer, on the record's API address and in the page's `Link` header. See [A format of its own](docs/portal-developers/guides/the-api.md#a-format-of-its-own).
- **`S3_ENDPOINT_URL` points file storage at an S3-compatible provider other than AWS.** It sets
  `AWS_S3_ENDPOINT_URL`, so a hosted provider or a store such as SeaweedFS run beside the portal
  holds the media and the backups. See [Settings](docs/portal-developers/reference/settings.md#s3_endpoint_url).

### Fixed

- **A sample's and a measurement's DataCite JSON and XML give their location and their dataset.** A sample or measurement with a location of its own has it as a `geoLocationPoint` in `geoLocations`, and a measurement with none gives none rather than its sample's. Both name their dataset with a related identifier whose relation type is `IsPartOf`, by its DOI where it has one and else by its permalink.
- **Development writes backups to the directory in `BACKUP_DIR`.** The development settings
  replaced `STORAGES` without a `dbbackup` storage, so backups were written into the media
  directory. They now go to `BACKUP_DIR`, or to `backups/` beside the project when that is empty.
- A record's tabs no longer fail when its registered table leaves out the `name` column.
- A dataset's DataCite XML validates against the 4.4 schema on `language`, `publisher` and
  `identifier`: the language is left out when none is known, the DOI is written as the identifier
  and the publisher is the portal's own name.

### Removed

- **The Cite button and the Cite card on a project, dataset, sample and measurement page.** The Metadata viewer holds the citation as Text, BibTeX and RIS, and a link to `#cite` opens the viewer on the citation. The `overview.cite` block stays and is empty, so a template that names it keeps working; a template that fills it draws what it wrote. `<c-overview.cite>` is removed. A portal that used it renders its own panel from the record's `citation["work"]`.
- **The "For machines" section of the fact sheet, and the REST API button on a person's and an organization's page.** The Metadata viewer shows the record's API address with the JSON tab and offers every format as a download. `<c-overview.sheet>` no longer takes `api_url`.
- **`RecordOverviewPlugin.get_citation_formats` and `get_citation_address`, the `formats` entry of the overview's `citation` context, and `fairdm.core.citation.FORMATS` and `CitationFormat`.** The citation formats are the `text`, `bibtex` and `ris` entries of `fairdm.contrib.formats.registry.formats`. Read a citation in one of them with `fairdm.contrib.formats.writers.citation.written(citation, key)`. Give the address of a format with `fairdm.contrib.formats.addresses.format_address(record, format)`. The files at `<record>/cite/<format>/` are served as before.
- **The "Has image" filter of the sample tables.** `SampleFilterMixin` no longer declares `image`, so a request with `?image=true` no longer narrows a sample list, and a portal's filter set that named `image` in its fields must drop it.
- **FairDM's `<c-tabs>` and `<c-tabs.tab>` components, `<c-list.type-heading>` and `SampleColumn`.**

## [v0.9.0] - 2026-12-04

### Changed

- **FairDM requires django-controlled-vocabularies 0.4.1 or a later 0.4 release.** The release lets one concept field take concepts from several vocabularies, keeps fetched vocabularies between `sync_vocabularies` runs, and no longer marks a concept widget's select `required` in the browser.
- **FairDM requires django-mvp-forms 0.11.3 or a later 0.11 release.** The release renders a controlled vocabulary's concept fields with the vocabulary package's own form widgets and adds country controls.
- **The dataset and project lists keep the search, the sort and the Filters button on one row, and every filter in a panel.** The panel opens from the side at every width, rather than standing beside the list on a wide screen. The licence filter and the project status filter move into it. Both lists are one step narrower (`PageWidth.MEDIUM`) and carry the `record-list` class. The lists inside a record, a contributor's Projects and Datasets tabs and a project's Datasets tab, take the same layout. See [Datasets](docs/users/guides/datasets.md) and [Projects](docs/users/guides/projects.md).
- **Every project and dataset list opens with a sentence saying what it shows there.** The portal's lists, a person's and an organization's Projects and Datasets tabs, and a project's Datasets tab each have their own, and on your own profile the sentence speaks to you. See [Your profile](docs/users/guides/your-profile.md).
- **A list at the top of the navigation draws no breadcrumb trail.** Its one step only repeated the page's title. `FairDMListView.get_breadcrumbs()` returns an empty list there.
- **The landing page draws no sidebar for a visitor who is not signed in.** See [Home](docs/users/index.md).
- **A record's active tab underline sits on the header's bottom line.**
- Update django-mvp to 0.45.4 and django-mvp-layout to 0.4.1.
- Update fairdm-docs to 0.0.2 and sphinx-daisyui to 0.3.0.

### Removed

- **The dataset list's Description Type and Date Type filters.** `DatasetFilter` no longer has `description_type` or `date_type`. `ConceptTypeFilter` is still available for a filter set of your own.

## [v0.8.0] - 2026-12-03

### Added

- **The review page keeps a readable width, and its answers part reads as designed.** The three parts stop at 56rem on a wide screen through the new `ob-stack--page` class. An answer's buttons read **Withhold their name**, **Keep as it is** and **Dealt with**, its answer in lower case, the day as `2 Dec` and the reason as **Didn't take part**, **Took part, wants no name shown** or **Something else**. See [Review requests](docs/users/guides/your-profile.md).
- **`seed_review_requests` seeds every state of the review page, and a users' guide page explains it.** In development it gives `community-manager.user@example.com` a claim by name where the claimant has a verified address at the domain of an organization the profile is credited at, one where the claimant has none, a request to manage an organization nobody manages, and two answers to an invitation, one asking not to be listed and one saying it isn't them. Running it twice leaves the same data. [Reviewing requests as a community manager](docs/users/guides/your-profile.md) describes the page and each button. The setup steps reference now says a claim is decided on the review page and not in the administration. See [Review requests](docs/framework/reference/review-requests.md) and [Management commands](docs/portal-developers/reference/management-commands.md).
- **A person's name and personal details can be withheld and restored.** `Withholding(person).withhold(by)` moves the name, first and last names, other names, biography, links, image reference, synced registry data and personal identifiers into a new `WithheldProfile` and leaves the profile with the placeholder "Name withheld" (`WITHHELD_NAME`), so every page, list, search, citation, citation download, API response and metadata export names the person that way while the credits stay. `restore()` puts the details back, and refuses, changing nothing, when an identifier's value is now held by another profile. Withholding is refused for a profile somebody can sign in to and for one already withheld. `join_profile` and `merge_persons` refuse a withheld profile with a `ClaimingError`, `find_duplicate_candidates` and `detect_duplicate_contributors` leave it out, and the ORCID and ROR sync reads the contributor again under a lock and saves nothing when its identifier is gone. It adds a migration, `contributors.0032_withheldprofile`, and a read-only admin that never shows the details. See [Contributor models](docs/framework/reference/person.md) and [Profile claiming](docs/framework/reference/profile-claiming.md).
- **A community manager withholds a name, keeps a profile or deals with an answer on the review page.** Each invitation answer nobody has reviewed shows the profile, what the person answered, who credited them, when, why they objected and what they wrote. An objection offers **Withhold their name**, which withholds the profile's name and details, and **Keep as it is**, which changes nothing. An answer "this isn't me" offers **Dealt with**, which changes nothing. Each records who reviewed the answer and takes it off the list, and an answer reviewed in the meantime shows that it is decided and changes nothing. A profile somebody can sign in to cannot have its name withheld. `Reviewing.withhold`, `keep` and `deal_with` are the new methods. See [Review requests](docs/framework/reference/review-requests.md).
- **`Reviewing.decide_request` decides a request to manage an organization that goes to the community.** `Reviewing(by).decide_request(request, approve)` makes the person the owner of an organization with no owner and an administrator of one with an owner, or declines the request with no reason, and records who decided and when. A request that goes to the organization's managers, or one already decided, raises `ReviewRefused` and changes nothing. `Managing.approve_request` and `decline_request` take a `decider` that defaults to the managers, and `Managing.awaits_managers` is now `Managing.awaits(request, decider)`. See [Review requests](docs/framework/reference/review-requests.md) and [Managing](docs/framework/reference/managing.md).
- **A community manager approves or declines a request to manage an organization on the review page.** Each request that goes to the community shows the person, the organization, their position, their note and that they have no email at the organization's domains. **Approve** makes the person the organization's owner when it has none and an administrator when it has one, and **Decline** grants nothing and takes no reason. A request decided in the meantime shows that it is decided and changes nothing. See [Review requests](docs/framework/reference/review-requests.md).
- **A community manager joins or declines a profile claim on the review page.** Each waiting claim shows the claimant and the profile side by side with their ORCID iDs, organizations and emails, the profile's public credits, the claimant's comment and a success alert for every verified email the claimant has at an organization the profile is credited at. **Join the profiles** joins the profile to the claimant, and **Decline** reveals a reason that is emailed to the claimant. A claim decided in the meantime shows that it is already decided and changes nothing. `DeclineForm` is the new form, and `c-onboarding.claim-side` and `c-onboarding.evidence-alert` the new components. See [Review requests](docs/framework/reference/review-requests.md).
- **`Reviewing` decides a profile claim.** `Reviewing(by).claim_sides(claim)` gives what a community manager weighs: each side's ORCID iD, organizations and verified emails, the profile's credits as `credits_of` lists them, and the evidence, a verified email of the claimant at the domain of every organization the profile is affiliated with or credited at. `approve_claim(claim)` joins the profile to the claimant through `join_profile` and approves the claim with who decided and when, and `decline_claim(claim, reason)` declines it and leaves the profile as it is. Both email the claimant when the decision commits, naming the reason of a decline when one was given, and a mail failure is logged and leaves the decision standing. A claim already decided, or a profile that is gone, claimed or has signed in since, raises `ReviewRefused` with a sentence to show, and the claim stays as it was. `join_profile` now refuses an unclaimed profile that has signed in, with the same message as a claimed one.
- **A community manager opens one page of what waits for them.** **Requests to review** in the Community menu (`onboarding:review-requests`, at `review/requests/`) is shown to active Community Managers only and lists, each with a count, the profile claims that match by name only, the requests to manage an organization that go to the community, and the invitation answers "this isn't me" and "don't list me" nobody has reviewed. A visitor is sent to sign in, and anyone else gets a 403, a superuser in no group included. `ProfileClaim.objects.waiting()`, `Invitation.objects.waiting()` and `OrganizationRequest.objects.waiting_for(decider)` return what waits, oldest first, and `ProfileClaimFactory` and `InvitationFactory` build test rows. See [Profile claiming](docs/framework/reference/profile-claiming.md) and [Factories](docs/portal-developers/reference/factories.md).
- **`seed_organization_management` seeds every state of managing an organization.** In development it gives `regular.user` an organization they own, with a person waiting to be listed, a person waiting to manage it, an administrator, a member and a group, an organization they can take control of by their verified email at its domain, one that sends a request to its managers, one that sends it to a community manager, and a waiting and a declined request of their own. Its people have a name and a claimed account, so the people page shows their names and offers **Make a manager**. Running it twice leaves the same data. The glossary defines **manager**. See [Management commands](docs/portal-developers/reference/management-commands.md).
- **The search for an organization to manage is empty until a name is typed.** The results list the portal's organizations under **Already in the portal**, each with its place, kind, what it is part of, its other names and whether it has managers, then the registry's. `c-onboarding.affiliation-search` takes `label`, `placeholder` and `organizations`, and the new `c-onboarding.organization-results` draws the results. See [Managing](docs/framework/reference/managing.md).
- **A person adds an organization that neither the portal nor the registry holds.** **Add an organisation** (`onboarding:organization-new`, at `manage/organizations/new/`) opens from the picker's **Add “name” to the portal** link with the searched name filled in. It takes a name, a kind, a city, a website, a description and a parent chosen with the picker from the portal or the registry. The person becomes the owner and lands on the new organization's people page, and a registry parent is added in the same transaction. `NewOrganizationForm` and `NewOrganizationView` are the new parts. See [Organizations](docs/users/guides/organizations.md) and [Managing](docs/framework/reference/managing.md).
- **A person takes control of an organization's page from the Community menu.** **Manage an organisation** (`onboarding:organization-manage`) lists the organizations a person owns or administers with how many people and requests wait for them, and their own requests with where each stands. Its picker, `OrganizationPicker`, finds an organization in the portal or the Research Organization Registry, and `OrganizationPickView` adds a registry organization once and leads on to `TakeControlView`, which follows `Managing.route_for`: an email at the organization's domain makes the person its owner, otherwise the request goes to its managers or to a community manager, and a person has one request waiting at a time. An organization's people page lists the groups within it. See [Organizations](docs/users/guides/organizations.md) and [Managing](docs/framework/reference/managing.md).
- **An organization's managers decide who is listed and who manages it on its people page.** `OrganizationPeopleView` at `manage/organizations/<uuid>/people/` (`onboarding:organization-people`) lists the people waiting, the managers and the members, and every button goes through `Managing`. The page is open to the organization's owner and administrators and to community managers, and the owner alone is offered the hand-over. The organization page's Manage menu links to it as **Manage members**. See [Managing](docs/framework/reference/managing.md) and [Organizations](docs/users/guides/organizations.md).
- **Who manages an organization is decided in one place, `Managing`.** `Managing(organization, by).route_for(person)` says whether a person already manages it, whether its managers decide, whether their verified address at its domain makes them the owner, or whether the community decides. `take_control` makes the person the owner on the domain route, raising an existing affiliation of any type or state, and otherwise records a waiting request that changes no affiliation. A person who manages the organization, or who has a request waiting for it, gets a `ManagingRefused`. `people_waiting()` lists the pending affiliations and the waiting requests that go to the managers, oldest first. See [Managing](docs/framework/reference/managing.md).
- **`Managing` looks after an organization's people.** `list_as_member` and `decline` decide a waiting person, `approve_request` and `decline_request` decide a request to manage it (the person becomes the owner when there is none and an administrator otherwise, an existing affiliation being raised), `make_manager` makes a member who can sign in an administrator, `make_member` makes an administrator a member, `remove` deletes a member's affiliation and `hand_over` makes an administrator the owner while the owner stays an administrator. Each refuses a row of another organization, the acting person's own row and the owner's row, and says why in a `ManagingRefused`. See [Managing](docs/framework/reference/managing.md).
- **A person's request to manage an organization is kept as an `OrganizationRequest`.** It records the person, the organization, the evidence they give (an email address at the organization or their word), who decides it (the organization's managers, the community or the owner of the email domain), the person's position and note, and later who decided it, when and why. A person has at most one waiting request for an organization. It adds a migration, `contributors.0031_organizationrequest`. `Affiliating.confirmed_email_at` returns the verified address a person holds at an organization, and `Affiliating.create_organization` takes a parent, a website and a description. See [Contributor models](docs/framework/reference/organization-request.md), [Affiliating](docs/framework/reference/affiliating.md) and [Factories](docs/portal-developers/reference/factories.md).
- **The steps a person goes through to set up their profile are declared in `STEPS`.** A new app, `fairdm.contrib.onboarding`, holds one `Onboarding` record per person who has started setting up, with the steps done and skipped and when they confirmed, and `STEPS`, a tuple of `Step` in the agreed order of six: your name, where you work, personal identifiers, "Is this you?", about you and confirm. A feature that delivers one of the steps adds its `Step` to the tuple at its place. `"fairdm.contrib.onboarding"` is now in `INSTALLED_APPS`, so a project that sets its own `INSTALLED_APPS` must add it. See [Onboarding steps](docs/framework/reference/onboarding-steps.md).
- **A person sets up their name in the first of the profile steps.** `/welcome/name/` takes given names, a family name (or a single name), the name other people see, and the other names the person has published under. `/welcome/` sends a person to the first step they have not done, `Finish later` returns to the home page once there is a name, and every step is shown in a full-screen frame with the run of steps. See [How to set up your profile](docs/users/tutorial/1-set-up-your-profile.md).
- **A person says where they work in the second of the profile steps.** `/welcome/where-you-work/` lists the organizations from the person's ORCID record, the portal and ROR as they type, or adds one by name, with a department, Since and Until, and a primary organization. A person can mark an affiliation ended, make it primary or remove it, and say they work at no organization. An affiliation waits for the organization's owners and administrators unless the person has a verified email address at the organization's domain or nobody else looks after it. The confirm step lists the organizations, and a person's editing page links to the step with `?next=profile`, which returns there. `AffiliationsStepView`, `AffiliationDetailsForm` and `Affiliating` are the new parts. See [How to set up your profile](docs/users/tutorial/1-set-up-your-profile.md), [Onboarding steps](docs/framework/reference/onboarding-steps.md) and [Affiliating](docs/framework/reference/affiliating.md).
- **A person describes themselves in the second of the profile steps.** `/welcome/about-you/` takes a profile image, a few lines about the person and up to three links, each a secure `https://` address, and can be skipped. A profile that already holds more than three links keeps them all. `AboutForm`, `LinkForm` and `link_formset_class` are in `fairdm.contrib.onboarding.forms`. See [How to set up your profile](docs/users/tutorial/1-set-up-your-profile.md) and [Onboarding steps](docs/framework/reference/onboarding-steps.md).
- **A person confirms their profile in the last of the profile steps.** `/welcome/confirm/` shows the name, the other names, the biography and the links, with a dash for each empty value, and a link to change each part. Changing a part opens its step with `?next=confirm`, and saving or skipping it returns to the confirm step. Confirming records when it happened, adds a message and goes to the home page, and changes nothing on the profile. `ConfirmStepView` is in `fairdm.contrib.onboarding.views`. See [How to set up your profile](docs/users/tutorial/1-set-up-your-profile.md) and [Onboarding steps](docs/framework/reference/onboarding-steps.md).
- **A signed-in account with no name is kept at the name step.** `OnboardingMiddleware` redirects a page load (a GET that accepts HTML and is not an htmx request) by an account for which `Onboarding.objects.is_held` is true to `/welcome/name/`, and starts the account's record. Superusers, posts, htmx requests and requests for JSON or an event stream are not redirected, and neither are the steps, signing out and confirming an email address, the legal pages, the administration site, the language switch, the javascript catalogue, the API, and static and media files. It is in `MIDDLEWARE` after allauth's account middleware. See [How to set up your profile](docs/users/tutorial/1-set-up-your-profile.md).
- **A signed-in person's home page is a dashboard of their own work.** It greets them, links to their public profile, lists the five datasets and the five projects that changed most recently, whoever changed them with their count, state (published, public or private) and what they may do with each, offers three ways to start new work (a new project, a new dataset and importing a file, which opens a window listing every dataset they may import into and narrows as they type), lists the organizations they currently belong to and links to their API tokens, the API documentation, their account settings and, for a superuser, the control room. A dataset or project held at any level appears, public or private. Every place on the page is a template block named `dashboard.<place>`, and each panel is a component, `<c-dashboard.start>`, `<c-dashboard.work>`, `<c-dashboard.organizations>` and `<c-dashboard.tools>`. See [Home](docs/users/index.md), [Dashboard page](docs/framework/reference/dashboard-page.md) for the places and the view, and [How to add a panel to the dashboard](docs/framework/guides/templates-and-components.md) to fill, extend, replace or empty one.
- **A person who has not confirmed their profile sees what is left on the home page.** A panel, `<c-dashboard.setting-up>`, shows a progress bar, how many parts are done and a link to each part that is left. It sits in a new place, `dashboard.setting_up`, which is the first direct child of the dashboard's body, at the top of the side column from `lg` up and first on a narrow screen, and holds one element. `FairDMHomeView.get_setting_up()` feeds it, and `dash["setting_up"]` is present only while something is left. See [Dashboard page](docs/framework/reference/dashboard-page.md), [How to add a panel to the dashboard](docs/framework/guides/templates-and-components.md) and [How to set up your profile](docs/users/tutorial/1-set-up-your-profile.md).
- **A person finds the profiles credited to them while setting up.** The step headed "Is this you?", `/welcome/is-this-you/`, comes after the personal identifiers and lists the unclaimed profiles that hold the person's ORCID iD, hold an email they confirmed, or have a matching name. Names match when they are the same after folding accents and case, or when the family names are one letter apart and the given names agree, or one is only an initial. Profiles found by ORCID iD or a confirmed email come first, then those credited at one of the person's organizations, each as a contributor row with badges for how it matched. Choosing a profile matched by ORCID iD or a confirmed email joins it to the account at once, and one matched only by name becomes a claim for a community manager. `ProfilesStepView`, `ProfilesForm`, `ProfileClaim`, `candidates_for` and `join_profile` are the new parts, with the migration `onboarding.0004_profile_claims_and_invitations`. See [How to set up your profile](docs/users/tutorial/1-set-up-your-profile.md), [Profile claiming](docs/framework/reference/profile-claiming.md) and [Profile claims](docs/users/guides/your-profile.md).
- **A person credited by someone else can answer an invitation.** A new action on the people list, "Send an invitation to the selected people", emails each unclaimed profile's address what the person is credited on and a link. The page the link opens, `/invitation/<token>/`, needs no sign-in and lets the person set up an account on the profile, say it is not them, or ask not to be listed with a reason. Setting up an account opens allauth's own sign-up with the address filled in and confirmed, and the sign-up claims the profile without a second code (`claim_verified_sign_up`). The other two answers are recorded as an `Invitation` for a community manager, listed in the administration under Onboarding, and a name claim from the step is decided there with the actions "Join the profiles to the claimants" and "Decline the claims". An invitation closes once answered, once the profile is taken or after `CLAIM_TOKEN_MAX_AGE`, and shows the address with most of it hidden. See [Sign up](docs/users/guides/your-account.md) and [Profile claiming](docs/framework/reference/profile-claiming.md).
- **`<c-overview.row>` draws one item of a record list.** It takes the record's kind, icon, link and title, and slots for the mark, the line of facts and the figure at the end. The project overview's datasets and the sample overview's measurements and related samples now use it.

- **A signed-in person's ORCID iD is put on their profile when they link their ORCID account, and taken off when they unlink it.** `Identifying` in `fairdm.contrib.contributors.services.identifying` says whether a person's ORCID iD is linked (`orcid()`, true only when the profile holds the linked account's iD), puts it on the profile (`link_orcid`) and removes it (`unlink_orcid`). Connecting ORCID while signed in never claims another profile: an unclaimed profile that holds the iD keeps it and is left unclaimed, and a claimed profile of someone else that holds it, or an ORCID account of a different iD already linked to the person, refuses the connect with a message. `Identifying.normalise` and `Identifying.holder_of` check a ResearcherID or an ISNI, and `RESEARCHER_ID` and `PERSON_IDENTIFIER_TYPES` in `fairdm.core.vocabularies` name the types a person is offered. See [Identifying](docs/framework/reference/identifying.md).

- **`Onboarding.route` records how a person joined.** It is `email` or `orcid`, set when they sign up, and empty for an account made another way. It adds a migration, `onboarding.0002_onboarding_route`. See [Onboarding steps](docs/framework/reference/onboarding-steps.md).

### Changed

- **The name step and the is-this-you step read as the prototype shows them.** The given and family names carry no asterisk, no help text under them and no full stop at the end of the family name's error, and `NameForm` now asks for them in `clean` instead of declaring them required. The is-this-you intro and the empty-state line name the ORCID iD only when one is linked, and the empty-state line names the other names a person gave. Continuing says how many profiles joined, "1 profile joined to yours. Its credits are now yours.", and a request to a community manager reads "that profile" or "these profiles". The comment to a community manager keeps the form pack's own label and help text.
- **The where you work step reads as designed.** A found organization's row in the picker names its place only, without its kind, and the department field has no help text.
- **The about you step reads as designed.** The profile image's neighbour fields carry no help text: the biography shows its hint as a placeholder, and a link has a text input with the `https://` drawn by the form helper's `PrependedText`, so `onboarding/fields/https_field.html` is removed. The links list opens with one empty row only for a person with no link saved.
- **The admin only lists profile claims and invitations.** `ProfileClaimAdmin` and `InvitationAdmin` offer no action and refuse add, change and delete, and the claim approve and decline actions and the invitation's mark-as-dealt-with action are removed, because a decision made there sent no email and could be made twice. Decide claims on the review page.
- **The invitation replaces the claim link.** The pages that confirmed a claim token (`ClaimProfileView`, `ClaimProfileConfirmView` and their templates), the administration action "Generate claim link for selected Person", its page and the "Claim via Token" button on the duplicates panel are removed, along with the documentation, specification and tests that named them. `claim_via_token`, `generate_claim_token` and the `CLAIM_TOKEN_*` settings stay for a portal's own code.
- **The unrouted `OrganizationCreateView` and `OrganizationCreateForm` are removed.** Nothing led to them, and adding an organization is now done by `NewOrganizationForm`, which saves through `Affiliating.create_organization`.
- **Requires django-mvp 0.42.** FairDM now installs django-mvp 0.42.0, django-mvp-accounts 0.5.3, django-literature 0.4.2, django-mvp-charts 0.3.3, django-mvp-community 0.1.6 and django-mvp-compliance 0.6.1, and caps django-mvp below 0.43. The signed-in shell now shows the person's email in its user menu.
- **Signing up confirms the email with a code and sends the new account to set up its profile.** `ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED` is now `True`, and `False` in development, where verification is off. A person types the code from the email, for an email sign-up and for the email an ORCID sign-up asks for, and arrives on the name step, which `AccountAdapter.get_signup_redirect_url` returns. A project that sets `ACCOUNT_EMAIL_VERIFICATION` to anything but `"mandatory"` must set the code setting to `False`, or allauth's system check fails.
- **Signing up with the email a profile was credited under makes the sign-up that profile.** Before, the address was refused as taken. An active, unclaimed profile that has never signed in is taken over, and is claimed, with the claim in the claiming log, only once the code is entered. Until the code is entered the sign-up changes nothing a visitor sees: the profile's stored names stay, and only a name it lacks is filled from the form. A deactivated, claimed or used profile is still treated as taken. See [Profile claims](docs/users/guides/your-profile.md).
- **The signed-in home page is named "Dashboard"** instead of "My Dashboard", and no longer carries a greeting under its title: the greeting is the page heading.
- **Requires django-mvp 0.41.** FairDM now installs django-mvp 0.41.0, django-mvp-accounts 0.5.2 and django-mvp-community 0.1.5, and caps django-flex-menus below 0.5, django-mvp-forms below 0.12 and django-easy-icons below 0.7, so a resolver sees the packages that would break it. django-mvp 0.41 builds its cards, dialogs and sheets from header, body and footer parts that django-mvp-layout stacks, so `"mvp_layout"` is now in `INSTALLED_APPS`, below `daisy_cotton`. A project that sets its own `INSTALLED_APPS` must add it.
- **Cards, dialogs and sheets are written with django-mvp 0.41's parts.** `<c-mvp.card>` and `<c-mvp.card.wrapper>` become `<c-card>`, with a `<c-card.header>` for the title, icon, link, badges and actions, a `<c-card.body>` for the content and a `<c-card.footer>` for the footer. `<c-mvp.modal>` becomes `<c-modal>` with `<c-modal.header>`, `<c-modal.body>` and `<c-modal.footer>`, and `<c-mvp.sheet>` becomes `<c-bottom-sheet>`. Every card, dialog and sheet FairDM draws keeps its title, content and CSS hooks (`data-card` and the record classes). A project that overrides one of FairDM's templates, or writes its own overview card, must make the same change.

### Fixed

- **The invitation page lists a public project a profile is credited on.** The credits listed on the invitation, on the review page and in the invitation email counted a public project as one that is not public yet, because only datasets and samples answered `visible_to`. A project now answers through `get_visible`.
- **The thank-you page after an answer shows the full email address the reply goes to.** The invitation page itself still hides all but the first letter.
- **The details and about-you steps use the form pack's own label and legend size.** Only the name step and the organization and identity pages keep the larger label, through `ob-org-form`.
- **The organization pages and the review page wait for the name step, and is-this-you and confirm open before it.** A person who has not saved their name is sent to the name step from the Community menu pages, while `/welcome/is-this-you/` and `/welcome/confirm/` open for looking. Saving either still needs a name.
- **An invitation answered "this isn't me" or "don't list me" stays readable until a community manager has reviewed it.** It shows what the person answered and when, with the answer buttons, and the answer can be changed. The thank-you page links back to the invitation.
- **ORCID is written "ORCID" on the sign-in and sign-up button.** allauth names its provider "Orcid.org".
- **A sign-up no longer takes over a profile whose name is withheld.** Signing up with the email of a withheld profile used to write the sign-up form's names onto it and, once the code was confirmed, mark it claimed. It now creates a separate account.
- **Approving a claim whose profile can no longer be joined shows a translated sentence naming the profile** instead of the English text of the refusal. `WITHHELD_MESSAGE` is removed, because nothing reads it.
- **The ORCID and ROR sync locks the contributor before it checks that the identifier is still there and that the profile is not withheld**, so a withholding that commits while the sync waits for the lock is no longer overwritten with registry data.
- **`WithheldProfile` has one creation timestamp, `added`.** The duplicate `created` field is gone from the model, the admin and `contributors.0032_withheldprofile`, which has not shipped.
- **`Reviewing.decline_claim` is documented with its `reason` argument**, the users' guide describes which organization requests reach the review page, and `join_profile`'s reference lists the refusal for a profile that has signed in.
- **Confirming a profile claim attaches the profile to the account that confirms.** `claim_via_token` used to mark the profile claimed and leave it a separate record, so the signed-in account that confirmed ended up with none of the profile's credits. It now merges the profile into the signed-in account through `join_profile`, and the page, the documentation and the docstring describe that.
- **An ORCID sign-in no longer connects to a deactivated profile that holds the iD.** The sign-in stops on allauth's authentication error page, and the profile keeps its email address and gets no social account. Before, the sign-up that followed attached the login to the deactivated profile and replaced its email with the address typed on the form.

## [v0.7.2] - 2026-11-28

## [v0.7.1] - 2026-11-28

### Fixed

- **A ROR export no longer doubles the address.** `RORTransform.export` and the schema.org export of an organization or an affiliation wrote `https://ror.org/https://ror.org/...` for an organization whose stored ROR identifier is already the full address.
- **A migration reads the database it is migrating.** `0023_levels_from_stored_permissions` of the contributors app queried the router's default database for every row, so migrating another database read the wrong data.
- **The latitude and longitude columns of a sample or measurement table use the `__` separator.** Their accessors were `location.y` and `effective_location.x`, a form django-tables2 deprecates.

### Changed

- **Every model field has a label and help text.** The name, image and options of a project, dataset, sample and measurement, the value of a date, description or identifier, the `related` link of those rows, the `UUID` of projects, samples and measurements, the sample relations, the dataset literature links, the claiming audit log, the tag's object ID and the portal identity and authority names now carry a translatable `verbose_name` and `help_text`. A migration per app records them and changes no column. A description's value was labelled "value" and a `related` link "related" before. Fields that a dependency declares keep that dependency's labels.
- **The date rule is shared.** `AbstractDate` refuses an end date earlier than the start date for any record that names `START_TYPE`, `END_TYPE` and `END_BEFORE_START_MESSAGE`, as the project and dataset dates do. The project and dataset overviews put the samples map in their context with `add_sample_map()`, and the three measurement inlines share `OneRowPerTypeInline`.

## [v0.7.0] - 2026-11-27

### Added

- **A portal can be installed as an app.** A visitor can add the portal to a phone's home screen or a computer's desktop, where it opens in its own window. **Install the app**, under a new **Resources** heading in the sidebar menu, opens a page with the steps for the visitor's device and browser. The app is named after `SITE_NAME`, takes FairDM's mark as its icon and the light header colour as its own. The same `SITE_NAME` now ends every page title, which read `example.com` on a portal that had not renamed its `Site`. Set `MVP_CONFIG["pwa"] = False` to turn it off. See [The theme](docs/portal-developers/guides/home-page-and-look.md#the-theme) to give the app a portal's own icons.
- **A page lists what each contributor role means.** [Contributor roles](docs/users/reference/contributor-roles.md) gives the meaning of every role a project, dataset, sample and measurement offers, and the roles field of the Contributors tab links to it.
- **A person can find a record from any page.** The header has a search field, and a search button on a narrow screen, that open a dialog listing what matches by type: projects, datasets, samples, measurements, people, organizations and literature. `/search/` shows every match with paging and narrows to one type. A type is searched with the same search as its list page, so the header and the list agree, and a person sees only the records they may open, which are also the only ones counted. Samples and measurements of every registered type are found and link to their own page. The landing page has its own header and carries no search. Register more types with `mvp.search.register`. See [Site search](framework/reference/site-search.md).
- **A registered sample or measurement type can say what its import and export file holds.** Call `get_table_schema()` on the type's configuration to get its columns in order, each with its heading, kind, whether a new record needs it, its allowed values, unit, limits and an example. A portal can also ask for the file as a Frictionless Table Schema, add import definitions of its own with `fairdm.contrib.import_export.definitions.register` and show the columns with `<c-import.guide>`. Every definition is published, open to everyone, at `table-schemas/<name>/`, which downloads `<name>-table-schema.json`. Dates and times are written as ISO 8601 and booleans as `yes` or `no`, and a number with a decimal comma is refused with a message that says so. See [Table schema](framework/reference/table-schema.md) and [How to register an import definition](framework/guides/import-and-export.md).
- **Every table of samples or measurements can be downloaded.** The title row of a dataset's, project's or contributor's Samples and Measurements tabs and of the portal-wide listings has an Export menu: CSV, Excel, OpenDocument, TSV or JSON. With a search or filter active it offers the rows the search shows, from every page, or every row. A file has exactly the columns an import of that type reads, with the portal ID first, and holds only records the viewer may see. The Excel file also carries the guide to the columns and the allowed values. A table built on `DataTableView` gets the menu without configuration. See [Records export](framework/reference/records-export.md). `openpyxl` is now a declared dependency.

- **A person with import permission can import samples or measurements from a file.** On a dataset, the Import button of the Samples and Measurements tabs takes a CSV, TSV, Excel or OpenDocument file of one registered type, up to 20 MB and 50,000 rows. The person chooses whether the file may add records, update them or both, and whether an empty cell keeps or clears the stored value. Rows find their record by portal ID, then by Local ID in the dataset. The file is checked first, with every row marked new, update, unchanged, left out or a problem, and a file with problems can be downloaded with the problems beside each row. Nothing is written until the person imports it, and an import can be undone as long as none of the records it touched has changed. Imports left unfinished are discarded after 30 days, and a portal needs a Celery worker, because the check and the import run on it. The Import data button on the overview of an empty dataset opens the same dialog of sample and measurement types for a person who may import. The page of an import that can no longer be undone shows a note naming the records in the way in place of the Undo button, and the rows of a checked file are named by their record or, for a row that needs changes, by the file's name cell, and list the values the file gives them while the file is stored. See [Records import](framework/reference/records-import.md).

- **A person can be credited on a record and left out of its citation.** Each person in the Reorder sheet of the Contributors tab has an eye beside their name. Closed, the person stays credited and listed but is left out of the record's citation, its BibTeX and RIS downloads, the schema.org creators of a dataset and the creators of its DataCite metadata and of a project's. A record whose people are all left out is cited with its organizations. The eyes are saved with the order. `Contribution.in_citation` holds the choice and is on for every existing credit. See [How to put contributors in order](docs/users/guides/contributors.md).

### Removed

- **The old Contributors tab views and forms are gone.** `ContributionList`, `ContributionAddPerson`, `ContributionAddOrganization`, `ContributionEdit`, `ContributionRemove`, `ContributionMove`, `AffiliationChoice`, `NewPersonForm` and `NewOrganizationForm` are removed from `fairdm.contrib.contributors.plugins.shared`, with their templates and the `c-contribution.*` components. The plugin is `ContributionList` in `fairdm.contrib.contributors.plugins.tab`, and its extra views are named `add-person`, `add-person-step`, `add-organization`, `edit`, `credit-organization`, `remove`, `undo` and `reorder`. A portal that reversed `contribution-list-contribution-add-person` and the like now reverses `contribution-list-add-person`. The tab's search box, the per-organization move arrows and the page that asked for confirmation before a removal are gone too. `Crediting` is unchanged.
- **The header has no "Create new" button, and `<c-actions.create-new>` is gone.** Start a project from the **Add** button on the Projects screen and a dataset from **Add dataset** on a project's page. A portal that used the component in its own templates removes it.
- **The `dock` entry of `FLEX_MENUS["renderers"]` is gone.** The mobile dock is declared in a template, so nothing renders `MobileFooterMenu` any more. A portal that added items to `MobileFooterMenu` overrides `cotton/app/dock.html` with one `<c-mvp.dock.item>` for each.
- **A type's configuration no longer builds an import and export resource.** `resource_class`, `get_resource_class()`, the `ResourceFactory` and `BaseFairDMResource`, `SampleResource` and `MeasurementResource` are gone, with the old import page and its form. `resource_fields` stays and lists the columns of a type's import and export file. A configuration that sets `resource_class` now raises `TypeError`. A dataset's ZIP package writes each type's file with the same columns as the Export menu.

  To upgrade a portal that set `resource_class` on a type's configuration:

  1. Remove `resource_class` from each `ModelConfiguration`. Leaving it in raises `TypeError` when the registry loads.
  2. List the columns the type's import and export file holds in `resource_fields`. A column not listed is not read or written.
  3. Delete the custom resource class, and any import of `BaseFairDMResource`, `SampleResource`, `MeasurementResource` or `ResourceFactory`.
  4. Move what the custom resource did into the model or its fields. The import now reads each cell through the widget of the column's field and matches a row to a record by its portal ID, then by its Local ID within the dataset. A custom resource could set other `import_id_fields`, add a `Meta` option, a per-column widget or a hook such as `before_import_row`, and the import no longer reads any of them. A rule on a value belongs in a validator of the model field, which the check reports with the row's other problems.

### Changed

- **The Contributors tab is rebuilt as rows and sheets.** People and organizations are lists of rows, and every change opens in a sheet over the tab: adding a person (search, who they are, their affiliation, their roles), adding an organization, editing, and putting people in order by dragging or with the arrow keys. A removal happens at once and the notice offers **Undo** for a few seconds. Everyone added to a project or a dataset, person or organization, holds Project Member, ticked and locked, and someone who holds it keeps it on edit. A manager sees the people who hold access from a record above in a short list below the people, and a person's access is chosen in their Edit sheet as before.
- **Adding a person searches ORCID on the name fields and reads the person's whole ORCID record.** A name is searched as a phrase over the given and family names first, then word by word, and a name and an affiliation can narrow the matches. The affiliation step lists every organization on the person's public ORCID record, current ones first. An organization that ORCID names by its Funder Registry, Ringgold or GRID ID is resolved to a ROR ID through ROR and matched in the portal by it, so one organization is not made twice. ROR holds Funder Registry and GRID IDs and has no Ringgold field, so a Ringgold ID resolves only when the ROR record carries it.
- **ORCID and ROR searches are cached for five minutes and limited to 60 a minute for each person.** A registry that cannot be reached, or a person who has searched too often, is told so in the step and nothing is added. See [Crediting](framework/reference/crediting.md).
- **FairDM now needs django-mvp 0.40, django-mvp-accounts 0.5, django-mvp-compliance 0.5.2 and django-content-license 0.3.2.** Run `migrate`, which adds django-mvp-compliance's two new migrations. Creating an API token now asks a person who has not signed in recently to confirm their password first.
- **FairDM now needs django-mvp 0.39.2.**
- **On a phone or a tablet in portrait the dock holds Home, Projects, Datasets, Profile and Menu.** The current item draws a filled icon, and stays current on every page of its section: a project's or a dataset's own pages, its tabs included, count as Projects or Datasets. Profile is the signed-in person's own profile, and a visitor sees **Log in** there, which returns them to the page they were on. Menu opens the sidebar and is current on every other page. The header no longer draws a sidebar toggle on a phone, and shows the site's name beside its icon.
- **FairDM now needs django-mvp 0.38**, which carries the dock item that is current on a whole section, the header's site name option and the deprecation of the menu-driven dock. The template tags `on_own_profile` and `on_menu_page` mark the dock's Profile and Menu items.
- **FairDM now needs django-mvp 0.37, and its breadcrumb trail folds the way django-mvp's does.** On a narrow screen the first step shrinks to its icon and the middle steps fold away before the last one is cut short. A record's trail starts at the list of its own type, such as XRF Measurements, rather than the list of every measurement, leads with the type's icon, as a project, dataset, sample or measurement list does, and ends on the current page without a link to itself. A plugin's header and its `breadcrumbs` context now both come from the new `get_finished_breadcrumbs()`. See [Plugins](framework/reference/plugins.md).
- **The sidebar's user menu has a link to the signed-in person's profile**, after the Account Center.
- **The Identifiers card lists each label above its value.** A long link is cut short with an ellipsis and keeps its whole address in its tooltip, so it no longer pushes the page sideways.
- **The See all and View all links in card and panel headings are plain links with an arrow after the text**, in place of buttons. They are drawn by a new `<c-more-link>` component.
- **FairDM now needs django-mvp 0.36 and django-mvp-forms 0.11.** `Person` gains a `preferences` field, which stores the timezone and language a person picks on django-mvp's preferences page. Run `migrate` to add it. FairDM installs `object_preferences` and lists `mvp.middleware.PreferencesMiddleware` below the locale middleware, so a signed-in person sees pages in the language and times in the timezone they chose. A portal that sets `MIDDLEWARE` itself must add it there.
- **Notification emails carry FairDM's logo.** FairDM ships `brand/email/logo.png` and `brand/email/logo_dark.png`, drawn from its logo, for the emails built on django-mvp's email layout. A portal with its own logo draws its own copies with `python manage.py mvp_email_logos`.

## [v0.6.0] - 2026-11-16

### Added

- **Project and dataset pages show their recent activity.** A "Recent activity" panel lists the newest 8 things that happened, grouped by day: the record or a dataset created, a dataset published, details edited, someone joining, and how many samples and measurements were added to each dataset that day. A project's panel covers its datasets too, and shows nothing about a dataset the viewer may not open. **See all** leads to the record's full list at its address followed by `activity/`. Publishing, edits and people joining are recorded from this version on with django-activity-stream, as actions no feed shows. Additions are worked out from when each record was added, so an upgraded portal shows its past additions straight away. The panel is `<c-overview.activity>` in the new `overview.activity` block. FairDM now depends on `django-mvp-community[activity]` and `django-activity-stream`, and installs `fairdm.contrib.activity`, `mvp_community` and `actstream`. Run `migrate` to create django-activity-stream's tables. Do not include `actstream.urls` in a portal's URLs: some of its views show the hidden actions to anyone. See [Components](framework/reference/components.md#c-overviewactivity).
- **Project and dataset pages map where their samples come from.** A "Where the samples come
  from" panel shows every sample the viewer may open that has a location, clustered where they
  crowd, opening on the record's spatial coverage. Selecting a cluster zooms in and selecting a
  point lists every sample at that spot with a link to its page. Beneath the map are how many
  samples are mapped, how many have no location, on a project how many datasets they come from,
  the area they cover and a link to the samples list, so the page says everything the map shows
  without it. The page does not wait for the points: the map fetches them from the record's
  address followed by `sample-points/`, which answers as the record's page does. The panel is
  drawn by `<c-overview.coverage>` in the new `overview.map` block, and a portal changes the
  points by overriding `get_sample_points()` or `get_map_samples()` on the overview plugin. See
  [Overview plugins](framework/reference/overview-plugins.md) and
  [Components](framework/reference/components.md#c-overviewcoverage).
- **The Cite panel offers the citation as Text, BibTeX or RIS.** A switch in the panel's heading on the project, dataset, sample and measurement overviews chooses the format. Copy copies the format on show, and BibTeX and RIS have a Download link to the format's file. The panel remembers the reader's choice in the browser and falls back to Text. The `c-overview.cite` component takes `formats`, the list `get_citation_formats()` returns, in place of `text`.
- **A record's citation can be taken as BibTeX or RIS.** The project, dataset, sample and measurement overviews write the citation as a BibTeX entry and as an RIS record as well as text, and each format has an address beside the record's page, `<record address>cite/<format>/` with `text`, `bibtex` or `ris`, named `<namespace>:overview-citation`. The address answers as the page does: a private record gives a visitor who may not open it the page's own 404. A dataset cited as its data publication now gives the publication's authors, full title, year, publisher and DOI in the text, not the publication's string form. `RecordOverviewPlugin` gains `get_publisher()`, `get_citation_formats()` and `build_citation()`, and `get_citation()` takes an optional `publisher`. A portal plugin that sets its own `extra_views` must include `fairdm.core.plugins.CitationFile` to keep the addresses. See [Overview plugins](framework/reference/overview-plugins.md#citations).
- **A control room in the administration interface.** Superusers can open a Django Control Room dashboard with panels for Redis, the cache and the Celery workers, at `dj-control-room/` under the administration address. Staff who are not superusers and holders of a portal role are refused. The Redis panel is read-only, the panels send no requests from the portal and the agent interface is off. A portal changes any of this through `DJ_CONTROL_ROOM_SETTINGS` and the panel settings dictionaries described in [Settings](portal-developers/reference/settings.md#operations-dashboard), and removes the dashboard by removing its apps from `INSTALLED_APPS`. Under `DJANGO_ENV=development`, a portal that has installed `dj-urls-panel` and `dj-signals-panel` as development dependencies also gets a URL panel and a signal panel, open to superusers only; the URL panel sends no requests. See [How to change who can open the control room](framework/how-to/change-who-can-open-the-control-room.md).
- **A record's portal ID opens the record.** A project, dataset, sample, measurement, person or
  organization opens at the portal's root followed by its portal ID, for example `/p3xK…Wq/`. The
  link redirects temporarily to the record's page and the page decides who may open it, so a private
  record answers a visitor who may not open it as it answers an ID that belongs to no record. A page
  that a portal or an addon declares at the root always wins over the link. `get_permalink(record,
  request=None)` in `fairdm.views.permalink` returns the link, and the `permalink` URL name reverses
  it. See [Permalinks](framework/reference/permalinks.md).
- **The permalink is handed out on every record page.** The Identifiers card shows a Permalink row
  beneath the Portal ID, with a button that copies the whole link, and every choice in the Share
  menu, Copy link included, shares it. The citation of a dataset with no DOI, a sample with no IGSN
  and a measurement with no DOI ends with it, and so does the DataCite export's related identifier.
  A citation with a DOI or IGSN keeps it. A dataset with no DOI also gives its permalink as the
  `identifier` of its schema.org description, where it gave the page address before. The `permalink` template tag returns the link, and
  `<c-card.identifiers>` takes it as its `permalink` attribute. django-mvp 0.33.2 or later is
  required, because earlier releases copy the page's address from Copy link.
- **A dataset, a project and a contributor have Samples and Measurements tabs.** Each lists the records one
  registered type at a time, in the table of that type, with its filters and search. A project's
  tabs list the records of all its datasets that the viewer may see, each row naming its dataset.
  A person's or organization's tabs list the records credited to them or beneath a dataset or
  project credited to them (`Contributor.get_associated_records`), released records only unless a
  person looks at their own page.
  Records of a type the portal no longer registers are listed under **Other**. A dataset whose
  records a visitor may not see, such as a public dataset that is not published, offers them no tabs.
- **`seed_record_lists`** loads development data for every state of the tabs.
- **A sample has a Measurements tab.** It lists every measurement made on the sample that the
  viewer may see, whichever dataset it belongs to, each type in its own table and every type on the
  one page. Each row names its dataset, and each table pages on its own. The sample's Measurements
  figure and card, and a measurement's list of other measurements on its sample, lead to it.
- **An organization has a Members tab.** It lists the organization's current, verified members on
  the People page's cards, the owner first, then administrators, then other members. Pending and
  former members are not listed. The overview's "+n other members" entry and its Members figure
  link to it. `seed_profiles` adds a pending member to the organization with the longest member
  list.

### Changed

- **Production static files have hashed names.** This changes production behaviour for every portal. `collectstatic` now writes each file under a name carrying a hash of its content, such as `css/fairdm.3f2a91c0b7d4.css`, and `{% static %}` gives that name, so a deploy gives every changed stylesheet and script a new address and browsers no longer keep a stale one. WhiteNoise lets browsers cache these files for good. The static storage is `whitenoise.storage.CompressedManifestStaticFilesStorage`, with `WHITENOISE_MANIFEST_STRICT` still off, and S3 media does not change it. Development keeps plain storage. A portal must now reference only static files that exist: a `{% static %}` or `static()` path to a missing file stops the page with an error where it used to give a broken link, a `static()` call made as a module is imported stops `collectstatic`, and so does a stylesheet whose `url()` names a missing file. In a container, a failed `collectstatic` stops the start. See [`STORAGES`](portal-developers/reference/settings.md#storages).
- **Every badge is a pill and every keyword a solid pill.** Keywords on project and dataset cards, on the landing page and in a record type's "About" dialog are pills in a light shade of the primary colour, where they were outlined or grey boxes. An outline badge takes a light fill of its own colour, and the record-type label on a record card and on a page is a pill edged in the record's colour. The shape is set in `css/fairdm-theme.css` and holds on any theme. Put `badge-keyword` on a badge to show a keyword in a portal's own templates. See [The theme](portal-developers/guides/home-page-and-look.md#the-theme).
- **The dataset overview page is redesigned on the shared page.** Its project, licence and DOI
  are key facts in the header, where the licence was a badge. Its key dates run as a timeline
  across the page under the descriptions, where they were a card in the side column, and the
  timeline ends on publication until the dataset is published. Its records by type are bars in
  each type's colour beside the growth chart, and its related publications sit in the side column
  with their count. The Contributors figure links to the Contributors tab and the Related
  publications figure to its panel. The dataset `Overview` plugin's context carries `mix` and
  `primary_identifier`, and `get_lifecycle()` gives each step `done` and `alert`.
- **The project overview page and the page every record shares are redesigned.** The header is a
  band in the record's colour with its badges, name, people, key facts, keywords, actions and
  headline figures. A record with an image shows it filling the header's trailing side, opening at
  full size, and a record without one shows its icon on the sign-in pages' ruled grid. The side
  column runs Cite, one fact sheet (details, identifiers, funding and machine access, a missing value
  shown as a dash), then People named with their roles before their faces. Readiness shows a ring.
  Descriptions fold after a few lines. A project's records by type are bars in each type's colour.
  The shared panels are `c-overview.*` components, described in
  [Components](framework/reference/components.md#overview-components), and the page's
  behaviour is in `js/overview.js`. `RecordOverviewPlugin` gains `get_primary_identifier()` and
  `get_type_mix()`, and `get_people()` returns `named`, `faces`, `more` and `total` under
  `people_named` and `people_faces`, which replace `people_shown`. A new thumbnail alias,
  `core_cover`, serves the header image. The development data puts `regular.user` on the showcase
  project's team, adds `regular.user2` with an empty project, places most showcase samples and names
  measurements the way a laboratory would.
- **Each part of a record is edited from the panel that shows it.** The header's Edit opens the
  details, the keywords, descriptions, notes, key dates and identifiers each carry an Edit, People
  carries Manage, and Delete is the last line of the Details panel. Publish sits in a dataset's
  "Ready to publish?" panel. `edit_links()` in `fairdm.core.editing` gives the addresses, keyed by
  each page's new `part`. See [ADR 0044](adr/0044-each-part-of-a-record-is-edited-from-the-panel-that-shows-it.md).
- **The measurement overview page is redesigned on the shared page.** The result is the header's
  headline, drawn by the new `<c-overview.result>` with notes such as a detection limit beside the
  value. The header's key facts name the sample it was measured on, its dataset and the identifier
  that resolves. The sample sits in a small version of its own header, the other measurements on
  it are a compact table of up to twelve (`siblings_shown`, which was eight), and the location map
  comes straight after the citation, headed "Where it was measured" or "Where the sample was
  taken", drawn by `<c-overview.location>`. How it was measured is a dated timeline
  (`<c-overview.history>`) and a type's own fields sit in `<c-overview.props>`. The note that the
  measurement and its sample sit in different datasets shows only when
  the viewer may open the sample. The demo's XRF page draws its concentration with
  `<c-overview.result>` and its analytical conditions with `<c-overview.props>`.
- **A sample or measurement collection is headed like a Samples or Measurements tab.** The
  heading is the type's name, underlined in its kind's colour, and is itself the menu of the other
  collections of the same kind, each with its count of published records, most first. A sample
  collection no longer offers measurement collections, nor the reverse. The **Switch** button at
  the end of the toolbar is gone. Both pages draw the heading with `<c-list.type-heading>`, which
  takes the types as `entries`.
- **A record's active tab is underlined in the colour of the record's type** rather than filled.
  A person's or organization's tabs use the primary colour.
- **A project's Datasets tab is labelled Datasets.**
- **Every place that shows a core record type draws it in that type's colour.** Project is the
  brand blue, Dataset violet, Sample yellow and Measurement deep green. The colour now marks the
  top of each overview page, the record's badge in its header, the figures on overview pages,
  profiles and the home page, a profile's Projects and Datasets cards, the lists on a sample's
  page, the breadcrumb and the Details card's parent records, the title of each Samples and
  Measurements tab, and the sample card. Before, only the project and dataset cards used these colours, and the figures took
  other theme colours, so Project and Measurement looked the same.
- **`c-stats.item` takes `record`** for a figure that counts a record type. `c-card.records` no
  longer takes `variant`: its `kind` picks the colour.
- **A dataset's overview counts only the records the viewer may see.** Its Samples and Measurements
  figures link to the tabs and equal their totals. On a public dataset that is not published, a
  visitor no longer sees those figures, the composition and growth charts or the spatial coverage.
  Its team sees all of them. Its schema.org description names the variables of the records the
  viewer may see.
- **A project's overview counts only what the viewer may see.** The Datasets, Samples and
  Measurements figures and the charts count the datasets and records the viewer may see, so the
  figures equal the tabs' totals and a member of a private dataset counts it. A visitor no longer
  counts the samples of a public dataset that is not published.
- **The portal-wide listing of a sample or measurement type no longer replaces the `page` context
  variable.** `page.title` is the type's plural name and `page.breadcrumbs` comes from the view.

### Fixed

- **Two links to static files that FairDM no longer shipped are fixed.** The project list gave `img/stock/project.jpg`, a removed file, as its sharing image, and now gives none of its own. `cotton/components/object_card.html` drew `fairdm/img/placeholder-3x2.png` for a record with no image, and that file had also been removed. It is back. Both links were broken, and with hashed static names the first would stop `collectstatic` and the second would stop the page.
- **A record type's About dialog opens.** On a sample or measurement page, the type badge's
  button named its dialog by a bare id such as `about-sample-type`, which JavaScript reads as a
  subtraction, so clicking it threw an error and the dialog never opened. The button now looks
  the dialog up with `document.getElementById`.
- **The FairDM logo is no longer clipped at the top.** The horizontal logo in the portal header
  (`brand/logo.svg` and `brand/logo_dark.svg`) and in the documentation's navigation bar drew its
  symbol 17% too tall, so the top of the symbol fell outside the image. Both now use the redrawn
  logo, at its correct proportions.
- **The favicon is the FairDM symbol.** `brand/favicon.svg` is redrawn from the same symbol as the
  rest of the logo set. The narrow small-size cut of the symbol, `fairdm-symbol-small.svg` and its
  dark version, is withdrawn from `assets/logo/`.

### Removed

- **The Manage menu.** `manage_menu()`, `MENU_PAGES`, `<c-actions.manage>` and the
  `menu_label` and `menu_icon` attributes of the editing pages are removed. A portal that filled
  `overview.manage` to add an entry puts its own button in that block beside the header's Edit, or
  an Edit control on the panel its action changes. See
  [How to add an action to an overview page](framework/guides/overview-pages.md).
- **The "not yet available" panels for the project's map, recent activity and exporting a
  citation**, and the dataset's map. Each comes back as a working panel with its own feature.
- **`<c-card.timeline>`**, replaced by `<c-overview.history>` on the sample and measurement pages and by the dataset page's own timeline.
- **`<c-card.citation>`, `<c-card.descriptions>`, `<c-card.details>`, `<c-card.details.entry>` and
  `<c-card.funding>`**, replaced by `<c-overview.cite>`, `<c-overview.descriptions>` and
  `<c-overview.sheet>`. The project page no longer draws its composition chart.
- **`RecordOverviewPlugin.get_composition_chart()`.** The dataset page, its last user, draws
  its records by type with `get_type_mix()` and `<c-overview.mix>`, and its `composition_chart`
  context entry is gone.
- **A project's Export tab.** It held only placeholder text. Its address now answers "not found".
- **The PNG and ICO exports of the logo.** `assets/logo/` holds the logo kit as SVG only, and
  `assets/logo/png/` and `assets/logo/web/` are removed. Nothing in FairDM loaded them.
  `assets/logo/README.md` documents which logo file to use, the usage rules, and who may use the
  logo.

## [v0.5.0] - 2026-11-03

### Added

- **Contributor profiles refresh from ORCID and ROR every week.** Migrating the portal creates
  the periodic task "Refresh profiles from ORCID and ROR", on Mondays at 03:00 in the portal's
  time zone. It needs the beat scheduler running. A schedule you change, or a task you switch
  off, stays as you left it.
- **Every contributor records how its last ORCID or ROR fetch ended.** `sync_status` is
  `succeeded` or `failed` and `sync_error` says why a fetch failed. Both show in the
  administration interface beside **Last synced**, which is now the date of the last fetch
  that worked. The fields come with migration `contributors.0026`.

### Changed

- **`Organization.from_ror()` no longer takes `commit`.** A new ROR identifier queues its own
  sync, so the argument had nothing left to decide. Drop it from calls.

- **A measurement's pages sit under `/measurements/<uuid>/`,** the plural form projects, datasets
  and samples already use. Every former address under `/measurement/<uuid>/` redirects to the same
  page at the new one, so existing links keep working. Code that reverses `measurement:` names
  needs no change.

### Removed

- **`Sample.get_template_name()` and `Measurement.get_template_name()`.** They named card templates
  that no longer exist and nothing called them. Draw a sample with the `c-sample.card` component.
- **`sample/sample_detail.html`.** No view or plugin selected it, and it called components that no
  longer exist.

### Fixed

- **Saving an ORCID or ROR identifier queues a sync, and so does correcting one.** The hook
  that queues the sync never ran, because `ContributorIdentifier` named the lifecycle mixin
  after its model base. Profiles synced only through the ORCID and ROR add pages and the
  **Sync from ROR** action.
- **A sync retries after the wait ORCID or ROR asks for** when the registry answers 429 with
  `Retry-After`. A timeout is now retried like any other failed request rather than given up.
  The sync and the transforms' `fetch_from_api()` share one request path with a ten second
  timeout, which was thirty for the transforms.

- **Importing people needs the permission to add them, and exporting them the permission to view
  them.** The Import and Export pages of the People administration were open to anyone admitted to
  the administration, including the Portal Administrator, Community Manager and Data Curator roles.
  None of the shipped roles holds `contributors.add_person`, so by default only a superuser can
  import people. A portal that relied on a role importing people grants it that permission.
- **The possible-duplicates panel shows the similarity as a percentage.** Every match showed as 1%.
- **The panel's Merge button chooses the person to merge into.** The merge page opened with nothing
  chosen, whichever row the button was on.
- **The administration's header and title show the portal's name in every process, after every
  restart, and in the visitor's language.** They were set on the admin site object of the one
  process that saved the portal identity. `Identity.save()` no longer touches the admin site, and
  the admin site reads the name when it renders.
- **The project administration's bulk actions and their messages use the status labels.** "Mark
  selected projects as Active" and "as Completed" are now "as In progress" and "as Complete".
- **The API's single-record route reads a proxy of a record type by the concrete type's rules.**
  `FairDMObjectPermissions` asked for the proxy's own permission, which no level grants, so a person
  at the view level was refused a record the list showed them. A portal that overrode
  `get_required_object_permissions` for this can remove the override.
- **The API schema types `url` and `html_url` of every record as a URI, and names its enums.** The
  warnings they printed in `manage.py check --deploy` are gone. The `status` of a project is now the
  component `ProjectStatusEnum`, not `StatusEnum`. The `type` of an organization and of an
  affiliation are `OrganizationTypeEnum` and `AffiliationTypeEnum`, not names with a generated hash.
  A client generated from the schema sees these names change.
- **`Contributor.has_contribution_to()` answers the same whichever class the record was loaded as.**
  It answered `False` for a credited contributor when given a sample or measurement loaded as the
  base class. `RecordAccess.key()` also no longer fails on a record loaded through a proxy.
- **A person who signs up is claimed from the start.** With email or with ORCID, whatever
  `ACCOUNT_EMAIL_VERIFICATION` says. With `"optional"` or `"none"`, nobody who signed up was ever
  claimed, so their own profile called them unclaimed. Accounts that signed up before this change
  keep their state. Confirming an email address still claims a profile someone else created.
- **The ORCID sign-in addresses answer 404 while no ORCID application is configured.**
  `account-center/orcid/login/` and its `callback/` address failed with a server error.
- **`Person.from_orcid()` returns the person.** It raised `AttributeError` for every ORCID iD after
  saving the person, and `PersonCreateForm` unpacked the result as a pair. The form's ORCID action
  also no longer asks for a name, which the ORCID record supplies.
- **The sign-up form's name fields show their help text and translated labels.** The labels and
  help texts sat in `Meta`, which Django ignores for fields declared on the form.
- **A model-wide permission outside the shipped portal roles gives no right on any record.** A
  person granted `dataset.change_dataset` directly in the administration, or through a group the
  portal made up, could open the editing pages of every dataset they could see and change the
  contributors of any record, and a private record could be listed to them. Every check that has a
  record in hand now asks about that record, and lists and choice lists use the new
  `PortalRoles.reaches_every_record()`. A superuser and the shipped roles keep what they had. A
  portal that relied on such a grant should give the person a level on the record or a shipped role.
- **The Data Curator and the Portal Administrator hold what their pages ask for.** The Data Curator
  now holds the permissions of every registered sample and measurement type, read from the registry
  when the roles are reconciled through the new `PortalRoles.permissions_of()`, so the role can open,
  add and delete records in the administration. It also holds the identifier, sample relation and
  literature item permissions. The Portal Administrator holds `identity.view_authority` and
  `identity.change_authority`, so the Authority Management link opens.
- **A password reset no longer reaches a profile nobody has claimed.** An invited profile, one with
  an email address and no account, was sent a reset link that set a password on it, which handed
  the profile to whoever held the address without a claim. The reset page now answers as it does
  for an unknown address, no mail goes out, and a link sent earlier is refused. A portal that sets
  `ACCOUNT_FORMS` should keep the new `user_token` entry.
- **A project's Datasets tab lists what the viewer may see, with its counts.** The tab left out
  every private dataset, even for the project's team, and every card said it held no samples or
  measurements. It now lists the project's datasets the viewer may see, through the new
  `DatasetQuerySet.visible_to(user)`, with the same counts as the main dataset list.
- **The dataset list's Description Type and Date Type filters are drop-downs.** They were text boxes
  that matched only a stored address. They now offer the dataset collections of their vocabularies
  by label, in the reading language, through the new `fairdm.core.filters.ConceptTypeFilter`.
- **The sample and measurement type filters show each type's name.** An option read
  "Demo | XRF Measurement" and now reads "XRF Measurement". `fairdm.core.filters.RecordTypeFilter`
  does this.
- **An organization's card pluralises its credit counts**, so one project reads "1 project". The
  card reads the new `Contributor.get_credit_totals()`, which carries both forms of each name.
- **A sample's page answers at its own address, `/samples/<uuid>/`,** as a project, dataset and
  measurement already do. The former address, `/samples/<uuid>/overview/`, redirects to it.
- **An edit page opens for a registered type whose `fields` name a field that cannot be edited.**
  The generated form leaves out a field with `editable=False` that it inherits from `fields`. The
  same field listed in `form_fields` is still refused.
- **A measurement with a negative uncertainty, or one in units its value cannot take, can be
  shown.** `get_value()` and `print_value()` return the plain value instead of raising, so the
  measurement's page opens.
- **The Edit details page passes the request to a form whose constructor takes `**kwargs`,** which
  covers every form built on `SampleFormMixin` or `MeasurementFormMixin`. A form of a portal's own
  that takes `**kwargs` must pop `request` before it forwards them to `ModelForm`, or the page
  raises `TypeError`.
- **An ORCID sign-up with an address that an inactive account already holds now meets the normal
  email conflict check.** The ORCID sign-up form skipped that check for any address held by an
  inactive account. The sign-up then failed with a server error, made a second account when the
  address was the inactive account's secondary one, or connected the ORCID login to a deactivated
  profile holding that iD. Now no account is created and the owner of the address gets the usual
  email saying an account already exists.
- **A private project hides every dataset in it, and their samples and measurements.** A public
  dataset inside a private project, and the records of a published one, were shown to anyone: on
  their own pages, in the dataset list, in the API, in collection tables and their filters, and in
  record search fields. People who hold a level on the record, its dataset or the project still see
  them.
- **A dataset's DataCite XML now writes values DataCite 4.4 accepts.** A creator's name type is
  `Personal` or `Organizational`. Dates use DataCite's types, with the collection start and end
  combined into one `Collected` range. The rights entry carries the licence's address, and its SPDX
  identifier for a Creative Commons licence.
- **The dataset page no longer says publishing gives a dataset a DOI.** A portal doesn't issue
  DOIs. The citation note now says the citation will use the DOI once one is recorded on the
  identifiers page, and the Publish button no longer mentions one.
- **An addon's `urls.py` is now mounted.** FairDM found the module and logged it, but the root
  URL configuration never saw it, so every address the addon defined answered 404. FairDM now
  includes it at the site root. A portal that includes the addon's URLs itself can drop that line.
- **A broken addon now stops every environment built on the production settings.** A setup module
  that could not be found or that raised only stopped the portal when `DJANGO_ENV` was exactly
  `production`. It now stops the portal for any name but `development`, such as `prod`, `staging`
  or an empty string. `NON_PRODUCTION_ENVIRONMENTS` moved from `fairdm.apps` to
  `fairdm.conf.environment`.
- **Email no longer goes out from `None`.** With `DJANGO_SITE_NAME` unset, `DEFAULT_FROM_EMAIL` and
  `SERVER_EMAIL` now carry the same default name as `SITE_NAME`.
- **`fairdm.setup()` no longer replaces a `_` imported in the portal's settings module** before the
  call, and no longer leaves `hostname` and `ips` there.
- **`WAFFLE_CREATE_MISSING_SAMPLES` is spelt correctly**, so django-waffle now creates a sample that
  code asks for and that does not exist, as it does for flags and switches.
- **A portal's development settings start with only FairDM installed.** `django-browser-reload`
  is added to `INSTALLED_APPS` and `MIDDLEWARE` only when the package is installed.

## [v0.4.1] - 2026-11-02

### Fixed

- **A `fairdm.forms.ModelForm` with a partial date field opens again.** Building the form raised
  `TypeError: Field.__init__() got an unexpected keyword argument 'form_class'` for any field
  declared with `fairdm.db.models.PartialDateField`.

## [v0.4.0] - 2026-11-02

### Changed

- **A portal now starts on FairDM's own themes, `fairdm` and `fairdm-dark`, with the FairDM fonts,
  logo and favicon.** They sit in `css/fairdm-theme.css` and `MVP_CONFIG["theme"]`. Set that key
  to keep another theme, as
  [The theme](docs/portal-developers/guides/home-page-and-look.md#the-theme) shows. A
  portal that overrides `mvp_accounts/entrance/base.html` should add the new stylesheet to its
  `styles` block. A visitor who already picked a theme with the switcher keeps it until they use
  the switcher again.
- **FairDM now needs django-mvp 0.33.** Every page sits on `base-200`, cards on `base-100` and
  the sidebar on `base-300`, so the home page's alternate sections are now `base-100` and its
  footer `base-300`, and a project or dataset card marks its type with a coloured line and tint, with
  the words in the text colour. A view of a portal's own that sets `page_subtitle` or
  `get_page_subtitle()` must rename it to `page_lead` or `get_page_lead()`, or its lead stops being drawn.
- The logo files in `img/brand/` and `brand/fairdm.svg` are gone. The logo and icon are
  `brand/logo.svg`, `brand/logo_dark.svg`, `brand/icon.svg` and `brand/icon_dark.svg`, and the
  favicon is `brand/favicon.svg`. A portal with its own icon should add its own favicon too.

- **Partial dates are stored by [django-partial-dates](https://django-partial-dates.fairdm.org/)
  instead of django-partial-date, which FairDM no longer installs.** A date is now stored as the
  text `1990`, `1990-06` or `1990-06-14`, and new migrations convert the date columns of projects,
  datasets, samples, measurements and affiliations in place. FairDM now installs
  django-literature 0.4, whose own migration converts the dates of literature items. A portal with a
  `PartialDateField` of its own has to convert that column as well, and code that reads a partial
  date changes: `partial_date.PartialDate` is now `partial_dates.PartialDate`, `.date` is `.start`,
  and `.precision` is a `Precision` member, not a number. A filter or form entry such as `2020-6`
  is now refused: write `2020-06`. Follow
  [How to upgrade a portal to django-partial-dates](https://github.com/FAIR-DM/fairdm/blob/v0.4.0/docs/developers/how-to/upgrade-a-portal-to-django-partial-dates.md).

- **The documentation is published at <https://docs.fairdm.org/>.** It was on Read the Docs, where
  the last build that succeeded was in April 2026. The **User Guide** and **Admin Guide** links in
  a portal's **Documentation** menu, the **User guide** link in the landing page footer and the
  **About portal roles** link on the team page now point to it.
- **The documentation is versioned.** `latest/` follows `main`, each release from now on gets a
  folder of its own such as `0.4/`, and a switcher in the site's header moves between them. Page
  addresses gain `latest/`, and the links in a portal, the README and the package metadata point
  there.

### Removed

- **`fairdm.core.dates.precedes`.** Use `a.relation_to(b) is Relation.BEFORE`, with `Relation` from
  `partial_dates`.
- **`PartialDateWidget` and `PartialDateFormField` in `fairdm.forms.fields`.** Nothing used them.
  `fairdm.forms.PartialDateField`, the text box, stays. For year, month and day selects use the form
  field django-partial-dates provides.

## [v0.3.1] - 2026-10-28

### Fixed

- **A portal whose database predates the portal roles can run the upgrade commands before
  `migrate`.** The start-up check `fairdm.E500` refused every command except `migrate` while a
  role was missing, so `upgrade_literature`, `upgrade_vocabularies` and `sync_vocabularies`, which
  the upgrade guides run before `migrate`, stopped with "FairDM role(s) missing from the
  database". The check now stands down for those three commands as well.

- **`upgrade_vocabularies` no longer fails on a model whose table does not exist yet.** It asked
  the database to describe the table of every model with a concept field, and PostgreSQL raised
  `relation ... does not exist` for a table the portal's pending migrations have yet to create.
  The command now skips such a model and such a through table, since `migrate` creates it with
  the new schema.

- **The two upgrade guides say the database must first be migrated with FairDM 0.2.1.** The
  commands read tables and columns that an older database does not have yet. A container portal
  runs `migrate` in a one-off container of its previous image before it follows either guide.

## [v0.3.0] - 2026-10-28

### Added

- **A portal backs up its database and media every week with no configuration.** The new
  `fairdm.backups` app creates two periodic tasks, one for the database and one for the media, on
  Sunday at 03:00 in `TIME_ZONE`. A schedule you change or a task you switch off is never reset.
  `manage.py backup` writes both backups now, or one with `--database-only` or `--media-only`. The
  settings `BACKUP_DIR`, `BACKUP_KEEP` and `BACKUP_SERVER_NAME` choose the directory, the number of
  backups kept of each kind and the server name in the file names. The runtime image carries
  `postgresql-client-17` and the directory `/var/lib/fairdm/backups`. See
  [Back up a portal](docs/portal-developers/how-to/back-up-a-portal.md).

- **Backups are encrypted to a public key.** With `BACKUP_PUBLIC_KEY` set to an armoured OpenPGP
  public key, each database and media backup is written as a `.gpg` file only the private key
  opens. The deployment checks `fairdm.E700` (no key) and `fairdm.E701` (not a public key that can
  encrypt, a private key, or no `gpg`) report the setting. The runtime image carries `gnupg`. See
  [Back up a portal](docs/portal-developers/how-to/back-up-a-portal.md#encrypt-the-backups).

- **Backups follow the media to S3, and the scheduler runs in the images.** With the `S3_*`
  variables set, backups go to the media bucket under `backups/`, or to the bucket in the new
  `BACKUP_S3_BUCKET_NAME`, and the media archive leaves the backups out when they share a bucket.
  Retention only touches the backup location. The new warning `fairdm.W700` reports a production
  portal that keeps backups on its local disk. The images start Celery beat with the new `beat`
  command, and the development compose file gains a `celerybeat` service and a `backups` volume.
  See [Back up a portal](docs/portal-developers/how-to/back-up-a-portal.md) and
  [Deployment](docs/portal-developers/guides/deployment.md).

- **A portal restores from an encrypted backup with commands it already has.** `listbackups`,
  `dbrestore --decrypt` and `mediarestore --decrypt --uncompress --replace` of django-dbbackup read
  the backups in a one-off container whose gpg keyring holds the private key, and a key that does
  not match stops the restore before anything changes. See
  [Restore a portal from a backup](docs/portal-developers/how-to/restore-a-portal-from-a-backup.md).

### Changed

- **FairDM is published to PyPI.** Publishing a release uploads the package to PyPI, so a portal
  depends on `fairdm` from PyPI (`uv add fairdm`) rather than on a git source pinned to a release
  tag. The tutorial installs it that way.

- **Breaking for upgrades: production now requires `BACKUP_PUBLIC_KEY`, and a custom image needs
  `gpg`.** A production portal with no key, or with a key that cannot encrypt, stops at start-up
  with `fairdm.E700` or `fairdm.E701`. Set the variable to the armoured public key and install
  `gnupg` in an image you build yourself.
- **Breaking for upgrades: a portal's own `DBBACKUP_STORAGE` or `DBBACKUP_STORAGE_OPTIONS` must
  move to `STORAGES["dbbackup"]`.** django-dbbackup 5, which FairDM now requires at 5.3 or later,
  stops with an error when either setting exists. FairDM no longer sets them, so a portal that never
  set them has nothing to change. The default number of database backups kept falls from 10 to 4.
- **Breaking for upgrades: FairDM now installs django-literature 0.3.1 from PyPI, and references are
  `literature.Item`.** `Dataset.reference`, `Dataset.related_literature` and
  `DatasetLiteratureRelation.literature_item` point at `literature.Item` in place of
  `literature.LiteratureItem`, so a portal that already holds references must move its database
  across with `upgrade_literature` before it migrates. The **Literature** entry of the main menu
  opens the catalogue, which now lives at `/literature/` and not `/django-literature/`, and its
  add, edit, import and delete pages require the `literature.add_item`, `literature.change_item`
  and `literature.delete_item` permissions. django-select2 is no longer installed.
  `LiteratureItemFactory` builds an `Item` and takes `doi`, `year` and `authors`. See
  [How to upgrade a portal to django-literature 0.3](https://github.com/FAIR-DM/fairdm/blob/v0.3.0/docs/developers/how-to/upgrade-a-portal-to-django-literature-0-3.md).
- **Breaking for upgrades: every controlled term is stored as the address of a concept in a
  published vocabulary.** FairDM's description, date and identifier types, contributor roles and
  sample statuses are the concepts of the vocabularies in
  [FAIR-DM/fairdm-vocabularies](https://github.com/FAIR-DM/fairdm-vocabularies), each at an
  address under `https://w3id.org/fairdm/vocabularies/`, and are held through
  [django-controlled-vocabularies](https://pypi.org/project/django-controlled-vocabularies/) 0.4.1
  from PyPI. `Sample.status`, the `type` of every description, date and identifier row, and
  `ContributorIdentifier.type` are `ConceptField`s limited to their record type's collection, and
  `Contribution.roles` and the `keywords` of projects, datasets, samples, measurements and the
  portal identity are `MultiConceptField`s. Code that names a term names its address, through the
  constants in `fairdm.core.vocabularies`. A portal loads the vocabularies with
  `sync_vocabularies`, and a portal that already holds data converts it with
  `upgrade_vocabularies` before it migrates. `FAIRDM_PROJECT["keywords"]` lists the addresses of
  vocabularies, not Python classes, and no longer offers the contributor roles as keywords by
  default. The API gives a description, date or identifier type as its address, and a keyword's
  vocabulary as the vocabulary's address. The DataCite metadata still names each type and role
  as DataCite does. See
  [How to upgrade a portal to vocabulary addresses](https://github.com/FAIR-DM/fairdm/blob/v0.3.0/docs/developers/how-to/upgrade-a-portal-to-vocabulary-addresses.md).

### Removed

- **django-research-vocabs is no longer installed, and the migrations no longer refer to it.**
  `fairdm.core.vocabularies` holds the addresses of FairDM's vocabularies in place of its
  vocabulary classes. The unused choice lists in `fairdm.core.choices` and
  `fairdm.contrib.contributors.choices` are gone, as are `GRID` from the identifier resolvers and
  the `FairDMIdentifiers` duplicate in `fairdm.contrib.contributors.choices`.

- **Eleven runtime dependencies FairDM no longer uses are gone**: django-admin-extra-buttons,
  django-braces, django-classy-tags, django-contact-form, django-extensions, django-markdownx,
  django-orbit, django-setup-tools, django-social-share, django-widget-tweaks and flower. With them
  go the contact page at `/contact/` and its footer link, the Orbit dashboard at `/orbit/` and its
  middleware, the markdown preview address `/markdownx/markdownify/`, and the settings
  `DJANGO_SETUP_TOOLS`, `MARKDOWNX_MARKDOWNIFY_FUNCTION` and `ORBIT_CONFIG`. A portal that imports
  or installs one of these packages itself now declares it as its own dependency. A portal that
  wants a markdown editor installs django-markdownx and points its preview at
  `fairdm.utils.markdown.markdownify`. A portal database keeps the `orbit_orbitentry` table
  django-orbit created. Nothing reads it, and `python manage.py migrate orbit zero`, run before
  upgrading, drops it.

## [v0.2.1] - 2026-10-22

### Changed

- **FairDM requires django-mvp 0.31 and django-mvp-forms 0.8.**
- **The facts column on overview pages is a column of the page again.** On project, dataset,
  sample, measurement, person and organization pages, the facts sit in a narrow column beside the
  content, as they did before v0.2.0, and stack after the content below the `lg` breakpoint. The
  "At a glance" side panel is gone. A template that overrides `overview.side` or a block inside it
  keeps working. One that filled `page.side` on an overview page should override `overview.side`
  instead.

### Removed

- **`fairdm.contrib.theme` is gone.** It held nothing in use but the brand logo and icon, which
  now ship from `fairdm/static/img/brand/` at the same paths, so a portal that replaces
  `img/brand/logo.svg` or `img/brand/icon.svg` keeps working unchanged. A portal that lists
  `fairdm.contrib.theme` in its own `INSTALLED_APPS` must remove it.
- **`fairdm.contrib.generic` is gone.** `TaggedItem`, the model behind every record's free
  keywords, moves to `fairdm.models`, and `KeywordForm` to `fairdm.core.forms`. The other forms in
  the app were used by nothing and are deleted, and FairDM no longer depends on
  django-extra-views. Running `migrate` renames the `generic_taggeditem` table to
  `fairdm_taggeditem` and keeps every keyword.

  Upgrading:

  1. Run `python manage.py migrate`. It records the new `fairdm` migration as applied, because
     your database already has the table, then renames the table and moves the model's content
     type and permissions to the `fairdm` app.
  2. Remove `fairdm.contrib.generic` from `INSTALLED_APPS` if your portal lists it itself.
  3. Change `from fairdm.contrib.generic.models import TaggedItem` to
     `from fairdm.models import TaggedItem`, and
     `from fairdm.contrib.generic.forms import KeywordForm` to
     `from fairdm.core.forms import KeywordForm`. The other forms and formsets in that module are
     gone with nothing in their place.
  4. Search your own migrations for `"generic"`. A dependency on `("generic", "0001_initial")`
     keeps working, because Django maps it to the new migration. A field that names
     `"generic.TaggedItem"` must name `"fairdm.TaggedItem"` instead.
  5. If you use django-extra-views yourself, add it to your portal's dependencies. FairDM no
     longer installs it.

## [v0.2.0] - 2026-10-21

### Added

- **FairDM declares the image and database a portal runs on.** `[tool.fairdm.platform]` in
  `pyproject.toml` records the base image version (`image`) and the `postgis/postgis` tag
  (`postgis`) this FairDM is tested on. A portal uses the versions declared by the FairDM it pins,
  and moves its image and database when it moves FairDM. FairDM's own test and image workflows read
  the PostGIS tag from the same table. See
  [Deployment](docs/portal-developers/guides/deployment.md)
  and [ADR 0036](docs/adr/0036-fairdm-declares-the-image-and-database-a-portal-runs-on.md).
- **Base images for building a portal's production container.** `docker/Dockerfile` builds a
  runtime image (Python 3.13, uv, the PostgreSQL client library, GDAL, GEOS and PROJ, and a
  non-root user) and a development image (the same, plus git and build tools). Neither contains
  FairDM: a portal installs its locked dependencies on the development image and copies them onto
  the runtime image, as `docker/portal.Dockerfile` shows. A container's default command applies
  migrations, collects static files, then serves with gunicorn, and stops at the
  first step that fails. `PORT` changes the port, and the command `worker` starts a Celery worker
  instead. Executable files in `/docker-entrypoint.d/` run as start steps after `collectstatic`
  and before the server, in name order. `docker/smoke-test.sh` checks the images and a portal
  built on them, on every pull request, and the test suite runs inside the development image.
  The images have a version of their own: the Image Release workflow, run from the Actions tab,
  publishes `ghcr.io/fair-dm/fairdm:<version>` and `ghcr.io/fair-dm/fairdm:<version>-dev` and
  never moves a tag it has published. See
  [Deployment](docs/portal-developers/guides/deployment.md).
- **The `docker-compose.yml` development stack works again.** It builds the development image,
  mounts the checkout, and starts PostGIS, Redis, the development server and a Celery worker with
  `docker compose up`. `compose/django/Dockerfile` is gone. The deployment guide shows a portal's
  own compose file on the same image.
- **Search fields for records, people and organizations.** A form or filter that chooses a
  project, dataset, sample, measurement, person or organization now searches on the server and
  loads twenty results at a time, so a portal with 100,000 samples answers a sample search with its
  first page in under a second. Each field offers only what the person using it may reach, refuses
  any other value when the form is saved, and keeps a stored link to a record the person cannot see
  as a private record without its name. Samples are found by name, local ID and identifier,
  people by name and ORCID, organizations by name and ROR identifier, and an identifier typed
  exactly is listed first. The fields take `scope`, `depends_on`, `prefer`, `owner` and `type`, and
  list filters, the project list's tag filter, the publication, tag and ROR lookups and the forms
  and filters FairDM generates for registered types use them. Each address limits a caller with
  four new request limits, `autocomplete_anon_burst`, `autocomplete_anon_day`,
  `autocomplete_user_burst` and `autocomplete_user_day`. `python manage.py seed_record_search`
  seeds a walkthrough in development, and `--large` adds 100,000 samples. See
  [How to add a record field to a form](docs/framework/guides/record-fields.md),
  [Record fields](docs/framework/reference/record-fields.md) and
  [How callers are limited](docs/portal-developers/guides/the-api.md#how-callers-are-limited).

### Changed

- **FairDM requires django-mvp 0.30, django-mvp-forms 0.7, django-mvp-accounts 0.4 and
  django-mvp-compliance 0.3.** List and table pages show the filters that are not in the toolbar
  in a panel beside the results, in place of the Filter dialog. On narrower screens the panel is a
  drawer opened by the Filters button. The results update in place when a filter, the sort or the
  page changes. The facts column on project, dataset, sample, measurement, person and organization
  pages is now django-mvp's side panel, headed "At a glance". It sticks under the header from the
  `xl` breakpoint and now stacks below `xl` after the content, where it stacked below `lg` before.
  Alerts show their icons again. A number field with a unit is drawn as one joined control.

  Upgrading a portal:

  - A template that overrides `overview.side` keeps working. One that copied the old grid markup
    from `overview/page.html` should fill `page.side` instead.
  - A portal that set `--mvp-compliance-header-clearance` can delete that rule. django-mvp-compliance
    0.3 removed it and follows `--mvp-header-height`.
  - A list template that overrides `page.toolbar` or `page.panel` should read the "The filter
    panel" section of django-mvp's documentation.
- **Breaking: FairDM runs on Django 6.0.** The Django requirement is `>=6.0,<7.0`, so a portal
  moves to Django 6.0 when it moves to this FairDM. Django 5.2 is no longer supported.
  `django.contrib.postgres` is now in FairDM's installed apps: Django 6.0 refuses to migrate a
  database whose models use a PostgreSQL index without it, and every location field has one.
- **The development accounts are at `example.com`.** `create_dev_accounts` now creates
  `portal.administrator@example.com`, `data.curator@example.com`,
  `community.manager@example.com`, `portal.developer@example.com` and `regular.user@example.com`,
  matching the accounts the demo seeds create. `regular.user@example.com` is the account
  `seed_overviews` already makes, so the commands share it. Accounts an earlier run left at
  `fairdm.org` stay in a development database, and `fairdm.E501` no longer looks for them: delete
  them, or start from a fresh database. See
  [Development accounts](docs/portal-developers/reference/development-accounts.md).

- **Breaking: a list view takes its search and sort from its filterset.** FairDM requires
  django-mvp 0.29 and django-mvp-forms 0.6. A view that subclasses `FairDMListView` or
  `FairDMTableView` and declares `search_fields`, `max_search_words` or `order_by`, or that
  composes django-filter's `FilterView`, raises `ImproperlyConfigured` when its module is
  imported. Declare `mvp.filters.SearchFilter` and `mvp.filters.SortFilter` on the view's
  filterset instead, and name the fields drawn in the toolbar in `toolbar_filters`. The project,
  dataset, people and organisation lists follow this: the search is `q` and the sort is `o`, as
  django-mvp names them, and the sort keys are unchanged.
  The toolbar holds the search and the status on projects (a multiple choice, so several
  statuses can be selected at once), the search and the licence on
  datasets, the search, the active and the staff switches on people, the search and the country on organisations, and the search and
  the status on every sample and measurement listing that has them. Every other filter sits in
  the Filter dialog. A registered type's `search_fields` still names its searched fields, and the
  generated filterset carries a `q` filter over them. A configuration that overrides
  `get_filterset_class()` and builds the set with `FilterFactory` passes
  `search_fields=self.get_search_fields()`. See
  [How to move a list view's search and sort into its filterset](docs/framework/guides/views.md).
- **Range filters on registered types use a pair of range inputs.** Number and date range
  filters in a generated filterset draw django-mvp-forms' `RangeInput`, `DateRangeInput` and
  `DateTimeRangeInput`. Their query parameters are `<field>_0` and `<field>_1`, where they were
  `<field>_min` and `<field>_max` (numbers) or `<field>_after` and `<field>_before` (dates).
- **Image fields use django-mvp-forms' `ImageInput`.** The project, dataset, sample,
  measurement, person and organisation forms show the stored image and the newly chosen one,
  in place of easy-thumbnails' clearable input. The thumbnail is larger and opens the file
  picker itself; a person's image is drawn as a circle.
- **The sample and measurement filter sets search on `q`.** The search in `SampleFilter` and
  `MeasurementFilterMixin` is now the `q` parameter, a `mvp.filters.SearchFilter`, where it was
  `search`. A listing draws it as the one search box in its toolbar, and a filter set built on
  either class no longer shows a second search field in the Filter dialog.

### Removed

- **django-compressor and django-libsass are no longer dependencies.** No template in FairDM used
  `{% compress %}`, so the `compress` step could only fail, and the container start sequence no
  longer runs it. FairDM drops the `compressor` app, the `CompressorFinder` static finder, every
  `COMPRESS_*` setting and the `compress` step of the production setup sequence. A portal that
  uses `{% compress %}` or `django_libsass` adds `django-compressor` (and `django-libsass`) to its
  own dependencies, adds `compressor` to its `INSTALLED_APPS`, adds
  `compressor.finders.CompressorFinder` to `STATICFILES_FINDERS`, sets its own `COMPRESS_*`
  settings, and runs `python manage.py compress` before it serves.

  Upgrading:

  1. Remove the `compress` step from your own start command. A container or deployment script
     that runs `python manage.py compress` stops with `Unknown command: 'compress'`. If you build
     on FairDM's base images, their start sequence no longer runs it.
  2. Search your templates for `{% load compress %}` and `{% compress %}`. If you find none, you
     are done. If you find them, add `django-compressor` (and `django-libsass` if you compile
     SCSS) to your portal's dependencies, add `"compressor"` to `INSTALLED_APPS` and
     `"compressor.finders.CompressorFinder"` to `STATICFILES_FINDERS`, set the `COMPRESS_*`
     settings your templates rely on, and run `python manage.py compress` before the server
     starts, as a start step when you build on the base images.
- **`fairdm.utils` is no longer an installed app.** It was registered with the label `utils`
  only to serve its templates and static files. Those now live in `fairdm/templates/` and
  `fairdm/static/` at the same paths, so templates and static files resolve as before.
  `fairdm.utils` stays importable as a plain package of helpers. Code that looked up the `utils`
  app config (`apps.get_app_config("utils")`) no longer finds it.
- **Breaking: django-autocomplete-light, django-select2 and django-addanother are no longer
  dependencies.** FairDM's search boxes are built on django-tomselect, which replaces all three.
  The `dal`, `dal_select2`, `django_select2` and `django_addanother` apps, the `autocomplete/` and
  `select2/` addresses, the `autocomplete:concept`, `autocomplete:contributor` and
  `autocomplete:organization` address names, the `select2` cache and the `SELECT2_*` settings are
  gone. `ConceptSelect`, `ConceptMultiSelect`, `ContributorSelect2Widget`, `PersonSelect2Widget`,
  `OrganizationSelect2Widget`, `SelectizeWidget` and `CreatorsFormField` are removed, and
  `FieldInspector.suggest_widget` answers `Select` and `SelectMultiple` for a relation. The
  admin pages for people and datasets use Django's own `autocomplete_fields`.

  To move a portal:

  1. Search the portal for `dal`, `django_select2`, `django_addanother`, `ConceptSelect`,
     `ConceptMultiSelect`, `SelectizeWidget`, `CreatorsFormField`, `PersonSelect2Widget`,
     `OrganizationSelect2Widget` and `ContributorSelect2Widget`.
  2. Replace a field that chooses a project, dataset, sample or measurement with
     `ProjectChoiceField`, `DatasetChoiceField`, `SampleChoiceField` or
     `MeasurementChoiceField` from `fairdm.contrib.autocomplete.fields`, or the matching
     `...MultipleChoiceField`. Pass `scope="edit"` where the form places a record inside another.
     Replace a person or organization field with `PersonChoiceField` or `OrganizationChoiceField`.
     A `ModelSelect2Widget` with `search_fields` becomes the field of that kind, and the search
     lookups are the field's own.
  3. Replace a vocabulary field built with `ConceptSelect` or `ConceptMultiSelect` with
     `mvp_forms.widgets.TomSelectMultiple(counted=True)` on a model choice field of the
     vocabulary's concepts, or with a plain select for a short list.
  4. Replace `SelectizeWidget` and `CreatorsFormField` with a model multiple choice field and
     `TomSelectMultiple`, and keep the Creator role logic in the form's `save()`.
  5. Replace an admin's `formfield_overrides` that names a Select2 widget with
     `autocomplete_fields`, and give each target admin `search_fields`.
  6. Delete the routes `select2/` and `autocomplete/` from the portal's URL conf if it includes
     them, and the `select2` entry of `CACHES` and the `SELECT2_*` settings.
  7. If the portal still imports one of the three packages for its own code, add it to the
     portal's own dependencies and `INSTALLED_APPS`. django-select2 stays installed because
     django-mvp depends on it, but FairDM no longer adds it to `INSTALLED_APPS`.
  8. Run `python manage.py check` and the portal's tests.

### Fixed

- **Quantity fields can be edited.** A quantity field's form field was a plain number input, which
  dropped the stored value (it carries its units), so every quantity box on an edit page was empty
  and saving the page unchanged failed with "Enter a number." A quantity field is now edited as a
  number with a unit list, using django-pint's form fields, and an edit form shows the stored value
  in the field's base units with that unit selected. A value entered in another unit from
  `unit_choices` is stored converted to the base units. See
  [Special fields](docs/portal-developers/reference/model-fields.md).

## [v0.1.0] - 2026-10-16

### Added

- **A location on every sample and measurement, typed as decimal degrees in WGS 84.**
  A sample and a measurement have `location` (a point in WGS 84), `location_elevation` (metres
  above mean sea level) and `location_uncertainty` (metres), all optional and all their own: two
  samples at the same coordinates share nothing. The database refuses an elevation or an
  uncertainty without a point, and a negative uncertainty. A sample type shows the location input
  in its form when its registration lists `location` in its fields. The input takes
  latitude and longitude as signed decimal degrees, from -90 to 90 and from -180 to 180. Every
  coordinate is entered in WGS 84, with no reference-system input and no degrees, minutes and
  seconds, so a researcher whose notebook uses another system or notation converts it first;
  other systems are tracked in #512 and other notations in #513. `fairdm.utils.location.forms`
  has `LocationField`, `LocationWidget` and `LocationFormMixin`. A sample's page shows its elevation and uncertainty
  with its latitude and longitude to five decimal places, and `c-card.location` takes `elevation`
  and `uncertainty`. An organization has a `location` point of its own. Run `migrate` when upgrading. See
  [Locations](docs/framework/reference/location.md).

  Upgrading. Existing locations are not carried across, so follow these steps in order:

  1. Rename a field of your own that clashes. A sample type or a measurement type that declares a
     field called `location`, `location_elevation` or `location_uncertainty` fails to load once
     the upgrade is in place. A `location` text field or foreign key on a measurement type is the
     usual case. Rename the field, and move its data with a migration of your own, before you
     upgrade.
  2. Search your code and templates for what read the old record, and change each hit:
     - `location.latitude` and `location.longitude` read `location.y` and `location.x`. A
       template that still writes `{{ sample.location.latitude }}` renders nothing, with no error.
     - Filters on `location__x`, `location__y` and `location__crs` no longer apply. Use `inside`,
       `within_distance` and `nearest`, or filter on `location` itself.
     - `select_related("location")`, `prefetch_related("location")`, `autocomplete_fields` or
       `raw_id_fields` listing `location`, and a form or admin that lists `location` for a
       person, raise when they run or when Django checks them.
     - `PointFactory` is removed. Give a sample factory
       `location=Point(longitude, latitude, srid=4326)`.
     - Links to `/location/<lon>/<lat>/` and `Dataset.bbox` are gone. Use
       `Dataset.spatial_coverage(user)`.
     - Remove `FAIRDM_CRS`, `FAIRDM_X_COORD` and `FAIRDM_Y_COORD` from your settings.
  3. Export the coordinates you need to keep. The migrations drop the table behind `Point` and
     do not copy its rows to the samples.
  4. Run `migrate`, then enter the locations again. A sample's form takes them when its
     registration lists `location` in its fields, and an import file takes them in `latitude`
     and `longitude` columns, with the optional `location_elevation` and `location_uncertainty`.
  5. Check your registrations. A sample type or a measurement type shows the location input only
     when its `fields` list `location`. A type that listed no fields shows it already.

- **A measurement can record where it was made.** A measurement type shows the location input in
  its form when its registration lists `location`, and the measurement's page maps its own location
  and says it is the measurement's. A measurement with none of its own is where its sample is, but
  only for a viewer who may open the sample. `Measurement.effective_location_for(user)` and
  `MeasurementQuerySet.with_effective_location(user)` give that location, and the page's context
  carries it as `effective_location`. See [Locations](docs/framework/reference/location.md).

- **Find samples, measurements and organizations by where they are.** `inside(area)` takes a
  polygon or a `(west, south, east, north)` tuple and counts a point on the edge as inside.
  `within_distance(point, distance)` takes a `D` or metres and measures on the ground, and
  `nearest(point)` orders nearest first and carries `distance`. Each reads a spatial index and
  combines with `visible_to()`. A measurement's lookups take the viewer and find it by its own
  location, else its sample's for a viewer who may open the sample. See
  [Locations](docs/framework/reference/location.md).

- **The spatial coverage of a dataset and of a project.** `Dataset.spatial_coverage(user=None)` and
  `Project.spatial_coverage(user=None)` return the smallest box holding the locations the viewer
  may open, measurements included, or `None` when nothing is located. Locations on both sides of
  the 180th meridian give a narrow box with its western bound east of its eastern one. The
  collection tables' Latitude and Longitude for a measurement are its effective location for the
  viewer. See [Locations](docs/framework/reference/location.md).

- **The API returns a record's location as a GeoJSON point.** A sample and a measurement return
  `location`, a `Point` in WGS 84 with longitude first and the elevation as a third coordinate
  where one is recorded, and `location_uncertainty` in metres beside it. An organization returns
  `location` without an elevation, and a person returns none. A record with no location returns
  `null`, and a measurement returns only its own location, never its sample's. The three location
  fields are read-only. See [A record's location](docs/framework/reference/rest-api.md).

- **A location is four columns in tabular import and export.** Where a sample or measurement
  type's `fields` or `resource_fields` list `location`, its resource has `latitude`, `longitude`,
  `location_elevation` and `location_uncertainty` in place of one. Export writes the record's own
  values in WGS 84 decimal degrees, and a measurement never writes its sample's location. Import
  reads the coordinates as decimal degrees, with the location input's ranges, and reports a row it
  refuses instead of saving it. See
  [Locations](docs/framework/reference/location.md).

- **An organization's point is typed on its forms.** The organization's profile page, the form
  that adds an organization and the older profile form take a latitude and a longitude as decimal
  degrees in WGS 84, in place of the map input. An organization
  added from ROR still takes the coordinates ROR publishes, and a person placed on a map is placed
  at their primary affiliation's organization's point. See
  [Locations](docs/framework/reference/location.md).

- **A template tag that asks whether the viewer holds a level on a record.**
  `{% holds_level "edit" object as can_edit %}`, from `plugin_tags`, answers for the view, edit or
  manage level on a project, dataset, sample or measurement, decided as the record's own pages
  decide it. A template that fills a block of a record's page can guard what it adds without a
  view of its own. `plugins.holds_level(request, level, record)` asks the same from Python. See
  [Create a plugin](docs/framework/guides/plugins.md).
- **A landing page for visitors who have not signed in.** The address `/` now opens on a
  full-height hero and follows it with public figures, the portal's description, the latest
  datasets, the registered sample and measurement types, the community, new projects, the API, an
  invitation to join and a footer. Everything shown is what a visitor may open, and a section with
  nothing to show is left out. `HOME_PAGE_CONFIG` sets the hero's `eyebrow`, `title`, `lead`,
  `image` and `logo`. Each section sits in a `landing.<name>` template block and is a
  `c-landing.*` component, and `FairDMHomeView` reads each section's data from a `get_*` method
  a subclass can override. The
  listings' record cards are now the components `c-dataset.card` and `c-project.card`. See
  [Home page](docs/portal-developers/reference/home-page.md).
- **A keywords page on projects, datasets, samples and measurements.** Each record type has the URL
  name `keywords`, at `<record address>/keywords/`, reached from the Manage menu after the
  descriptions entry. The Manage menu now offers all six pages in one order on every record type: edit
  details, descriptions, keywords, key dates, identifiers and delete. The readiness items for
  keywords on a project's and a dataset's page lead to it. See
  [Record editing pages](docs/framework/reference/record-editing-pages.md).
- **A delete page on projects, datasets, samples and measurements.** Each record type has the URL
  name `delete`, at `<record address>/delete/`, reached from the last entry of the Manage menu. A
  sample and a measurement can be deleted through the portal for the first time. The page asks for
  the record's name, or a measurement's portal ID when it has no name, and says what goes with the
  record before anything is deleted. A record that cannot be deleted, such as a project with a
  public dataset or a sample with measurements, says what is in the way and offers no way to
  confirm. Measurements the viewer may not see are counted and not named. Afterwards a sample or a
  measurement leads to its dataset. `manage_menu` entries now carry a `destructive` flag. See
  [Record editing pages](docs/framework/reference/record-editing-pages.md).
- **Key dates and identifiers pages on projects, datasets, samples and measurements.** Each record
  type has the URL names `key-dates` and `identifiers`, at `<record address>/key-dates/` and
  `<record address>/identifiers/`, reached from the Manage menu after the descriptions entry. A
  measurement's dates and identifiers can be edited for the first time. A date is kept as
  precisely as it was entered, and a project and a dataset still refuse an end that falls before
  the start. New row sets `SampleDateInline`, `SampleIdentifierInline`, `MeasurementDateInline`
  and `MeasurementIdentifierInline` are in `fairdm.core.related_records`. See
  [Record editing pages](docs/framework/reference/record-editing-pages.md).
- **Legal documents, and a record of who agreed to them.** FairDM now installs
  [django-mvp-compliance](https://github.com/django-mvp/django-mvp-compliance) 0.2. A portal's
  privacy policy, terms and impressum are written in the admin under **Compliance**, published as
  pages under `/legal/`, and a signed-in person sees what they agreed to under **Agreements** in
  the account area. A signed-in person who has not agreed to a required document is sent to
  `/legal/agree/` before they go on. FairDM ships no documents, so nothing changes for anybody
  until a portal publishes one. Run `migrate` when upgrading, which creates the package's tables.
  A portal that already serves pages of its own under `/legal/` has to move them or leave the
  package's addresses out. See [Legal documents](docs/framework/reference/legal-documents.md)
  (#463).

### Removed

- **The `c-description-section` component and the `core/date.html` template.** Both used
  `{% partialdef %}`, a tag FairDM does not install, so neither could load, and nothing in FairDM
  used them.
- **The `Point` model and everything around it.** A sample's `location` is no longer a foreign key
  to a row that samples share, and existing locations are not carried across the upgrade. Removed
  with it: the page at `/location/<lon>/<lat>/` and the link to it in the sample and measurement
  collection tables, `PointForm`, `LatitudeWidget`, `LongitudeWidget`, `normalize_coordinate`,
  `serialize_dataset_samples`, `locations_for_dataset`, `bbox_for_dataset`, `PointFactory`, and the
  settings `FAIRDM_CRS`, `FAIRDM_X_COORD` and `FAIRDM_Y_COORD`. Code that reads
  `location.latitude` or `location.longitude` reads `location.y` and `location.x`, and a filter on
  `location__x`, `location__y` or `location__crs` has to change.
- **`Dataset.bbox`.** It was a dict of `min_x`, `max_x`, `min_y` and `max_y` over the samples'
  points. Use `Dataset.spatial_coverage(user)`, which returns a box with `west`, `south`, `east`
  and `north`, counts measurements too and leaves out what the viewer may not open. The DataCite
  metadata reads it for a visitor.
- **A person's `location`.** A contributor's `location` is gone. An organization has a point of
  its own, and where a person is placed on a map the point is their primary affiliation's
  organization's. A portal's profile form that listed `location` for a person has to drop it.
- **Five templates nothing rendered.** `dataset/dataset_create.html` was empty and no view named
  it. `dataset/plugins/overview.html`, `project/plugins/overview.html`,
  `sample/plugins/overview.html` and `measurement/plugins/overview.html` extended a
  `plugins/overview.html` that does not exist, so none of them could be rendered. The overview
  pages are drawn by `dataset/dataset_detail.html`, `project/project_detail.html`,
  `sample/sample_overview.html` and `measurement/measurement_overview.html`.
- **The landing page no longer extends `mvp/landing.html`.** A portal that filled its `page.hero`
  or `page.content` blocks in a `fairdm/landing.html` of its own moves that content into the
  `landing.<name>` blocks. `FAIRDM_LANDING_PAGE_HERO` in `fairdm.views.generic` is gone, replaced
  by the `HOME_PAGE_CONFIG` setting.
- **The project's Manage menu no longer has a contributors entry.** The Contributors tab is where
  a project's contributors are managed, as on a dataset.
- **The sample keywords page is replaced by the shared one.** The sample `Keywords` plugin,
  `KeywordsPlugin` (the module `fairdm.contrib.generic.plugins`) and the `urls` and `can_edit`
  entries of the sample overview context are gone, along with the Edit keywords item the sample
  template passed through the Manage menu. The address and URL name `sample:keywords` stay, and now
  serve the shared page. A portal that subclassed `KeywordsPlugin` for its own page builds on
  `FairDMUpdateView` and `Plugin`.
- **The project and dataset delete pages are replaced by the shared one.** The project `Delete` and
  dataset `Delete` plugins, the `overview-delete` URL names on both, `DeletePlugin`, the
  `show_delete_action` method, the `directory` and `crud_views` attributes and the
  `CRUDDirectoryMixin` base on both overview plugins, and the `urls.delete` entry of both overview
  contexts are gone, along with `visible_to_holder_of` in the project and dataset plugin modules.
  The address `<record address>/delete/` stays. A portal that reversed `overview-delete` reverses
  `delete` in the record's namespace instead, and a portal that subclassed `DeletePlugin` for its
  own page builds on `FairDMDeleteView` and `Plugin`.
- **A project's and a dataset's dates and identifiers are no longer rows on the details page.**
  They are edited on the key dates and identifiers pages. A portal that posted `dates-` or
  `identifiers-` fields to the `edit` page now posts them to `key-dates` or `identifiers`.
- **The sample's key dates page is replaced by the shared one.** `KeyDatesPlugin`, the sample
  `KeyDates` plugin and the `plugins/key-dates.html` template are gone. The sample's key dates
  address and URL name `sample:key-dates` stay, and now serve the shared page.
- **The project, dataset and sample editing pages are replaced by shared ones.** A project's
  `Update` and `Descriptions` pages, a dataset's, and a sample's `Edit` and `Descriptions` pages are
  gone, with the `overview-update` and `overview-descriptions` URL names on projects and datasets
  and the `/update/` address of both, the sample's `basic-information` page and its address, and
  `UpdatePlugin` and `DescriptionsPlugin` with the `plugins/descriptions.html` template. A project,
  a dataset, a sample and a measurement now have the URL names `edit` and `descriptions`, at
  `<record address>/edit/` and `<record address>/descriptions/`, reached from the Manage menu. The
  old addresses are not redirected. A portal that linked to one reverses `edit` or `descriptions`
  in the record's namespace instead, and a portal that subclassed `UpdatePlugin` for its own page
  builds on `FairDMUpdateView` and `Plugin`. See
  [Record editing pages](docs/framework/reference/record-editing-pages.md).

  Upgrading. Nothing in the database changes. Check your portal's own code for these:

  - **URL names on projects and datasets.** `overview-update`, `overview-descriptions` and
    `overview-delete` no longer exist. Reverse `edit`, `descriptions` and `delete` in the
    `project` or `dataset` namespace. The update address moves from `<record address>/update/`
    to `<record address>/edit/`, so a link written by hand to `/update/` answers 404.
  - **URL names on samples.** `sample:basic-information` no longer exists. Reverse
    `sample:descriptions` for the descriptions page and `sample:edit` for the sample's own
    fields. `sample:keywords` and `sample:key-dates` keep their names and addresses. A
    measurement has all six names in the `measurement` namespace.
  - **Classes you subclassed.** `UpdatePlugin`, `DeletePlugin`, `DescriptionsPlugin`,
    `KeyDatesPlugin` and `KeywordsPlugin` are gone, with the project, dataset and sample
    `Update`, `Edit`, `Descriptions`, `Keywords`, `KeyDates` and `Delete` plugins. A page of
    your own that edits or deletes a record builds on `FairDMUpdateView` or `FairDMDeleteView`
    together with `Plugin`. To change what the shared pages do, subclass the class in
    `fairdm.core.editing` and register it for your model. The project and dataset `Overview`
    plugins no longer build on django-mvp's `CRUDDirectoryMixin`, so the `directory` and
    `crud_views` attributes and the `show_update_action`, `show_descriptions_action` and
    `show_delete_action` methods are gone from them. A subclass that read one of these reads
    `manage_menu` instead.
  - **Templates.** `plugins/descriptions.html`, `plugins/key-dates.html` and
    `dataset/plugins/update.html` are removed. The row-set page is `editing/rows.html` and the
    delete page is `editing/delete_record.html`. A template that extended a removed name extends
    the shared page you need, or `form_view.html`.
  - **Overview context.** A sample's overview no longer sets `urls` or `can_edit`, and a
    project's and a dataset's no longer set `urls.delete`, `directory` or `crud_views`. Read the
    addresses from `manage_menu`, a list of entries each carrying a `label`, an `icon`, a `url`
    and a `destructive` flag, built by `fairdm.core.editing.manage_menu(request, record)`.
  - **Dates and identifiers.** A form of yours that posts `dates-` or `identifiers-` fields to
    the `edit` page posts them to the `key-dates` or `identifiers` page of the record.
  - **Your own Manage menu.** A template that overrides `overview.actions` to draw a Manage
    dropdown fills `overview.manage` instead, with `<c-actions.manage :entries="manage_menu">`
    and any extra entries in its slot. An override of `overview.actions` that keeps
    `{{ block.super }}` and draws its own dropdown shows two.
  - **Portal-wide change rights on samples.** The editing pages of a sample answer 404 to a
    person who holds `sample.change_sample` for the whole portal, has no level on the sample and
    may not see it. Give the people who should keep access a level on the sample or on its
    dataset, on the Contributors tab. A Data Curator is unaffected.
- `SamplePermissionBackend` and `MeasurementPermissionBackend`, with their modules
  `fairdm.core.sample.permissions` and `fairdm.core.measurement.permissions`. They passed a
  dataset's stored permissions down to its samples and measurements. A level on a dataset now
  reaches them, through `RecordLevelBackend`. A portal that names either backend in its own
  `AUTHENTICATION_BACKENDS` removes it.
- The receiver that withdrew a person's stored permissions when their credit was deleted. The
  level is on the credit and goes with it.
- `give_level` in `demo/seed/common.py`. `grant_team_rights` lists the account at the manage level.
- `Contribution.set_default_affiliation`. A contribution made without an organization holds none
  and is no longer given the person's primary affiliation. The Contributors tab selects the primary
  affiliation to begin with, and `Contribution.add_to()`, `Contributor.add_to()` and
  `add_contributor()` leave the organization empty unless one is passed.
- `UserProfileForm`, which nothing used. `PersonProfileForm` is the form a person edits their own
  profile with.
- The Statistics and Network tabs of a contributor's page. Both were blank.
- The templates `person/plugins/overview.html` and `organization/plugins/overview.html`. A
  contributor's page is drawn from `contributors/overview/person.html` and
  `contributors/overview/organization.html` now, so a portal that extended either old file extends
  one of those.
- The `overview/includes/pending_action.html` include is replaced by the `c-actions.pending`
  component, which no longer shows a "Coming soon" badge on the button. A portal template that
  includes the old file uses `<c-actions.pending label="..." reason="..." />` instead.
- **The two dependencies licensed under the GPL are gone**, so a portal built on FairDM is
  not obliged to adopt that licence. Markdown editing moves from martor to django-markdownx,
  and the signup gate django-invitations provided is now FairDM's own setting. Portals that
  customised either need a small change — the settings and template changes involved, and
  the one piece of markdown syntax that renders differently afterwards, are covered in
  [Rich text and markdown](docs/framework/guides/templates-and-components.md).
- **The `groups` fixture and its three empty, ungoverned groups are gone**, replaced by the four
  portal roles described below. A portal already using the three previous groups keeps every
  member: they are renamed in place, not deleted, the next time the database is brought up to
  date.
- **The `c-cards.statistic` component is gone.** Use `c-stats` with `c-stats.item` for a row of
  figures. A portal template that includes `c-cards.statistic` needs the same change.
- **`MeasurementDetailView` and the `measurement/detail.html` template are gone.** The measurement
  page is now the overview plugin's, drawn by `measurement/measurement_overview.html` and its
  `overview.*` blocks. A portal that subclassed the view or extended the template overrides the
  matching block or plugin method instead, as described in
  [Overview pages](docs/framework/reference/overview-plugins.md).
- **The `gis` extra and the GeoDjango code in `fairdm.contrib.location` are gone.**
  `pip install fairdm[gis]` no longer names an extra, and `djangorestframework-gis` is no longer a
  dependency of any kind. GeoDjango itself is now always installed, as described under Changed. Removed with it: the modules `fairdm.contrib.location.api`,
  `.serializers`, `.gis_utils`, `.managers` and `.db`, none of which could be imported on a default
  install, and `fairdm.contrib.location.utils.get_sites_within`, which queried a field `Point` does
  not have. Locations are still stored as x and y coordinates, and a dataset's bounding box is
  computed as before.

### Fixed

- **A dataset's DataCite metadata can be produced, and describes the area the dataset covers.**
  `build_metadata()` raised `TemplateSyntaxError` for every dataset, because the DataCite
  template loaded a `partials` tag library that FairDM does not install. The template now
  renders, a contributor's roles reach `contributorType`, and the `geoLocationBox` holds the
  dataset's spatial coverage for a visitor. A dataset with no public location carries no
  `geoLocations`. The template no longer reads `dataset.centroid`, which no dataset has. See
  [Locations](docs/framework/reference/location.md).
- **Organizations made or synced from ROR get their name, city, country and location.** ROR
  now answers in version 2 of its schema, and `RORTransform` and the background sync still read
  version 1. Creating an organization from a ROR ID raised `decimal.InvalidOperation` for every
  ID, and the sync saved no place at all. Both now request `https://api.ror.org/v2/` and read
  the display name, the aliases and acronyms, the links and the first location from the
  version 2 record. The sync also writes to the organization itself, where before its city
  never reached the saved organization. `Organization.from_ror()` returns the organization, as
  documented, where it raised `AttributeError` on the pair `RORTransform.update_or_create()`
  returns.
- **Labels, help text and page titles follow the language of the request.** The project and
  dataset list and create pages, the project form, the contributor forms and pages, the admin
  site titles, and the field names of locations, tags and the `added` and `modified` columns
  translated their text once, when the module was imported, so it stayed in whichever language
  was active at that moment. They now use `gettext_lazy`, as the rest of the package does.
- **Wikidata and Crossref Funder ID identifiers link to their resolver, and a type with no
  resolver gives no address.** The resolver table was keyed by display names (`Wikidata`,
  `Crossref Funder ID`) while identifiers store `WIKIDATA` and `CROSSREF_FUNDER_ID`, so the
  lookup found nothing and `get_absolute_url()` returned the text `None` followed by the value.
  `IdentifierLookup` is now keyed by the stored type, and `get_absolute_url()` returns `None`
  for a type with no resolver, such as a ResearcherID or a grant number. In the API, the
  `name_identifier` and `scheme_uri` of a Wikidata or Crossref Funder ID identifier now carry
  its address. If your code looks up `IdentifierLookup["Wikidata"]` or
  `IdentifierLookup["Crossref Funder ID"]`, use `"WIKIDATA"` and `"CROSSREF_FUNDER_ID"`.

  Upgrading:

  1. Search your code for `IdentifierLookup` and replace `IdentifierLookup["Wikidata"]` with
     `IdentifierLookup["WIKIDATA"]` and `IdentifierLookup["Crossref Funder ID"]` with
     `IdentifierLookup["CROSSREF_FUNDER_ID"]`.
  2. Search for calls to an identifier's `get_absolute_url()`. It returns `None` for a type with
     no resolver, so guard a link on the result:

     ```django
     {% if identifier.get_absolute_url %}
       <a href="{{ identifier.get_absolute_url }}">{{ identifier.value }}</a>
     {% else %}
       {{ identifier.value }}
     {% endif %}
     ```
- **A location's page renders.** `/location/<longitude>/<latitude>/` answered with a server
  error, because it asked for a card template per sample type and a page layout that were never
  in the repository. It now lists the samples taken at the location as the new `c-sample.card`
  component, one card for every sample type, and shows only the samples the viewer may see. An
  address that names no location answers "not found". See
  [Overview pages](docs/framework/reference/overview-plugins.md).
- **Selecting two keywords narrows the project list to the projects that carry both.** The
  keyword filters of `ProjectFilter` kept a project that carried either keyword, so each
  further keyword widened the list. See
  [Filtering by vocabulary](docs/framework/guides/record-fields.md).
- **The plugin guide and two docstrings no longer say an additional view takes its plugin's access
  rule.** A view listed in `extra_views` is decided by its own `check` and `permission` only, so a
  restricted plugin leaves its additional views open until each states the rule itself. The guide,
  `can_open` and `Plugin.plugin_class` now say so. No behaviour changed.
- **The sample filter no longer names private datasets a reader may not see.**
  `SampleFilterMixin` offered every dataset in the portal as a `dataset` choice. It now offers the
  public datasets and the private ones the requesting user may view, and a private dataset's key
  is refused as an invalid choice for anyone else. A filter set built without a request offers
  the public datasets only, so pass `request=request` when you build one yourself. See
  [Sample mixins](docs/portal-developers/reference/form-and-filter-mixins.md).
- **The add-person page accepts only people.** A POST naming an organization, or the placeholder
  account that stands for visitors, could list it on a record as a person. The page for adding a
  person now answers 404 for anything but a person, the page for adding an organization for
  anything but an organization, and `Crediting.add` refuses the placeholder account with the
  code `anonymous`.
- **A credit written through a base-class sample or measurement is found again.**
  `Crediting`, `Contribution.add_to()`, `Contributor.add_to()` and `add_contributor()` stored the
  credit against the base type when handed a record from `non_polymorphic()`, where nothing reads
  it. They now store it against the record's real type.
- **ORCID and ROR answers are kept for five minutes.** Repeating a search or opening a record
  just searched for sends no second request to the registry. The period is fixed. See
  [ORCID and ROR](docs/administrators/guides/orcid-and-ror.md).
- **A person's card and list row no longer name an organization from a pending or ended primary
  affiliation.** `Person.primary_affiliation()` and `Person.primary_organization` now give `None`
  unless the primary affiliation is verified (member or above) and has no end date, the rule the
  person's page already follows. The DataCite, Schema.org and CSL-JSON exports of a person, and
  `Person.as_geojson()`, read the same method and leave the organization out too.
- **The browser tab shows the FairDM icon in dark mode.** FairDM shipped `brand/icon.svg` and no
  `brand/icon_dark.svg`, so a browser set to a dark colour scheme was given django-mvp's own dark
  icon. FairDM now ships both. A portal that replaces `brand/icon.svg` with its own icon should
  replace `brand/icon_dark.svg` as well.
- **The description and date filters of the sample lists answer instead of failing.** On the
  portal's sample pages and in the API, filtering by description, "date after" or "date before"
  raised a server error, because the filters read fields the sample models do not have. They now
  read the description text and the key dates.

- **`PersonFactory` builds a new person on every call.** Its email was made from the random first
  and last name, and the factory returns the existing person when the email is already in use, so
  two calls that drew the same name gave back one person. Tests that then affiliated "both" people
  with one organization failed now and then on the unique person and organization rule. The email
  is now a sequence, `person<n>@fakeuser.org`. Passing an `email` that is already in use still
  returns that person.

- **The keywords form builds for every record type.** `KeywordForm` read a setting named after the
  concrete model, such as `FAIRDM_ROCKSAMPLE`, which does not exist, so it raised for every sample
  type. It now offers the free keywords field alone on every record type and reads no keyword
  vocabulary from settings. It shows a record's free keywords as chosen, saves them, and leaves the
  record's vocabulary keywords as they are. It no longer rebinds its own class to the model of the
  last record it was built for.
- **Signing in works in development without Redis.** With `DJANGO_ENV=development` and no
  `REDIS_URL`, every sign-in returned "429 Too Many Requests", because the rate limiter could not
  reach its cache. The development settings now hold every cache in memory when `REDIS_URL` is
  unset. They also run Celery tasks in-process in that case, which the settings had always
  claimed to do and never did. Other environments are unchanged.
- A portal's profile form that leaves the languages field out of `Meta.fields`, as the contributors
  guide says it may, raised `KeyError` when it was built. An organization form without the website
  field also hid the first stored link from the links field, so saving it dropped that link. Both
  forms now work without those fields.
- An organization created from ROR could not be saved from its editing page or in the
  administration interface, because `Organization.clean()` accepted only the bare ROR identifier
  and the identifier is stored as the full address. It now accepts both, and still refuses a
  malformed one.
- Saving a profile whose stored record fails validation on a field the form does not carry, such
  as a malformed identifier, answered with a server error. The form is now invalid, the problem is
  reported on the form as a whole and nothing is saved.
- Saving a profile returned to a page that failed with an unknown icon error while its "saved"
  message was waiting, because `MESSAGE_TAGS` still held the old Bootstrap tag names. The setting
  is removed, so Django's own message tags reach the alert. A portal that styles messages by the
  old tag strings needs to set `MESSAGE_TAGS` itself.
- `Contributor.get_update_url()` raised `NoReverseMatch` because it reversed a name no URL carried.
  It returns the address of the profile editing page.
- A person's own page now counts a primary affiliation toward their checklist only when it is
  verified and has not ended, as the header does, and `Person.get_location_display()` follows the
  same rule instead of naming the organization of a pending or ended primary affiliation.
- The Projects and Datasets figures on a contributor's overview, and its "View all" links, did
  not link to the matching tab.
- `reverse("account-center")` is `/account-center/` again after the update to django-mvp 0.25.
- **The contributor components did not render** (#349). `c-contributor.names` raised
  `TemplateDoesNotExist` on every use, and `c-contributor.avatar` drew Bootstrap markup the
  stylesheet does not define, with the text "None" in place of initials.

- **A measurement with no value recorded was shown as "None".** Wherever it was printed,
  including its breadcrumbs and lists of measurements, a measurement whose type declares a
  value but has none recorded read "None". It is now shown by its name, or by its portal ID
  when it has no name either.

- **Migrating any database other than `default` failed.** Ten data migrations queried
  through the ORM without saying which database they were being applied to, so they read
  and wrote `default` instead. A portal that migrates a second database — to check its
  migrations, to build a fresh copy, or to run a second tenant — got either an error about
  a column that exists in one of them and not the other, or a silent write to the wrong
  place. Each of those migrations now routes to the database it is given, and the test
  suite fails if a new one does not.
- **The ICP-MS example's admin form was missing every field the measurement itself
  carries** — its name, sample, dataset and image, along with the value it records. A
  measurement admin that lists its own fieldsets replaces the standard ones rather than
  adding to them, which the three demo measurement admins did not account for.
- **Deleting a project or dataset that has a person credited on it raised an error.** The
  record's credits are removed alongside it, and withdrawing that person's rights over the
  record was attempted after the record itself had gone. Every project and dataset created
  through the portal credits its creator, so this affected the ordinary delete path.
- **Crediting the same contributor twice through `add_contributor()` raised a database
  error** instead of adding the new roles to the credit already recorded. It now behaves
  like the other two ways of recording a credit, all three of which accumulate roles.
- **A deactivated account kept its management rights over an organisation.** The right is
  worked out from the person's affiliation each time it is checked, and that check did not
  consider whether the account was still active.
- Error messages naming an invalid URL, ORCID or ROR value could not be translated, because
  the value was substituted into the message before translation could look it up.
- **`ProjectFactory`, `DatasetFactory`, `PersonFactory` and `OrganizationFactory` no longer
  write a real image file on every instantiation.** Every portal that installs FairDM uses
  these factories in its own test suite, and none of them had asked for an image — so if
  your project's test suite creates projects, datasets, people or organisations, it has
  probably been filling its own `MEDIA_ROOT` with a new JPEG and a new directory per object,
  every test run, forever. Nothing removed them. A test that genuinely needs one now asks
  for it: `ProjectFactory(with_image=True)` produces exactly the placeholder the factory
  used to generate on its own, and `image=<file>` still takes a specific one.

### Changed

- **FairDM is released on GitHub, and a portal pins it to a release tag.** A merged release pull
  request creates the tag and the GitHub release. FairDM is not published to PyPI, because
  django-literature and django-research-vocabs are installed from git. A portal installs FairDM
  with a git source pinned to a tag, for example
  `fairdm = { git = "https://github.com/FAIR-DM/fairdm", tag = "v0.1.0" }` under
  `[tool.uv.sources]`, rather than to a commit.

- **FairDM runs on PostgreSQL with the PostGIS extension, and installs GeoDjango.** The database
  engine is `django.contrib.gis.db.backends.postgis` in every environment, whatever scheme
  `DATABASE_URL` uses, and `django.contrib.gis` is an installed app. There is no setting to run on
  plain PostgreSQL. A portal's database needs the PostGIS extension, and its server or image needs
  the GDAL, GEOS and PROJ libraries. The `development` module no longer uses SQLite: development
  reads `DATABASE_URL` or the `POSTGRES_*` variables like every other environment. `fairdm.E101`
  now refuses any engine other than PostGIS, where it refused SQLite before. `docker-compose.yml`
  starts PostGIS, Redis, a Celery worker and the development server, and the test suite runs
  against PostGIS locally and in CI. See
  [Technology stack](docs/about/technology.md) and
  [Configuration checks](docs/administrators/reference/configuration-checks.md).
- **The sign-in, sign-up and other entrance pages are laid out in two halves.** The form takes one
  half of the window. The other names the portal, gives its description and says who runs it, on
  a background in the theme's colours. Below 1024 pixels the form has the page. These pages drew
  one centred card before. A portal replaces the pane with a `cotton/entrance/aside.html` of its
  own, and the whole layout with `mvp_accounts/entrance/base.html`. See
  [Entrance pages](docs/portal-developers/reference/entrance-pages.md).
- **The django-mvp packages move to their latest releases.** django-mvp 0.28.2, django-mvp-forms
  0.4.0, django-mvp-accounts 0.3.0, django-mvp-charts 0.3.0 and daisy-cotton-ext 0.5.0. Nothing in
  FairDM's own code or templates needed changing. What a portal will notice:
  - The sign-in and sign-up pages are arranged differently, and show the portal's logo above the
    card. The passkey, emailed-code and ORCID buttons sit together, apart from the form, and the
    link to the other page is at the foot of the card. A portal that replaced
    `allauth/layouts/entrance.html` to change the frame around these pages moves that to
    `mvp_accounts/entrance/base.html`. See django-mvp-accounts'
    [0.3.0](https://github.com/django-mvp/django-mvp-accounts/releases/tag/v0.3.0).
  - Long help text and long checkbox labels on a form wrap on a narrow screen, where they used to
    push the form wider than the screen.
  - A form alert's dismiss button sits at the end of the alert. A portal that replaced
    `daisyui/layout/alert.html` adds `ms-auto` to the button in its own copy.
  - Search, telephone and colour inputs are drawn as daisyUI inputs. A portal that wrote the
    `input` class on one of those widgets by hand can remove it. See django-mvp-forms'
    [0.3.0](https://github.com/django-mvp/django-mvp-forms/releases/tag/v0.3.0) and
    [0.4.0](https://github.com/django-mvp/django-mvp-forms/releases/tag/v0.4.0) for the new
    widgets those releases add.
- **Projects, datasets, samples and measurements have a database index on `modified`.** The API's
  `modified_after` and `modified_before` filters, and ordering a list by `modified`, can use it
  where they scanned the whole table before. Contributors already had the index. Each of
  the four apps gains one migration that creates it, so run `migrate` when upgrading (#466).
- **The REST API is complete, and a portal with API clients or serializers of its own has changes
  to make.** See [The REST API](docs/framework/reference/rest-api.md) and
  [How callers are limited](docs/portal-developers/guides/the-api.md#how-callers-are-limited). What to change:
  - **Records refer to each other by short identifier, and no response carries a database number.**
    The `id` field is gone from every record. `project`, `dataset` and `sample` are
    `{"uuid", "url"}` objects, or `null` when the caller may not see the record, where they were
    numbers. A request names a parent by its short identifier, as a bare string or as that object,
    and a database number is refused. A serializer of your own declares each relation it adds as a
    `fairdm.api.serializers.RecordReferenceField` or a `StringRelatedField`.
  - **A relation filter matches on the short identifier.** `?dataset=`, `?sample=` and a type's
    filters on a project or a contributor take the related record's short identifier and refuse a
    database number. A filter on a relation whose model has no short identifier, such as a content
    type, is not offered. Every sample list takes `?dataset=` and every measurement list also takes
    `?sample=`.
  - **Every sample and measurement carries the common fields**, whatever its registration lists:
    `url`, `html_url`, `uuid`, `name`, `dataset`, `added` and `modified`, and `local_id` and
    `status` for a sample and `sample` for a measurement, then the metadata (`descriptions`,
    `dates`, `identifiers`, `keywords`, `contributors`). The fields a type declares come after
    them, and a measurement's measured values are included.
  - **Tokens come from the account pages, and the password login is gone.** A person creates a
    token at `/account/tokens/`, shown once and revocable, and a script sends it as
    `Authorization: Token <token>`. The addresses under `/api/v1/auth/`, which exchanged a
    password for a token and managed accounts, no longer exist, and `dj-rest-auth` and
    `djangorestframework-guardian` are no longer dependencies. The tokens are kept by
    django-rest-knox, which FairDM installs and configures through `REST_KNOX`. Existing Django
    REST framework tokens stop working, so scripts need new ones. A portal that listed
    `dj_rest_auth` or `rest_framework.authtoken` in its settings removes them.
  - **A serializer of your own builds on the base, and a registration is checked at start-up.** A
    serializer for a sample type must subclass `BaseSampleSerializer` and one for a measurement
    type `BaseMeasurementSerializer`, however it is supplied (`serializer_class` or an overridden
    `get_serializer_class`). Otherwise the portal refuses to load its API routes with
    `ImproperlyConfigured`. The check `fairdm.E600` reports at start-up, and in
    `manage.py check`, a registration whose API fields leave out a field the model requires.
  - **The two lists of registered types are removed.** `GET /api/v1/samples/` and
    `GET /api/v1/measurements/` answer `404`. `/api/v1/` links to every list, a list reports how
    many records the caller may see in `count`, and the generated API documentation describes each
    type.
  - **Every list takes `modified_after` and `modified_before`.** Each is an ISO 8601 date or
    date-time, compared with the record's `modified` time, so a harvester can ask for what changed
    since it last read. A value that cannot be read is answered `400`, naming the parameter, and
    both appear in the generated API documentation. They are added to every list by
    `FairDMFilterBackend`, which now stands in `REST_FRAMEWORK["DEFAULT_FILTER_BACKENDS"]` in place
    of django-filter's own backend.
  - **The API documentation describes each registered type.** On the documentation page the operations
    of every sample type are under `Samples` and those of every measurement type under
    `Measurements`, and each operation is titled with the type's plural name and what it does.
    A type's list operation carries the description from its registration, with the authority,
    the citation, the keywords and a link to the repository. A maintainer's name and email address
    are left out. Projects, datasets and contributors keep a heading each. The description of each type's record, and its
    `Patched` variant, is the type's own and its `title` is the type's `verbose_name`, where it
    was the base serializer's docstring. The schema gains a top-level `tags` list. The headings
    are built by `fairdm.api.schema.describe_api`, so a portal that replaces
    `SPECTACULAR_SETTINGS["POSTPROCESSING_HOOKS"]` keeps that hook in it.
  - **`FAIRDM_API_DOCS_URL` is removed.** Nothing read it. The API documentation is at
    `/api/v1/docs/`, and the sidebar has a single API entry that leads to it.
  - **New limits and page sizes, each a setting.** The rates `anon` and `user` (100 and 1,000
    requests an hour) are replaced by four in `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`:
    `anon_burst` (30/minute), `anon_day` (2000/day), `user_burst` (120/minute) and `user_day`
    (20000/day). A portal that set the old names changes them to the new ones, or the API fails
    with a missing-rate error. A page holds 100 records instead of 25 (`REST_FRAMEWORK["PAGE_SIZE"]`)
    and a caller may ask for up to 1,000 instead of 100 (the new `FAIRDM_API_MAX_PAGE_SIZE`). A
    refused caller receives `429` with a `Retry-After` header. Behind a proxy, set
    `REST_FRAMEWORK["NUM_PROXIES"]`, since the limits count per address only once it is set;
    `manage.py check --deploy` warns (`fairdm.W601`) until it is.
  - **The samples and measurements of a dataset that is public but not published are not public
    through the API**, as on the portal's pages. They are listed, counted and returned only to a
    person with a level on them. The dataset's own record stays readable.
  - **Any origin may call the API.** `CORS_ALLOW_ALL_ORIGINS` is now `True` for the addresses under
    `/api/`, to read and, with a token, to write. A portal's sign-in cookie is never accepted from
    another site. A portal that wants the old behaviour sets `CORS_ALLOW_ALL_ORIGINS = False` and
    lists its sites in `CORS_ALLOWED_ORIGINS`.

- **django-mvp's minimum is 0.28.1.** That release leaves the heading and divider out of a row set
  that is all a page holds, which the key dates and identifiers pages rely on. The `.editing-rows`
  wrapper in `editing/rows.html` and the stylesheet rule that hid the divider are gone, so a
  portal that overrides that template has no wrapper to keep. The release also redraws table
  pages as one surface, moves a row's heading closer to its fields and makes the browser toolbar
  colour follow the theme. See django-mvp's notes for
  [0.28.1](https://github.com/django-mvp/django-mvp/releases/tag/v0.28.1).
- **django-mvp moves to 0.28 and django-mvp-accounts to 0.2.** django-mvp now takes its basic
  components from daisy-cotton and puts the ones it keeps under an `mvp.` prefix. FairDM's own
  settings install `daisy_cotton`, so a portal that writes no templates of its own has nothing
  to do. A portal with its own templates checks them against django-mvp's upgrade notes for
  [0.27.0](https://github.com/django-mvp/django-mvp/releases/tag/v0.27.0) and
  [0.28.0](https://github.com/django-mvp/django-mvp/releases/tag/v0.28.0). The changes FairDM's
  own templates needed were these:
  - `<c-card>`, `<c-card.wrapper>`, `<c-avatar>`, `<c-dropdown>`, `<c-grid>`, `<c-group>`,
    `<c-text>`, `<c-data-field>`, `<c-form.formset>`, `<c-placeholder.card>`, `<c-section.hero>`
    and `<c-addons.share-dropdown>` are written with the prefix: `<c-mvp.card>`,
    `<c-mvp.avatar>` and so on. An unprefixed `<c-card>`, `<c-avatar>` or `<c-dropdown>` raises
    no error. It draws daisy-cotton's component of that name, which takes different attributes.
    FairDM's own components, such as `<c-card.details>` and `<c-contributor.avatar>`, keep their
    names.
  - `<c-menu.item>` takes `text` where it took `label`. This includes an entry a record's
    template adds to `<c-actions.manage>`.
  - `<c-menu.group label="…">` is a `<c-menu.title text="…" />` followed by its entries, and
    `<c-menu.divider />` is an empty `<li></li>`.
  - `<c-menu>` no longer fills its parent. Pass `class="w-full"` where it should.
  - `<c-avatar.group>` has no `size`. The overlap is a class, `-space-x-4` for what `sm` gave.
  - The `app.header.widgets` block of `base.html` is `app.navbar.end`.
  - `MVP_CONFIG["layout"]["navbar"]` has one widget list, `end`. `desktop.end` and `mobile.end`
    are no longer read.
  - On a table page the add button is in the `page.controls` block. `page.actions` is an empty
    block at the end of the toolbar.
- A listing with no records and no search or filter applied has no toolbar, so no search box. A
  search or filter that matches nothing gets a message of its own and a link that clears it.
- **A record names its people before its organizations.** Its overview and its citation take the
  people in the order set on the Contributors tab, then the organizations in theirs, so reordering
  a list reorders the citation. Which contributors are named, and how, is as before.
  `RecordOverviewPlugin.get_credits()` no longer falls back to a person's primary affiliation: a
  person credited with no organization is shown with none.
- **`Crediting.move(contribution, direction)` reorders a record's contributors**, `"up"` or
  `"down"` among its own kind, under the same row lock as the other changes. The Contributors tab's
  move page calls it. `Contribution.objects.people()` and `.organizations()` narrow contributions by
  kind, each in order.
- **Permissions stored in django-guardian for a project, dataset, sample or measurement grant
  nothing.** Bringing a portal up to date converts them once. Each permission of a person, and of
  each current member of a group, is mapped to a level (view, add or change, and delete or manage
  map to view, edit and manage) and the person is listed on the record at the highest level their
  permissions map to, under the record's own type. Contributors with no permissions are given the
  view level, an organization already stored with a person's entry is kept and listed on the
  record, and the converted permissions are deleted. Permissions stored for organizations and for
  models a portal defines are untouched. The conversion does not reverse.

  Upgrading. Bringing the database up to date converts the stored permissions. Check your
  portal's own code for these:

  1. Remove from `AUTHENTICATION_BACKENDS` the two backends that passed a dataset's permissions
     down to its samples and measurements, which lived in `fairdm.core.sample.permissions` and
     `fairdm.core.measurement.permissions`. Both modules are gone.
     `fairdm.contrib.contributors.permissions.RecordLevelBackend` is added to FairDM's own list.
     If your settings build the list themselves, add it after
     `fairdm.core.permissions.PolymorphicObjectPermissionBackend`.
  2. Replace granting access in code. `assign_perm` and `remove_perm`, guardian's or the ones in
     `fairdm.core.utils`, no longer give a person access to a project, dataset, sample or
     measurement. List the person at a level instead:
     `Crediting(record).add(person)`, then
     `Crediting(record).update(contribution, roles=[], level=ContributionLevel.EDIT)`.
  3. Replace `get_objects_for_user` on those four models, which no longer finds anything. Use
     `Dataset.all_objects.with_level(user, ContributionLevel.VIEW)`, or `accessible_to(user, level)`,
     which also includes every record for someone a portal role gives the right to change
     datasets. Call either on `Dataset.all_objects`, because `Dataset.objects` leaves private
     datasets out.
- **Creating a project or dataset, or a sample or measurement through the API, lists the creator
  at the manage level** and stores no permission. A superuser who creates one is not listed.
- **Deleting a sample or a measurement now needs the manage level** on it, on its dataset or on its
  project. The right to change a dataset used to be enough for a sample.
- On the update forms of a project, dataset, sample and measurement, visibility and the record it
  sits under (a project's owner, a dataset's project, a sample's or measurement's dataset) are
  offered only to someone who can manage the record. For anyone else they are left out of the
  form, so a request cannot change them. The API applies the same rule to a `PUT` or `PATCH`,
  answering 403, refuses a move that would leave the record with nobody to manage it with a 400,
  and accepts as a `project`, `dataset` or `sample` only a record the requester holds the edit
  level on, so a record is created only inside a parent they can edit. The project choices on the
  dataset create and update forms are limited the same way.
- The dataset choices on the sample and measurement forms and the measurement filter, the project
  choices on the dataset filter, and the count of other datasets in a project on a dataset's page
  read levels in place of stored permissions.

- Deleting an organization no longer fails while a contribution names it as the organization a
  person is credited from. `Contribution.affiliation` is set to none, and the person stays on the
  record. The migration changes the column's `on_delete` and no data.
- `c-contributor.item` and `c-contributor.card.person` show the organization named on a
  contribution they are given, or none when it names none. They no longer fall back to the
  person's primary affiliation for a contribution. Given a person, they show it as before.
- A contributor's Projects and Datasets tabs, and the figures and cards on their overview, list
  only public projects and public datasets, and a public dataset inside a private project is left
  out. This holds for every viewer, including the contributor and the members of a private
  project.
- **The contributor components were rebuilt on django-mvp and DaisyUI, and some attributes
  changed.** `c-contributor.names` no longer takes `role` or `separator`, `c-contributor.name` and
  the person and organization cards take the contributor as an attribute rather than reading it
  from the context, and `c-contributor.avatar` takes a size token rather than pixels. The
  components are described in [Contributors](docs/framework/reference/components.md).

- **The project is built and developed with uv instead of Poetry.** Contributors run
  `uv sync` to install and `uv run` in place of `poetry run`. The lockfile is now `uv.lock`,
  and the published package is built with hatchling.
- **Django 5.1 is no longer supported.** It reached end of life, and the development toolchain
  now requires Django 5.2 or later. The Django requirement is `>=5.2,<6.0`.
- **The demo application moved from `fairdm_demo/` to `demo/`** and is imported as `demo`. Its
  Django app label changed with it, which moves the database tables it owns. Nothing about how it
  behaves changed. Portals that install it, import from it, or name its models by label need a
  small change.

  Upgrading:

  1. If you install the demo application in your own portal, change the name you pass to
     `fairdm.setup()` from `apps=["fairdm_demo"]` to `apps=["demo"]`.
  2. If you import from it, change the import path, for example `from fairdm_demo.factories import
     RockSampleFactory` to `from demo.factories import RockSampleFactory`.
  3. If you refer to its models by label in `ForeignKey` strings, `apps.get_model()` calls,
     permission codenames or content-type lookups, replace `fairdm_demo` with `demo`.
  4. If you have a database holding demo data, the simplest path is to drop and recreate it. To
     keep the data, do all of this before you start the application under the new name and
     before running `migrate`:
     - Rename each of the application's tables from `fairdm_demo_<model>` to `demo_<model>`.
     - In `django_migrations`, set `app` from `fairdm_demo` to `demo` for its rows.
     - In `django_content_type`, set `app_label` from `fairdm_demo` to `demo` for its rows.
       Permissions follow, because they reference a content type by id.

     If the application has already started under the new name, the content type step fails on
     a uniqueness error, because Django has created a `demo` row beside the `fairdm_demo` row for
     each model. Delete the newly created `demo` rows first, then run the step.
- Withdrawing a contributor's rights when their credit is deleted now happens in one place
  rather than two. The behaviour is unchanged for every path that already worked.
- **A model-level permission held through one of the four portal roles below now applies to
  every instance of that model**, not only the record it was granted for. A permission granted
  any other way — directly to a person, or through a group the portal made up itself — is
  unchanged from before. See [Portal roles](docs/administrators/guides/portal-roles.md).
- **The `has_permission` template tag no longer treats membership in a group named directly
  in a template as authorization on its own.** It now asks Django's ordinary permission check
  for each permission string passed to it, so a template using the bare codename spelling its
  `user_permissions` context convention expects (for example `change_dataset`) no longer
  matches for anyone — use the app-labelled form (`dataset.change_dataset`) instead.
- **django-mvp moves to 0.23 and django-accounts-center to 0.8.** django-mvp took over the
  Account Center that django-accounts-center used to provide, and django-accounts-center
  dropped its own copy in the same release cycle, so the two versions move together. A portal
  with a view of its own still setting the pre-0.16 `has_<action>_permission` attributes
  renames them to `show_<action>_action` — django-mvp now raises `ImproperlyConfigured` rather
  than reading them. A portal setting `MVP_CONFIG["layout"]["sidebar"]["footer"]` drops the
  key — the sidebar footer is now a fixed composition that already draws a superset of what
  that list configured, and django-mvp only warns and discards the setting. A portal including
  `dac.urls` for its Account Center route mounts `mvp.urls` at the same prefix, immediately
  above it, since the landing page and its `account-center` URL name now come from django-mvp.
- The development settings accept any host name, so a development server answers under the
  machine's network name as well as `localhost`. Production is unchanged: its allowed hosts
  still come from `DJANGO_SITE_DOMAIN` and `DJANGO_ALLOWED_HOSTS`, and a wildcard there still
  fails the configuration checks.
- **django-mvp moves to 0.26, and django-mvp-accounts replaces django-accounts-center.**
  Forms are now drawn by django-mvp-forms as daisyUI components, and the sign-in, sign-up and
  account management pages come from django-mvp-accounts. FairDM's own settings carry all of
  it, so a portal that changes none of the following has nothing to do:
  - A portal that lists `crispy_tailwind`, `dac` or `dac.allauth` in its own `INSTALLED_APPS`
    removes them. `mvp_forms` and `mvp_accounts` are already installed by FairDM.
  - A portal that sets `CRISPY_TEMPLATE_PACK` or `CRISPY_ALLOWED_TEMPLATE_PACKS` to `tailwind`
    sets `daisyui`, or drops the setting.
  - A portal template that loads `tailwind_filters`, or overrides a template under `tailwind/`,
    drops the load and moves the override to the matching template under `daisyui/`.
  - A portal that includes `dac.urls` includes `allauth.urls` instead. The addresses under
    `account-center/` are unchanged.
  - A portal that lists `dac.icons.DAC_ICONS` in `EASY_ICONS` removes it, and one that overrides
    a `cotton/dac/` component removes the override, since nothing draws it any more.
  - The `ACCOUNT_MANAGEMENT_GET_AVATAR_URL` setting is gone. Nothing read it.
  - A portal that builds its own stylesheet runs `python manage.py mvp_tailwind` again.
- **django-mvp moves to 0.24, and FairDM now requires django-mvp-charts and pyecharts.** The
  overview pages draw their charts with them, so a portal installing FairDM gets both, and adds
  `mvp_charts` to `INSTALLED_APPS` if it does not build its apps from FairDM's own list.
- **Breadcrumbs show the full name of each page** instead of a shortened one.

### Added

- **A measurement can be edited through the portal.** Its overview page gains a Manage menu, and the
  edit details and descriptions pages open at `/measurement/<uuid>/edit/` and `/descriptions/`.
  Every registered sample and measurement type receives both pages with no work by the portal
  developer.
- `RecordEditingPage`, the class the shared editing pages inherit, which decides who may open a
  page on every request. A visitor is sent to sign in, a signed-in person who may see the record and
  may not use the page gets a 403, and someone who may not see the record gets a 404. A private
  project's or dataset's edit page used to answer 404 to a signed-in person who could open the
  project.
- `<c-actions.manage>` and the `overview.manage` block, which draw the Manage menu on all four
  overview pages. A record's template adds its own entries through the component's slot.
- **Access to a project, dataset, sample or measurement is a level on a person's contribution**:
  view, edit or manage, each including the one before it. `RecordLevelBackend`
  (`fairdm.contrib.contributors.permissions`) answers every permission question about these
  records from the levels, reading up through the dataset and the project, so a level on a dataset
  reaches its samples and measurements and a level on a project reaches its datasets. Every
  permission the four models declare is mapped to a level, and a permission the table does not
  know is refused. `with_level(user, level)` on the four querysets lists the records a user holds
  at least a level on, and `accessible_to(user, level)` adds every record for someone a portal
  role gives the right to change datasets. `Crediting.update` takes a `level`, refusing one
  below what the person holds from above with the code `below_inherited`, and
  `Crediting.make_creator` lists whoever made a record at the manage level.
- The Contributors tab, and every page of it, opens exactly when the record's overview does, and
  shows what each person may do to people who can manage the record only.
- **A record always keeps someone who can manage it.** `Crediting.update` and `Crediting.remove`
  refuse, with the code `last_manager`, a change that would leave a project, dataset, sample or
  measurement with nobody who can sign in and holds the manage level on it or on the record above,
  whoever asks. The edit page shows the refusal beside the level, and the page for removing a
  contributor offers no way to go ahead. `Crediting.would_leave_no_manager` answers the question
  without changing anything. A dataset, sample or measurement cannot be moved to a project or
  dataset that would leave it without a manager: `clean` refuses it with the code `no_manager`.
  Every change to a record's contributors first locks the record's row, so two changes to one
  record cannot overlap. Merging two profiles that are listed on the same record keeps the higher
  level, and no stored permission row is copied for these four kinds of record. See
  [Contributor credit](docs/users/guides/contributors.md).
- A person credited with `Contribution.add_to()`, `Contributor.add_to()` or `add_contributor()`
  for the first time starts at the view level.
- `ManagerOnlyFieldsMixin` in `fairdm.core.forms`, and `CreatorCreditMixin` in
  `fairdm.api.serializers`.
- A data migration, `contributors.0023_levels_from_stored_permissions`, which turns the permissions
  stored for projects, datasets, samples and measurements into levels. See Changed.

- The pages for adding a person and adding an organization to a record offer three ways side by
  side: someone already in the portal, someone looked up in ORCID or ROR, and someone entered by
  hand. A registry match makes a profile with the name and the identifier, or uses the profile the
  portal already holds under that identifier. A person entered by hand needs both names, and no
  email address is asked for or kept. A name the portal already has is offered before anything is
  made. A registry that cannot be reached leaves the other two ways working.
  `Orcid` and `Ror` in `fairdm.contrib.contributors.services.registries` search, fetch and make
  the profiles, and raise `RegistryUnavailable`. The portal's server needs to reach
  `pub.orcid.org` and `api.ror.org`. See [Contributor credit](docs/users/guides/contributors.md)
  and [ORCID and ROR](docs/administrators/guides/orcid-and-ror.md).
- The organization a person is credited from on a record is chosen when the person is added and on
  the edit page: one of their affiliations with the primary one selected, another organization by
  name, or none. It is kept with the record, listed among the record's organizations once, and
  does not follow the person's profile. An organization cannot be removed from a record while
  anyone on it is credited from it, and the refusal names them. `Crediting.add()` and
  `Crediting.update()` take an `organization`, `Crediting.credited_from()` reports who is credited
  from each organization, and `Crediting.remove()` raises `ValidationError` with code
  `credited_from`. See [Contributor credit](docs/users/guides/contributors.md).
- Projects, datasets, samples and measurements have a **Contributors** tab, including every sample
  and measurement type a portal registers. It lists a record's people and organizations separately,
  and people who manage the record add a person or an organization already in the portal, set a
  contributor's contribution roles and remove a contributor. A signed-in person who cannot manage
  the record is refused and a visitor is sent to sign in. The overview of every record leads its
  People card to the tab through `people_url`.
- `Contribution.level` stores what a person may do on a record: `ContributionLevel.VIEW`, `EDIT` or
  `MANAGE`. `RecordAccess(record)` in `fairdm.contrib.contributors.access` reads it for the record
  and the records above it, and `Crediting(record)` in
  `fairdm.contrib.contributors.services.crediting` is the one place a record's contributors change.
  The migration adds an empty column; existing contributions hold no level until a person is given
  one. `Person.can_sign_in()` is the rule that decides whether an account is in use, which
  `Person.is_editable_by()` now asks. See
  [The Contributors tab](docs/framework/reference/crediting.md) and
  [Contributor credit](docs/users/guides/contributors.md).
- **A Data Curator can step in on any record.** Holding the Data Curator role, a person opens any
  project, dataset, sample or measurement and manages its contributors without being listed on it,
  and is refused what anyone is refused: removing or lowering the last person who counts as able to
  manage it, and removing an organization people are credited from. The other roles gain nothing
  here, and no role holds a permission it did not hold before. See
  [Portal roles](docs/administrators/guides/portal-roles.md#data-curator).
- `manage.py seed_contributors` loads every state of the Contributors tab, including a private
  dataset the seeded Data Curator account (`data.curator@fairdm.org`) is not listed on and whose
  only manager cannot sign in. `--keep-records` adds what a newer version needs to an earlier run's
  records without changing their addresses. `manage.py seed_profiles` credits each person it
  affiliates from their primary affiliation. See
  [Development accounts](docs/portal-developers/reference/development-accounts.md).
- A person can edit their own profile. The edit action in the header of their page, the prompt to
  write a biography and the photo, biography and links items on their checklist now lead to a page
  for changing the photo, given and family name, display name, alternative names, biography, links and languages. While the
  account is active nobody else is offered it, and a request for it by anyone else is refused. A portal changes the fields by
  naming its own form in the new `FAIRDM_PROFILE_FORMS` setting. A portal that overrides
  `contributors/overview/person.html` keeps the disabled edit button, the disabled prompt and the
  unlinked checklist items until it adopts the new `can_edit` and `update_url` values. See
  [Editing a profile](docs/framework/reference/profile-forms.md).
- An organization's owner and administrators can edit its profile. **Edit details** in the
  **Manage** menu, the description prompt and the logo, type, city and country, description and
  website items on its checklist now lead to a page for changing the logo, name, alternative names,
  type, the organization it is part of, city, country, description, website and other links. An
  ordinary member, a stranger and a Data Curator are not offered it, and a request for it by any of
  them is refused. A portal changes the fields through the `organization` entry of
  `FAIRDM_PROFILE_FORMS`. A portal that overrides `contributors/overview/organization.html` keeps
  the disabled **Edit details** entry, the disabled description prompt and the unlinked checklist
  items until it adopts the new `can_edit` and `update_url` values. See
  [Editing a profile](docs/framework/reference/profile-forms.md).
- `Organization.get_descendant_ids()` returns every organization beneath one, at any depth. An
  organization can no longer be made part of itself or of one of its own sub-organizations, in the
  editing page or in the administration interface.
- A Community Manager can edit the profile of any organization and of any person who does not have
  an active account: one nobody has claimed, one whose owner has not yet signed in, and one whose
  account has been deactivated. A Community Manager who does not keep an organization is offered a
  single **Edit details** button and no checklist. A person with an active account stays the only
  one who can edit their profile, including an account that signed in without being marked claimed.
  An edit is not marked as the Community Manager's, and it does not claim the profile, activate the
  account or change an organization's members. The Data Curator and Developer roles give no right
  to edit a profile, and the permissions of every role are unchanged.
- `PortalRoles.is_held_by(user, role)` says whether a user is an active member of a role's group.
- `manage.py seed_profiles` creates `admin.user@example.com`, `member.user@example.com` and
  `former-admin.user@example.com` around the organization `regular.user@example.com` owns, and
  `community-manager.user@example.com` and `data-curator.user@example.com`, which hold those roles.
- `Contributor.is_editable_by(user)` says whether a user may edit a contributor's profile in the
  portal. `LinesField` is a form field for a list typed one entry per line.
- A person's page now tells a visitor who the person is, where they work, whether their ORCID iD
  is authenticated, which public projects and datasets they are credited on, the contribution
  roles they hold and who they work with most. The side column lists their identifiers, links and
  affiliations. An unclaimed profile and an inactive account each say so, and capabilities FairDM
  cannot offer yet, such as claiming a profile or contacting the person, are shown as not
  available. The blocks are described in
  [Overview pages](docs/framework/reference/overview-plugins.md), including the new
  `overview.name`.
- An organization's page now shows what it is, where it sits among the organizations around it,
  its current members with the people who run it marked, and the public projects it owns or is
  credited on and the public datasets inside the projects it owns. Its members' own credits are
  not counted as the organization's. The people who keep the record see a checklist, and a
  signed-in person who is not a member is shown asking to join as not available yet. The blocks
  are described in
  [Overview pages](docs/framework/reference/overview-plugins.md).
- The Projects and Datasets tabs of an organization list the same records as its overview, so a
  figure on the page equals the number of entries behind its link.
- A person sees a checklist of what a complete profile has on their own page, with editing the
  profile offered as not available yet, and the owner and administrators of an organization see
  the checklist of its record and a menu of management actions. Nobody else sees either, whatever
  their portal role. Who sees what is described in
  [Overview pages](docs/framework/reference/overview-plugins.md).
- The card `c-card.hierarchy`, and `Organization.get_current_memberships()`, `has_member()`,
  `is_managed_by()`, `get_hierarchy()`, `get_public_projects()` and `get_public_datasets()`, are
  documented in [Cards](docs/framework/reference/components.md) and
  [Contributors](docs/framework/reference/contributor.md).
- The cards `c-card.records`, `c-card.roles`, `c-card.links` and `c-card.affiliations`, and the
  `c-missing` notice, are documented in
  [Cards](docs/framework/reference/components.md).
- `Contributor.get_public_projects()`, `get_public_datasets()`, `get_visible_contributions()`,
  `get_role_counts()`, `get_collaborators()` and `to_public_schema_org()`, and the helpers in
  `fairdm.contrib.contributors.profiles`, are documented in
  [Contributors](docs/framework/reference/contributor.md).
- `manage.py seed_profiles` loads a person and an organization in every state the pages answer for.
  It refuses to run outside development.
- Pillow is a declared dependency of FairDM.
- **Components for showing contributors.** `c-contributor.item`, `c-contributor.row` (a list
  row with an `actions` slot), `c-contributor.byline`, `c-contributor.stack`,
  `c-contributor.summary` and `c-contributor.affiliation` join the existing name, names, avatar and
  card components. Each takes a person, an organization or a contribution. They are described in
  [Contributors](docs/framework/reference/components.md).
- **The person card shows the portal roles a person holds**, as a badge per role.
- **`Person.objects.for_cards()`** prefetches everything a person's card reads, so a page listing
  people costs the same number of queries however many it shows. The people listing and the team
  page use it. `Person.primary_organization`, `Person.portal_roles`, `Organization.summary` and
  `Contributor.is_organization` are new, and `get_initials()` now gives a person's given and family
  initials and an organization's leading acronym.
- **Avatars show contributors' photos and logos.** FairDM sets django-mvp's avatar resolver, so
  every `<c-avatar :for="...">`, including the signed-in user's in the menu, draws the
  contributor's image, or their initials when there is none.

- **Projects, datasets, samples and measurements open on one consistent overview page.** The
  four pages share one layout (header, notices, a strip of figures, then content beside a side
  column of shared cards) and one list of `overview.` template blocks, documented in
  [Overview pages](docs/framework/reference/overview-plugins.md). The project page lists its five
  most recently updated datasets, charts records by type and growth by month, shows the team a
  readiness checklist, and counts for a visitor only the datasets they may see. The cards are
  the `c-card.*` components, described in
  [Cards](docs/framework/reference/components.md), and a portal changes a page by
  overriding one block, or one method of `RecordOverviewPlugin`, which every overview plugin now
  subclasses. Dates on these pages follow the active language, and every string on them is
  translatable.
- **The dataset page answers a reuser's questions in the order they ask them.** It shows whether
  the data is published and under which licence, charts of its records by type and how they grew,
  a timeline card of its key dates, its citation and its related publications worded from the
  publication's side. A public dataset that is not published shows a visitor its description,
  counts and charts, and never a record. The team sees a "Ready to publish?" checklist of seven
  required and three recommended items until the dataset is published. See [Overview pages](docs/framework/reference/overview-plugins.md).
- **The sample page follows the specimen, and a sample type adds its own fields by providing one
  template.** It shows the type and status, a timeline joining each step's date, people and
  notes, the measurements made on the sample (including those another team recorded in its own
  dataset), a citation in DataCite's form for a physical object, a map and the related samples.
  A measurement or related sample in a dataset the viewer may not see is counted and never named or
  linked. A portal gives a sample type its page with `<app_label>/<model_name>_overview.html`, a
  subtype inherits its parent type's page, and the demo's rock sample is the worked example. `SampleQuerySet` and `MeasurementQuerySet` now get `published()`
  and `visible_to()` from `fairdm.core.managers.RecordVisibilityMixin`. See
  [Overview pages](docs/framework/reference/overview-plugins.md).
- **The measurement page shows the result and how it was obtained, and a measurement type adds its
  own fields by providing one template.** It shows the result with its uncertainty, a timeline of
  how the measurement was set up, made and taken down, the sample it was made on as a small version
  of the sample's own header, the other measurements on that sample, a citation that suggests the
  dataset when the measurement has no DOI, and a map of the sample's location. A measurement follows
  its own dataset: it opens for everyone once that dataset is public and published, whatever the
  state of its sample's dataset, and a sample in an unpublished dataset is described as one and
  never named, linked or mapped. A portal gives a measurement type its page with
  `<app_label>/<model_name>_overview.html`, and the demo's XRF measurement is the worked example.
  See [Overview pages](docs/framework/reference/overview-plugins.md).
- **`manage.py seed_overviews` loads development data for the overview pages**, and creates
  `regular.user@example.com`, `staff.user@example.com` and `super.user@example.com` when they are
  missing. It refuses to run outside development, leaves an existing account as it is, and
  replaces only the projects it created. `fairdm.E501` now reports these three addresses on a
  portal that is not in development. See
  [Development accounts](docs/portal-developers/reference/development-accounts.md).
- **Description text now has a 20,000-character ceiling.** Project, dataset, sample and
  measurement descriptions previously had no length limit anywhere between the editing page
  and the database. The limit is well beyond any real abstract or methods note, so ordinary
  metadata is unaffected; it stops an accidental paste of an entire document from landing in
  a description field.

#### Portal roles (Feature 017)

- **Four portal roles replace the three ungoverned groups from before**: Portal Administrator,
  Data Curator, Community Manager and Developer, each declared with an exact, named permission
  set and installed into every portal automatically, every time its database is brought up to
  date. Editing a role's permissions by hand no longer sticks — the next update restores the
  declared set. See [Portal roles](docs/administrators/guides/portal-roles.md).

#### Portal configuration via `fairdm.setup()` (Feature 001)

- **A single production baseline, layered per environment**: `fairdm/conf/settings/` is production-grade in every environment, and each environment is an override laid over it. Layers apply in a fixed order, later winning: the baseline, FairDM's `conf/<environment>.py`, settings contributed by addons, the portal's `<environment>.py`, then anything the portal assigns after the `setup()` call.
- **Environments are selected by name, and found by existence**: `DJANGO_ENV` names the environment and defaults to `production`. An override module applies if it exists; an environment nobody ships a module for resolves to the production baseline, with no error. There is no list of permitted environment names.
- **The portal's override module is found beside its settings module**, so `config/production.py` works for the recommended project layout without FairDM assuming a directory name.
- **A misconfigured production portal refuses to start**: the production-critical checks — database, cache, secret key, allowed hosts and debug — run automatically whenever the settings in force are the production baseline, and report every failure in one message rather than stopping at the first. The exemption is `development` alone, the one environment FairDM ships a non-production override for. A typo, a case variant such as `Production`, or an empty `DJANGO_ENV` all resolve to the production baseline and are checked against it.
- **`manage.py show_config`** reports the layers considered for the current environment, which were found, and the layer that produced any given setting's final value.

#### Plugin System for Model Extensibility (Feature 008)

- **Declarative Plugin Registration**: Simple decorator-based registration system
  - `@plugins.register(Model)` decorator for registering plugins with model classes
  - Multiple model registration: `@plugins.register(Sample, Measurement)`
  - Global registry singleton for centralized plugin management
  - Auto-discovery of plugins.py modules in Django apps

- **Plugin Mixin Architecture**: Composable plugin behavior with Django CBVs
  - `Plugin` mixin combines with any Django class-based view (TemplateView, UpdateView, DeleteView, etc.)
  - Automatic URL routing under model detail pages (e.g., `/samples/<uuid>/plugin-name/`)
  - Built-in permission checking (model-level and object-level via django-guardian)
  - Automatic object access via `self.object` (standard Django CBV pattern)

- **Tab-Based Navigation**: Automatic tab generation from menu configuration
  - `menu = {"label": "...", "icon": "...", "order": 0}` dict-based configuration
  - Tabs sorted by `order` then `label` for predictable layout
  - Permission-filtered tabs (users only see tabs they can access)
  - Active tab detection for current plugin
  - Cotton component: `<c-plugin-tabs />`for rendering tab UI

- **Hierarchical Template Resolution**: Automatic template discovery  
  - Model-specific templates: `plugins/{model_name}/{plugin_name}.html`
  - Polymorphic model support: `plugins/{parent_model_name}/{plugin_name}.html`
  - Plugin default: `plugins/{plugin_name}.html`
  - Framework fallback: `plugins/base.html`
  - Explicit override via `template_name` attribute

- **Plugin Groups**: Namespace multiple plugins under shared URL prefix and single tab
  - `PluginGroup` composition class wraps related plugins
  - Shared URL namespace (e.g., `/samples/<uuid>/metadata/view/`, `.../metadata/update/`)
  - Single tab entry linking to default (first) plugin
  - Group-level permission checking

- **Permission System Integration**: Two-tier permission checking
  - Model-level permissions: `permission = "app.change_model"` attribute
  - Object-level permissions: django-guardian integration in `has_permission()`
  - Visibility filtering: `check` function for polymorphic/conditional visibility
  - Helper: `is_instance_of(ModelClass)` for polymorphic filtering
  - Automatic 403 Forbidden on unauthorized access

- **Custom URL Patterns**: Override auto-generated URLs
  - `url_path` attribute for custom URL segments
  - `name` attribute for custom URL naming
  - Auto-generated slugified names from class name if not set
  - URL conflict detection via system checks

- **Reusable Plugin Base Classes**: Framework provides inheritablePlugin bases
  - `BaseOverviewPlugin`: Read-only overview with standard menu config
  - `BaseEditPlugin`: Form-based editing with permission checking
  - `BaseDeletePlugin`: Delete confirmation with success URL handling
  - Generic plugins: `KeywordsPlugin`, `DescriptionsPlugin`, `KeyDatesPlugin`
  - Portal developers inherit and customize for domain-specific behavior

- **Static Asset Management**: Django Media class integration
  - Declare CSS/JS dependencies via `class Media:` inner class
  - Automatic inclusion in template context as `plugin_media`
  - Support for both local files and CDN URLs
  - Template blocks: `{% block extra_head %}{{ plugin_media.css }}{% endblock %}`

- **Django System Checks**: Comprehensive validation (E001-E007, W001-W003)
  - **E001**: Missing required attributes (Plugin mixin or Django CBV)
  - **E002**: Duplicate plugin names for the same model
  - **E003**: URL path conflicts between plugins
  - **E004**: Invalid `template_name` (file doesn't exist)
  - **E005**: PluginGroup with empty `plugins` list
  - **E006**: PluginGroup contains invalid plugin classes
  - **E007**: URL prefix conflicts between plugin groups
  - **W001**: Invalid permission string (permission doesn't exist)
  - **W002**: Menu configuration missing required keys
  - **W003**: URL path contains invalid characters

- **Automatic Context & Breadcrumbs**: Plugins receive rich context automatically
  - `object`: Model instance (Project, Dataset, Sample, Measurement, etc.)
  - `tabs`: List of Tab objects for current model
  - `breadcrumbs`: Auto-generated navigation chain
  - `plugin_media`: Static assets if Media class defined
  - `view`: Plugin view instance for template access

- **Documentation & Examples**: Comprehensive guides for all user types
  - Developer guide: Creating plugins, inheritance patterns, advanced features
  - Portal admin guide: Managing plugins, permissions, troubleshooting
  - Demo app examples: 10+ working plugin implementations in `fairdm_demo/plugins.py`
  - Quickstart guide: Step-by-step plugin creation workflow
  - API documentation: Complete docstrings with usage examples

- **Testing Infrastructure**: Full test coverage for plugin system
  - 67 passing tests covering all 8 user stories
  - Unit tests: Plugin registration, tab generation, template resolution, permissions
  - Integration tests: URL routing, permission filtering, PluginGroups, context injection
  - System check tests: All error/warning validations
  - Demo app tests: Real-world plugin examples

#### Core datasets (Feature 004)

- A dataset records who created it.
- A dataset refuses a collection period that ends before it starts, in the administrative inline as
  well as on the record.
- Descriptions, dates and identifiers are all editable from a dataset's administrative page, and the
  list shows which datasets carry an abstract and a DOI.

#### Core samples (Feature 005)

- Creating a bare `Sample` — the polymorphic base every specimen type inherits from — is refused
  everywhere: through validation, a form, the administrative interface, direct saves and the
  manager, and even fixture loading. Only a registered specimen type (`RockSample`, `WaterSample`
  and so on) can be created.
- `Sample.objects` offers `with_related()`, `with_metadata()` and the new `with_keywords()`, each
  chainable with the others and with ordinary queryset methods, so a list of specimens loads with
  its dataset, location, descriptions, dates, identifiers, contributions and keywords in a number
  of queries that does not grow with how many specimens or related records there are.
- **A specimen can be given an IGSN.** The identifier vocabulary for samples previously listed
  identifiers for people, organisations and projects and contained no IGSN member at all, so the
  format check below it was unreachable. It now offers an IGSN and a DOI and nothing else.
- **Typed descriptions, dates and identifiers are validated.** A type outside the sample vocabulary
  is refused with a message naming it. The validators had never run.
- **A right granted on a specimen holds, and a right over a dataset reaches the specimens in it.**
  Reading a dataset confers reading its specimens; changing one confers changing them, deleting
  them and adding to it.
- **`SampleFormMixin` and `SampleFilterMixin` deliver what they document**, and are what the
  registry builds a specimen type's form and filter set from when the type supplies neither.
- The administrative interface finds a specimen by name, laboratory identifier or generated
  identifier, narrows by dataset, status or type, offers inline rows bounded by the vocabulary
  rather than by a hardcoded number, and reaches specimens in private datasets.

#### Core measurements (Feature 006)

- **A measurement type may nominate a `value` and, where the analysis produces one, an
  `uncertainty`, and gets formatted reporting for free.** `get_value()` and `print_value()` read
  those two fields and require nothing else from the type — no method to override, no string to
  build by hand. `ICP_MS_Measurement` ships with both fields as the worked example.
- **The quantity formatter is installed when the application starts, not the first time a
  template loads it.** A value read or rendered outside a template — in a shell, a management
  command, a test, an API response built without a template — now formats the same way a page
  does; previously it fell back to the unit library's own default formatting until some template
  happened to import the tag module that installed it.
- **The measurement type filter offers every registered type, not a fixed pair of applications.**
  It previously drew its choices from two hardcoded application labels, so the measurement record's
  own type was absent from the list, every unrelated model in those two applications appeared, and a
  portal's own measurement types — which live in the portal's own application — could never be
  selected. It now asks the registry, the same source the administrative interface already used.
- **Date filtering accepts a year, a year and month, or a full date**, matching what a measurement's
  own date fields accept. Filtering by an out-of-range or malformed date now reports a form error
  instead of an unhandled exception when the filtered list is rendered.
- **The registry validates a measurement type's administrative class against the class portals were
  already told to inherit from.** It previously validated against, and generated for a type
  supplying none, an unconfigured two-line stand-in — so a measurement type that inherited from
  the documented base as instructed was refused at registration, and one that supplied no
  administrative class of its own received none of the framework's inline editors, autocomplete
  fields or read-only handling. See Removed, below, for the stand-in's deletion.
- **A registered measurement type's generated form and filter set carry the framework's shared
  widgets, dataset scoping, search and date-range filtering without the type writing a form or
  filter class of its own.** That wiring previously existed for specimens and not for measurements,
  so it reached only the portals that wrote their own form and filter classes — the group that
  needed it least.
- **A measurement has an address of its own** (`get_absolute_url()`), rather than deflecting to its
  sample's page. The page that serves it is separate, later work.
- **Rights over a dataset reach its measurements.** A user holding view, change or delete over a
  dataset holds the matching right over the measurements in it; a right granted directly on a
  registered measurement type is honoured the same way.
- Two form defects are fixed: the "add another dataset" control on a measurement form previously
  pointed at an administrative address that does not exist, and the form's field guidance text
  (name, dataset, sample, tags) was declared under the wrong attribute and never reached the
  rendered form. Both mirror fixes already made on the equivalent sample form.
- Creating a bare `Measurement` — the polymorphic base every measurement type inherits from — is
  refused everywhere a bare `Sample` already is, including the framework's own test fixtures, which
  previously built one directly.
- `Measurement.objects` offers `with_related()` and `with_metadata()`, chainable with each other and
  with ordinary queryset methods, so a list of measurements loads its sample, dataset, contributors,
  descriptions, dates and identifiers in a number of queries that does not grow with how many
  measurements there are.

#### Contributors and Contributions (Feature 009)

- **`fairdm.contrib.contributors`**, a new app holding every contributor record.
  `Contributor` is a polymorphic base with two concrete types: `Person` — the account a user
  logs in with (`AUTH_USER_MODEL = "contributors.Person"`) — and `Organization`. Both share a
  public identifier (`uuid`, prefixed `c`), a name, alternative names, a profile, a profile
  image, links, language preferences, a location and a general-purpose `config` JSON store.
- **`Affiliation`** (aliased `OrganizationMember`) links a `Person` to an `Organization` with a
  membership type (`PENDING`, `MEMBER`, `ADMIN`, `OWNER`), a primary flag and partial-precision
  start/end dates. A person cannot hold two affiliations with the same organisation, and at
  most one of a person's affiliations is primary at a time — both enforced by validation and by
  a database constraint.
- **`Contribution`** credits a contributor on a `Project`, `Dataset`, `Sample` or `Measurement`
  through a `GenericForeignKey`, carrying roles drawn from the framework's `fairdm-roles`
  vocabulary. Crediting the same contributor again under a further role accumulates the role on
  the existing credit rather than replacing it (`Contributor.add_to()`, the `Contribution.add_to()`
  classmethod).
- **`ContributorIdentifier`** holds a contributor's external identifiers (ORCID for a person,
  ROR and others for an organisation), each syncing in the background on creation.
- **`Organization.type`**, drawn from ROR schema 2.1's institution types (`OrganizationType`):
  education, funder, healthcare, company, archive, nonprofit, government, facility, other.
- **Derived account state.** `Person.account_state` (`AccountState`: `GHOST`, `INVITED`,
  `CLAIMED`, `INACTIVE`) is computed from `is_active`, `is_claimed` and `email` rather than
  stored, and `Person.objects` carries a matching queryset method for each state — `ghost()`,
  `invited()`, `claimed()`, `inactive()` — plus `real()` (excludes superusers and the
  django-guardian anonymous placeholder) and `unclaimed()`.
- **Derived organisation ownership.** `manage_organization` is not a stored permission —
  `OrganizationPermissionBackend` answers it from whether the user holds an `OWNER` affiliation
  on the organisation at the moment of the check. `Organization.transfer_ownership()` demotes
  the incumbent owner to `ADMIN` and promotes the named member to `OWNER` in one atomic
  operation.
- **`ClaimingAuditLog`**, an immutable record of every profile-claiming event (method, source
  and target person, success, failure reason), with `ClaimingAuditLogManager` filters —
  `for_person()`, `failures()`, `by_method()`, `recent()`.
- Reporting methods on `Contributor`: `projects`, `datasets`, `samples`, `measurements`,
  `get_credit_counts()`, `get_collaborators()`, `has_contribution_to()`,
  `get_recent_contributions()`, `get_contributions_by_type()`.
- Export helpers `Contributor.to_datacite()` and `.to_schema_org()`, backed by
  `DataCiteTransform`, `SchemaOrgTransform`, `CSLJSONTransform`, `ORCIDTransform` and
  `RORTransform` (`fairdm.contrib.contributors.utils.transforms`) — each a transform instance
  with `export()`/`import_data()` methods.

### Changed

#### Core samples (Feature 005) — breaking

- **`fairdm.factories.SampleFactory` is abstract.** It declares the fields every specimen shares
  but can no longer be instantiated directly, matching `Sample` itself. A portal (or test) that
  called `SampleFactory()` now subclasses it — `fairdm_demo.factories.RockSampleFactory` is the
  reference example — the same way a portal already subclasses `Sample` for its own specimen
  types. `MeasurementFactory.sample` and `SampleRelationFactory.source`/`target` have no default
  for the same reason and must be passed a concrete specimen instance.
- **A sample's status describes where the specimen physically is.** The previous vocabulary was
  fetched over plain HTTP from a third-party host while Django loaded its applications, and its
  terms — complete, ongoing, planned, unknown — describe a data-collection activity rather than a
  specimen. It is replaced by a local vocabulary of custody states: available, in use, stored,
  destroyed, unknown. **Every existing status value is rewritten to unknown**, because none of the
  previous terms maps onto a custody state; the previous values are discarded and cannot be
  recovered. A portal that read a sample's status will find it reset.
- **The sample identifier vocabulary is narrowed to IGSN and DOI.** A portal storing any other type
  against a specimen will find it refused by validation.
- **An IGSN is validated as a DataCite identifier, not against the legacy handle prefix.** IGSN
  allocation moved to DataCite in 2023 and identifiers are now spread across dozens of registry
  prefixes, so the previous pattern rejected essentially every identifier in circulation. The
  legacy handle form is still accepted.
- **An identifier value is unique across every record type, not merely within one.** The
  uniqueness was declared on a shared abstract, which gives one index per table, so the same value
  could name a specimen and a dataset at once. Projects and measurements inherit the check too.
- **A sample's descriptions, keywords, key dates and edit pages require the right to change it.**
  They previously opened for anyone holding the specimen's address, including a visitor who had
  not signed in.
- **Object-level permissions resolve for a portal-defined specimen type.** The right is declared on
  the base record and the specimen lives in the portal's own application, so the check raised and
  the grant looked for a permission filed under the wrong content type. A shared backend normalises
  the record before the check, and `fairdm.core.utils.assign_perm` does the same when granting.
  Measurements gain the same repair. `guardian.backends.ObjectPermissionBackend` is no longer in
  `AUTHENTICATION_BACKENDS`; `fairdm.core.permissions.PolymorphicObjectPermissionBackend` replaces
  it and a portal listing the backends by hand should follow.
- **The specimen hierarchy has one traversal.** The queryset's ancestor and descendant walks ran
  opposite to the record's own, so each returned what the other promised. Neither had a caller.
- **A specimen cannot be its own parent, and two specimens cannot each descend from the other**,
  when saved directly rather than only under validation.

Upgrading a portal that holds samples:

1. Export the sample statuses before you migrate if you need a record of them. Migration
   `sample.0008_migrate_sample_status_to_unknown` rewrites every sample's `status` to `unknown`
   and does not reverse. For example:

   ```python
   import csv
   from fairdm.core.sample.models import Sample

   with open("sample_status_backup.csv", "w", newline="") as f:
       writer = csv.writer(f)
       writer.writerow(["uuid", "name", "status"])
       for sample in Sample.objects.values_list("uuid", "name", "status"):
           writer.writerow(sample)
   ```

2. Update your own code, filters and reports that compare `sample.status` with `"complete"`,
   `"ongoing"`, `"planned"` or `"available"` as a form default. The valid values are now
   `available`, `in_use`, `stored`, `destroyed` and `unknown`.
3. Write a concrete factory for each of your own sample types, subclassing
   `fairdm.factories.SampleFactory`, and replace every `SampleFactory(...)` call in your tests:

   ```python
   from fairdm.factories import SampleFactory
   from myapp.models import RockSample

   class RockSampleFactory(SampleFactory):
       class Meta:
           model = RockSample
   ```

   Pass a concrete sample wherever you relied on a default, for example
   `MeasurementFactory(sample=RockSampleFactory())`.
4. Retarget any code that creates a bare `Sample`. Creating one through `Sample.objects.create()`,
   `.save()`, a form, the admin or fixture loading raises `ValidationError`. Search for
   `Sample.objects.create(`, for `Sample(` followed by `.save()`, and for fixtures with
   `"model": "sample.sample"`, and point each at a concrete sample type.
5. Check sample identifiers. The type vocabulary is now exactly `IGSN` and `DOI`. Django does not
   validate choices on save, so a row can hold a stale type that fails `full_clean()`. Find them
   with `SampleIdentifier.objects.exclude(type__in=SampleIdentifier.VOCABULARY.values)` and retype
   or delete each. A local lab barcode belongs in the sample's `local_id`.
6. Expect two changes to every identifier value. A display prefix such as `https://doi.org/`,
   `http://doi.org/`, `https://igsn.org/`, `hdl.handle.net/`, `doi:` or `igsn:` is stripped before
   the value is compared or stored, and a value must be unique across projects, datasets, samples
   and measurements. If your code validates IGSNs against `^10273/[A-Z0-9]{9,}$`, remove that
   pattern: an IGSN now validates as any DataCite DOI or the legacy `10273/` handle.
7. Replace direct calls to `guardian.shortcuts.assign_perm`, `remove_perm`, `get_perms` or
   `get_objects_for_user` against a sample, a measurement, an organization or a person with the
   function of the same name in `fairdm.core.utils`. Calls against a non-polymorphic model are
   unaffected. If your settings list `AUTHENTICATION_BACKENDS` by hand, replace
   `guardian.backends.ObjectPermissionBackend` with
   `fairdm.core.permissions.PolymorphicObjectPermissionBackend`.
8. Check any view, template or link of your own that assumed the sample editing pages were open
   without a permission. They now require `sample.change_sample`. Give the people who should keep
   access the edit level on the sample or on its dataset, on the Contributors tab.

#### Portal configuration (Feature 001) — breaking

- **`fairdm.setup()` no longer accepts settings as keyword arguments.** The `**overrides` parameter is gone; assign the setting after the call instead, which was already the documented pattern and is now the only one. A portal passing settings this way will raise `TypeError` until it moves them.
- **`DJANGO_SECRET_KEY` and `DJANGO_SITE_DOMAIN` no longer have working defaults.** FairDM previously shipped a fallback secret key in its own source, so a production portal that never set the variable started on a key anyone could read and had its sessions and signed cookies forgeable. Both variables now hold an unusable value until set, and the production checks refuse the boot. Development is unaffected — the development override supplies clearly-marked local values.
- **Portal apps are registered ahead of FairDM's** in `INSTALLED_APPS`, so a portal's own templates and static files now take precedence over FairDM's at the same path. A portal that already ships a shadowing template will find it served where it was previously inert.
- **The staging environment is no longer supported.** `fairdm/conf/staging.py` is deleted and `DJANGO_ENV=staging` now resolves to the production baseline. A portal that wants staging supplies its own `staging.py` beside its settings module, which applies through the same layering as any other environment. Because those settings are the production baseline, a staging boot is held to the production-critical checks.
- **`THUMBNAIL_DEBUG` is off in the baseline.** easy-thumbnails re-raises rather than degrading to a blank image when it is on, which turned a missing source file into a 500. It is on in development, as before.

#### Core datasets (Feature 004)

- Datasets are private by default. Reading datasets the ordinary way no longer returns private
  ones. `Dataset.all_objects` is the explicit route for code that needs them, and the surfaces
  whose own permission check is the real gate — the API, plugin pages, the sample and measurement
  forms, and the administrative interface — use it so that check still runs.
- Dataset identifiers use a vocabulary that applies to datasets. The type list previously offered
  identifiers for people and organisations.
- Datasets are ordered most-recently-modified first. The previous ordering put the least recently
  touched record first.
- A dataset created without choosing a licence carries the portal's configured default, and the
  licences the framework recommends are seeded when a portal is stood up. A portal that has migrated
  previously had no licence rows at all, which left the default silently unapplied.
- A dataset's descriptions, keywords and key dates now require the `change_dataset` permission.
  These pages previously opened for anyone holding the dataset's address, including an
  unauthenticated visitor, and a portal upgrading will find that contributors who were never
  granted object-level rights over a dataset can no longer reach them.
- Creating a dataset through the portal grants the creator rights over it, matching what
  creating a project has always done. Without it a new dataset was unreachable by the person
  who had just made it, because a dataset is private by default.
- A dataset a user may not see answers 404 rather than 403, so a page no longer confirms that a
  private dataset exists.

#### Contributors and Contributions (Feature 009)

- **Deleting a parent organisation no longer deletes its children.** `Organization.parent` is
  `on_delete=SET_NULL`; a surviving sub-organisation loses its parent link, keeping its own
  members and credits.
- **Crediting the same contributor a second time accumulates the new role onto the existing
  credit instead of discarding the roles recorded the first time.**
- **Deleting a credit withdraws every object-level right it granted, whether the credit is
  deleted on the instance or in bulk through a queryset.** The lifecycle hook alone only
  covered the instance path; a `post_delete` signal receiver now covers the bulk one too.
- **`UserManager` gains `create_user()`.** The queryset methods on `PersonQuerySet`,
  `AffiliationQuerySet` and `ContributionQuerySet` are composed onto their managers with
  `Manager.from_queryset()`, matching the pattern the rest of the framework uses, rather than
  hand-written proxy methods.
- **`Person.email` keeps its field-level `unique=True`** alongside the case-insensitive
  database constraint that actually enforces uniqueness, so Django's own `USERNAME_FIELD`
  check (`auth.W004`) is satisfied by the means Django reads.

### Removed

#### Portal configuration (Feature 001)

- **`fairdm.conf.checks.validate_services()`**, deprecated since January in favour of Django's check framework, together with its documented migration path. `manage.py check --deploy` covers everything it did, and the production-critical subset now runs automatically at boot.

#### Plugin API Migration (Feature 008)

- **New Plugin API**: Simplified registration and configuration
  - **Before**: `@plugin.register('model.Model', category=plugins.EXPLORE)` with string-based registration
  - **After**: `@plugins.register(Model)` with direct model class reference
  - **Before**: `BasePlugin` base class with `menu_item = MenuLink(...)`
  - **After**: `Plugin` mixin with `menu = {"label": "...", "icon": "...", "order": 0}`
  - **Before**: `self.base_object` for instance access
  - **After**: `self.object` (standard Django CBV pattern)
  - **Before**: Category-based grouping (EXPLORE, ACTIONS, MANAGEMENT)
  - **After**: Order-based sorting with `menu["order"]` value
  
- **URL patterns**: No changes required - URLs auto-generated from plugin registration

- **Templates**: Hierarchical resolution now searches multiple paths automatically

- **Permissions**: Permission checking now integrated into Plugin.dispatch() with guardian support

#### Core datasets (Feature 004)

- `Dataset.ROLE_PERMISSIONS`, which mapped two role names the vocabulary does not contain and had no
  readers.
- `DatasetQuerySet.with_private()`, `.get_visible()` and `.for_user()`. The first discarded every
  condition applied before it, the second duplicated the default, and the third gated on a
  permission no model declares.
- The second name each related record carried for its two fields. Nothing read them, and one was an
  ORM path in a filter that raised on every use.

#### Core measurements (Feature 006)

- `fairdm.core.admin.MeasurementAdmin` and the second, unregistered `MeasurementParentAdmin`
  beside it — an unconfigured stand-in the registry validated against and generated from by
  mistake (see Changed, above). A portal's own measurement admin classes inherit from
  `fairdm.core.measurement.admin.MeasurementChildAdmin`, which is what the developer guide has
  always named.

#### Contributors and Contributions (Feature 009)

- **`Contributor.privacy_settings`** and **`Contributor.get_visible_fields()`**. Nothing in the
  codebase called `get_visible_fields` outside its own tests, and the field it read had no
  enforcement anywhere. `privacy_settings` is renamed to a general-purpose `config` JSON store
  whose contents this feature does not define; existing data is cleared in the migration.
- **`Contributor.weight`** and `calculate_weight()`, a stored ranking score nothing computed.

### Migration Guide

#### Upgrading Plugins to New API

**Step 1: Update imports**

```python
# Before
from fairdm.plugins import plugin, MenuLink, BasePlugin

# After
from fairdm import plugins
from fairdm.contrib.plugins import Plugin
```

**Step 2: Update registration decorator**

```python
# Before
@plugin.register('sample.Sample', category=plugins.EXPLORE)

# After
from .models import Sample
@plugins.register(Sample)
```

**Step 3: Update class definition**

```python
# Before
class MyPlugin(BasePlugin, TemplateView):
    menu_item = MenuLink(name="My Plugin", icon="chart")

# After
class MyPlugin(Plugin, TemplateView):
    menu = {"label": "My Plugin", "icon": "chart", "order": 20}
```

**Step 4: Update object access**

```python
# Before
def get_context_data(self, **kwargs):
    sample = self.base_object

# After
def get_context_data(self, **kwargs):
    sample = self.object
```

**Step 5: Run system checks**

```bash
poetry run python manage.py check
```

#### Configuration Checks System (Spec 003)

- **Polymorphic Sample Model**: Flexible sample inheritance with automatic type detection
  - Base `Sample` model with core fields (name, local_id, dataset, location, status, UUID)
  - Polymorphic QuerySet with automatic downcasting to subclass types
  - Support for custom Sample types via model inheritance
  - Integration with django-polymorphic for efficient polymorphic queries

- **Sample Metadata System**: Rich metadata support through related models
  - `SampleDescription`: Multiple descriptions per sample (abstract, methods, other types)
  - `SampleDate`: Temporal metadata with PartialDate support (collected, available, created types)
  - `SampleIdentifier`: Persistent identifiers (IGSN, barcodes, custom types)
  - `SampleContribution`: Track contributors with roles (collector, analyst, owner)
  - Generic relations for flexible metadata attachment

- **Sample Relationships & Provenance**: Track sample hierarchies and processing history
  - `SampleRelation`: Bidirectional relationships between samples
  - Common relationship types: child_of, derived-from, split-from, replicate-of
  - Validation prevents self-reference and direct circular relationships
  - Convenience methods: `get_children()`, `get_parents()`, `get_descendants(depth)`
  - Support for complex multi-level hierarchies

- **Optimized QuerySet Methods**: Performance-focused query patterns
  - `with_related()`: Prefetch dataset, location, contributors, and nested project
  - `with_metadata()`: Prefetch descriptions, dates, identifiers in bulk
  - `by_relationship()`: Filter samples by relationship type and related sample
  - `get_descendants()`: Iterative BFS traversal with depth limiting
  - Performance: <10 queries for 1000 samples, 80%+ query reduction

- **Forms & Filters**: Reusable mixins for Sample CRUD operations
  - `SampleFormMixin`: Standard form configuration with dataset filtering
  - `SampleFilterMixin`: Common filters for name, local_id, dataset, status, type
  - Permission-aware dataset queryset filtering
  - Crispy-forms integration for consistent UI
  - Bootstrap 5 compatible widgets

- **Admin Interface**: Comprehensive Django admin integration
  - Polymorphic parent/child admin for type selection
  - Inline editing for descriptions, dates, identifiers, relationships, contributors
  - Search by name, local_id, UUID
  - Filters by dataset, status, polymorphic type
  - List display with key fields and sample type column

- **Registry Integration**: Automatic component generation
  - Auto-generate ModelForm, FilterSet, Table, and ModelAdmin for custom Sample types
  - Configuration via `ModelConfiguration` class with `@register` decorator
  - Override auto-generated classes with custom implementations as needed
  - Field-level configuration for forms, filters, tables, and serializers

- **Testing Infrastructure**: Comprehensive test coverage
  - Unit tests for models, forms, filters, admin, registry integration
  - Integration tests for polymorphic queries, relationships, permissions
  - Performance tests for query optimization (marked with @pytest.mark.slow)
  - Factory support via fairdm_demo models (RockSample, WaterSample)
  - 99 passing tests across all sample functionality

- **Documentation**: Complete guides for developers and administrators
  - Developer guide: Custom sample types, field patterns, validation, QuerySet optimization
  - Forms & Filters guide: Mixins, customization, testing patterns
  - Admin guide: Managing samples, metadata, relationships, bulk operations
  - Quickstart guide: Step-by-step custom sample creation with working examples
  - API documentation with usage examples in all QuerySet methods

#### Configuration Checks System (Spec 003)

- **Django Check Framework Integration**: Migrated configuration validation from runtime logging to Django's check framework
  - 8 production-readiness checks for database, cache, security, and Celery configuration
  - Custom `DeployTags` class with 'deploy' tag for production-specific checks
  - Error IDs: fairdm.E001, E003-E005, E100-E101, E200, E300-E301
  - `python manage.py check --deploy` command for explicit production validation
  - Tag-based filtering (--tag security, --tag database, --tag caches, --tag deploy)
  - CI/CD friendly with proper exit codes and clear error messages
  - Comprehensive documentation in `docs/administrators/reference/configuration-checks.md`
  - **Note**: Removed duplicate checks that Django already provides:
    - SECRET_KEY 'insecure' check (use Django's security.W009)
    - SECRET_KEY length check (use Django's security.W009)
    - SECURE_SSL_REDIRECT check (use Django's security.W008)
    - SESSION_COOKIE_SECURE check (use Django's security.W012)
    - CSRF_COOKIE_SECURE check (use Django's security.W016)

### Changed

#### Configuration Validation Improvements (Spec 003)

- **Removed runtime validation noise**: Configuration validation no longer runs automatically during setup
  - Development workflow is cleaner without constant warning messages
  - Validation is now explicit via `manage.py check` command
  - Production deployments should run `python manage.py check --deploy` in CI/CD pipelines

### Deprecated

#### Legacy Configuration Functions (Spec 003)

- **validate_services()**: Deprecated in favor of Django check framework
  - Function still exists but emits DeprecationWarning
  - Will be removed in a future version
  - Use `python manage.py check --deploy` instead
  - See migration guide in `docs/administrators/reference/configuration-checks.md`

#### Core Dataset Models & CRUD Operations (Spec 006)

- **Dataset Model Enhancements**: Comprehensive FAIR-compliant dataset model
  - Enhanced docstrings with image guidelines (16:9 aspect ratio recommended)
  - Role-based permission mapping (Viewer/Editor/Manager → Django permissions)
  - ROLE_PERMISSIONS class attribute for permission management
  - Integration with django-guardian for object-level access control
  - Image field with upload directory and aspect ratio guidance
  - Support for orphaned datasets (project=null permitted)
  - PROTECT behavior on project deletion to prevent accidental data loss

- **DatasetQuerySet & Manager**: Privacy-first data access patterns
  - Default manager excludes PRIVATE datasets automatically
  - `with_private()` method for explicit private dataset access
  - `get_visible()` method returns only PUBLIC datasets
  - `with_related()` optimization (86% query reduction: 21→3 queries)
  - `with_contributors()` lighter optimization for contributor data
  - Method chaining support (combine filters efficiently)
  - Comprehensive docstrings with performance expectations

- **DatasetFilter**: Advanced filtering for list views and APIs
  - Generic search across name, UUID, keywords with Q objects
  - License exact match filtering (ModelChoiceFilter)
  - Project filtering with dynamic user context
  - Visibility filtering (PUBLIC/INTERNAL/PRIVATE)
  - Cross-relationship filters (description_type, date_type)
  - Database indexes for filter performance (10-20x improvement)
  - Comprehensive module docstring with best practices

- **DatasetForm**: User-friendly forms with smart defaults
  - Dynamic project queryset based on user permissions
  - CC BY 4.0 license pre-selected by default (FAIR compliance)
  - Crispy Forms integration with Bootstrap 5 layouts
  - Optional inline contributor management
  - Field ordering optimized for user workflow
  - Help text with documentation links

- **DatasetAdmin**: Powerful admin interface
  - List view with name, project, license, visibility, date added
  - Search across name, UUID, keywords, description text
  - Filtering by project, license, visibility, date added
  - Inline editing for descriptions, dates, identifiers, literature relations
  - Dynamic contributor limit based on vocabulary (max 5 per role)
  - Horizontal filter for contributor management
  - Bulk actions for common operations

- **DatasetLiteratureRelation**: Link datasets with publications
  - Intermediate model with DataCite relationship types
  - Choices: IsDocumentedBy, IsCitedBy, IsSupplementTo, IsDerivedFrom, etc.
  - Bidirectional relationships (dataset ↔ literature)
  - Vocabulary validation for relationship_type field
  - Comprehensive docstring with usage examples

- **Database Migrations**: Performance and structure updates
  - Migration 0008: Indexes for DatasetDescription.type and DatasetDate.type
  - PROTECT on_delete behavior for Dataset.project
  - DatasetLiteratureRelation intermediate model
  - Vocabulary validation for relationship types

#### Testing Infrastructure (Spec 006)

- **Comprehensive Test Suite**: 80+ tests across 8 test files
  - test_models.py: Dataset CRUD, validation, relationships (30+ tests)
  - test_filter.py: All filter types, performance, combinations (30+ tests)
  - test_queryset.py: Privacy-first, optimizations, chaining (25+ tests)
  - test_form.py: Form rendering, validation, user context (15+ tests)
  - test_admin.py: Admin interface, inlines, search/filter (20+ tests)
  - test_description.py: DatasetDescription vocabulary validation
  - test_date.py: DatasetDate vocabulary validation
  - test_identifier.py: DatasetIdentifier creation and DOI support
  - test_literature_relation.py: DataCite relationship types

- **Factory Examples**: Comprehensive test data generation patterns
  - DatasetFactory with CC BY 4.0 default license
  - DOI creation examples via DatasetIdentifier
  - Literature relation examples with DataCite types
  - Complete metadata example combining all patterns
  - Best practices documentation in fairdm_demo/factories.py

#### Demo App Updates (Spec 006)

- **QuerySet Optimization Examples**: 6 complete patterns in fairdm_demo/models.py
  - Privacy-first default usage with permission checks
  - with_related() optimization (86% query reduction)
  - with_contributors() lighter optimization
  - Method chaining examples
  - Performance monitoring with Django Debug Toolbar
  - Custom QuerySet pattern for custom models

- **Filter Examples**: 4 complete classes in fairdm_demo/filters.py
  - Generic search pattern across multiple fields
  - Cross-relationship filtering with indexes
  - ModelChoiceFilter with dynamic querysets
  - 10 best practices sections with rationale

- **Factory Examples**: 7 complete examples in fairdm_demo/factories.py
  - Basic Sample/Measurement factories
  - Dataset with default CC BY 4.0 license
  - DOI creation via DatasetIdentifier
  - Literature relations with DataCite types
  - Complete dataset with all metadata types

#### Documentation (Spec 006)

- **Research Documents**: Technical decisions and rationale
  - Image aspect ratio research (16:9 recommendation, Bootstrap cards, Open Graph)
  - DataCite RelationType vocabulary analysis
  - Performance optimization strategies

- **Model Docstrings**: Comprehensive documentation in code
  - Image Guidelines section with aspect ratio specifications
  - Role-Based Permissions section with permission mapping
  - Usage examples for has_perm() checks
  - Integration with django-guardian

#### Project Admin Interface Enhancements

- **Advanced Search Capabilities**: Enhanced ProjectAdmin with comprehensive search functionality
  - Search projects by name, UUID, and owner organization
  - Fast full-text search across multiple fields for quick project discovery
  - Support for partial name matching and exact UUID lookups

- **Smart Filtering System**: Added powerful filter options for project management
  - Filter by project status (Concept/Active/Completed)
  - Filter by visibility (Public/Private)
  - Filter by date added (Today, Past 7 days, This month, This year)
  - Combine multiple filters for precise project queries

- **Organized Form Layout**: Improved admin form with collapsible fieldsets
  - Basic Information section (always visible)
  - Access & Visibility section (collapsible)
  - Organization section with keywords (collapsible)
  - Metadata section for funding JSON (collapsible)
  - Cleaner, more focused editing experience

- **Inline Metadata Editing**: Edit related project data without leaving the page
  - ProjectDescription inline for adding multiple description types
  - ProjectDate inline for managing project dates
  - ProjectIdentifier inline for external identifiers (DOI, grant numbers)

- **Bulk Operations**: Efficient management of multiple projects at once
  - Bulk status changes (Mark as Concept/Active/Completed)
  - Bulk export as JSON for data portability
  - Bulk export as DataCite JSON for DOI registration
  - User feedback messages confirming operation success

- **Internationalization**: Full i18n support for admin interface
  - All user-facing strings wrapped with gettext_lazy
  - Ready for translation to multiple languages
  - Consistent terminology across admin interface

#### Registry System Enhancements

- **Registry Introspection API**: New properties `registry.samples`, `registry.measurements`, and `registry.models` for programmatic discovery of registered models
  - Enables dynamic iteration over all registered Sample subclasses
  - Provides access to all registered Measurement subclasses
  - Allows retrieval of all registered models (Samples + Measurements combined)
  - Supports filtering and programmatic model discovery workflows

#### Performance & Scalability

- **Performance Benchmarks**: Comprehensive test suite validating registry performance requirements
  - Single model registration: <10ms per model (actual: ~4 microseconds)
  - Component generation: <50ms per component type on first access (actual: ~100 microseconds)
  - Cached access: <1ms for dictionary lookup operations (actual: <1 microsecond)
  - Scalability: Support for 20+ registered models without noticeable startup delay
- **Cached Property Optimization**: Efficient caching of auto-generated components (forms, tables, filters, etc.)

#### Type Safety & Developer Experience

- **Comprehensive Type Hints**: Full mypy compatibility across all registry modules
  - Added type annotations for all method parameters and return types
  - Improved IDE support and static analysis capabilities
  - Enhanced developer experience with better autocomplete and error detection
- **Contract Compliance Testing**: Protocol verification ensuring implementation matches specifications
  - Validates FairDMRegistry Protocol compliance
  - Verifies ModelConfiguration Protocol adherence
  - Tests registration API compatibility and type safety

#### Configuration System Improvements

- **Enhanced ModelConfiguration**: Improved dataclass field inheritance handling
  - Fixed model attribute inheritance from class to instance level
  - Better support for declarative model registration patterns
  - Improved validation and error reporting for configuration issues

### Fixed

- **Model Registration**: Fixed dataclass field inheritance issue where class-level `model` attributes weren't properly inherited by instances
- **Demo App Registration**: Corrected `@register` decorator usage in demo configuration files
- **Test Compatibility**: Resolved Django model name conflicts in test suite for better test isolation

### Technical Details

#### API Additions

```python
# New introspection properties
registry.samples         # Iterator[Type[Sample]] - all registered Sample subclasses
registry.measurements    # Iterator[Type[Measurement]] - all registered Measurement subclasses
registry.models         # Iterator[Type[Model]] - all registered models combined

# Enhanced performance characteristics
# - Registration: 4μs per model (well under 10ms requirement)
# - Component generation: 100μs per component (well under 50ms requirement)
# - Cached access: <1μs per lookup (well under 1ms requirement)
```

#### Performance Metrics

- **Registration Performance**: Average 4 microseconds per model registration
- **Component Generation**: Average 100 microseconds for form/table/filter generation
- **Cached Access**: Sub-microsecond performance for repeated component access
- **Startup Performance**: <500ms for 25+ registered models
- **Memory Efficiency**: <1KB registry overhead per registered model

#### Type Safety

- Full mypy compliance across `fairdm.registry.*` modules
- Comprehensive Protocol definitions for public APIs
- Enhanced IDE support with complete type annotations

#### Test Coverage

- **Core Features**: 61.8% coverage on completed functionality
- **Introspection API**: 100% test coverage with 12 comprehensive test cases
- **Performance Testing**: 7 benchmark tests validating all performance requirements
- **Contract Compliance**: 4 Protocol verification tests ensuring API compatibility

### Breaking Changes

None - All changes are backward compatible additions to the existing API.

### Migration Guide

No migration required. New introspection properties are additive features that don't affect existing code.

#### Using New Introspection Features

```python
from fairdm.registry import registry

# Iterate over all registered Sample models
for sample_model in registry.samples:
    print(f"Sample: {sample_model.__name__}")

# Access all registered Measurement models
for measurement_model in registry.measurements:
    print(f"Measurement: {measurement_model.__name__}")

# Get all registered models (Samples + Measurements)
all_models = list(registry.models)
print(f"Total registered models: {len(all_models)}")
```

### Development

- Enhanced development experience with comprehensive type hints and better error messages
- Improved testing infrastructure with performance benchmarks and contract validation
- Better documentation of registry patterns and API usage examples

---

*This changelog documents registry system enhancements delivered in the 002-fairdm-registry feature branch.*
