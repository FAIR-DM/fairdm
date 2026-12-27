### Changed

- The location code moved from `fairdm.utils.location` to the app `fairdm.location`, which keeps its label and its two migrations: `coverage`, `db`, `forms`, `managers` and `resources`. Nothing stays at the old path, so change `from fairdm.utils.location.forms import LocationField` to `from fairdm.location.forms import LocationField`, and the same for every other module.
- The administration's fixture upload at `/admin/upload-fixture/` answers 403 on a portal that runs in production, and answers 403 to anyone who is not an active superuser instead of sending a role holder to the sign-in page. Its page text can be translated. A portal in development loads fixtures as before.
- The four record models no longer declare `add_contributor`, `modify_contributor`, `modify_metadata`, `can_publish`, `change_project_metadata`, `change_project_settings`, `change_dataset_metadata`, `change_dataset_settings` and the sample `import_data`. A person's rights on a record come from their contribution level, and nothing checked these. `dataset.import_data` stays. A migration in each of `project`, `dataset`, `sample` and `measurement` changes the model options. The permission rows they leave behind do nothing, and `python manage.py cleanup_permissions` deletes them.
- `FairDMTemplateView` no longer sets `template_name`, so a view that names none shows django-mvp's placeholder page instead of `page_view.html`.
- `MyFormatter`, the pint formatter, moved from `fairdm.templatetags.fairdm` to `fairdm.utils.units`.
- The API viewsets no longer check for a signed-in user a second time inside `perform_create`, `perform_update` and `perform_destroy`. The permission classes answer 401 before them, as the API reference documents.
- `FieldInspector.get_safe_fields()` is gone. The registry's factories ask for `get_default_fields()`, which it only forwarded to.

### Removed

- `fairdm.core.abstract.BaseModel.get_direct_contributors`, `get_affiliated_organizations`, `get_all_contributors` and `get_absolute_url`, and `GenericModel.get_update_url`, which always raised. `get_direct_contributors` matched credits by `object_id` alone and mixed records of different kinds that share a primary key. Project, dataset, sample and measurement still define their own `get_absolute_url`.
- `fairdm.db.models.PolymorphicQuerySet` and `PolymorphicManager`, and the empty module `fairdm.db.managers`.
- `fairdm.core.utils.UUID_RE_PATTERN`, `fairdm.core.utils.CORE_PERMISSIONS` and `fairdm.core.utils.model_class_inheritance_to_fieldsets`.
- The `_metadata` dicts on `Project` and `Dataset`, and `verbose_name_plural` on the sample and dataset app configurations.
- `fairdm.core.apps` (`FairDMCoreConfig`, with its placeholder DOI), `fairdm.core.admin` (`DescriptionInline`, `DateInline`), `fairdm.core.project.serializers` (`ProjectSerializer`) and `fairdm.core.project.receivers`.
- `fairdm.utils.permissions` (`assign_all_model_perms`, `remove_all_model_perms` and `OBJECT_PERMS`).
- `fairdm.contrib.import_export.views.DatasetPublishConfirm`, a publish confirmation page that no URL reached.
- The `has_perms` filter and the `has_permission` tag of the `fairdm` template tag library.
- The `edit_url` tag, which reversed a route no URL defines, and the second `plugin_url` tag of the `fairdm` library. Load `plugin_url` from `plugin_tags`.
- `fairdm.contrib.contributors.forms.organization` (`OrganizationProfileForm`; the one in `forms.profile` stays), `forms.forms` (`UserIdentifierForm`, `UserIdentifierFormSet`, `AffiliationForm`), `forms.widgets` (`OrcidInputWidget`) with `widgets/orcid.html`, and `forms.contribution` (`PersonCreateForm`, `UpdateContributionForm`).
- `fairdm.contrib.contributors.views.PersonCreateView`, `fairdm.contrib.contributors.filters.ContributorFilter`, which called a `persons()` that does not exist, and `fairdm.contrib.contributors.tasks.detect_duplicate_contributors`.
- The names `fairdm.contrib.contributors.utils` re-exported: `CSLJSONTransform`, `DataCiteTransform`, `ORCIDTransform`, `RORTransform`, `SchemaOrgTransform`, `contributor_to_csljson`, `contributor_to_datacite`, `contributor_to_schema_org`, `csljson_to_contributor`, `current_user_has_role`, `fetch_orcid_data_from_api`, `fetch_ror_data_from_api`, `get_or_create_from_orcid`, `get_or_create_from_ror`, `update_or_create_from_orcid`, `update_or_create_from_ror`, `clean_ror`, `contributor_from_orcid_data` and `contributor_from_ror_data`. Import the transforms from `fairdm.contrib.contributors.utils.transforms`.
- `fairdm.contrib.contributors.models.OrganizationMember` (an alias of `Affiliation`) and `forwards`, and `fairdm.contrib.identity.forms`.
- `Contributor.get_identifier_icon`, `profile_image`, `get_credit_counts`, `get_recent_contributions` and `DEFAULT_IDENTIFIER_ICON`, and `Person.as_geojson` and `Organization.as_geojson`.
- `fairdm.api.serializers.BaseSerializerMixin`, and `default_app_config` in `fairdm.contrib.autocomplete` and `fairdm.contrib.collections`, which Django finds without it.
- `FieldInspector.get_all_field_names`, `get_date_fields`, `get_choice_fields`, `get_relation_fields`, `get_text_fields`, `get_boolean_fields`, `get_numeric_fields`, `get_file_fields`, `suggest_widget`, `suggest_filter_type`, `get_default_list_fields`, `get_default_filter_fields`, `group_fields_for_admin` and `get_field_info` in `fairdm.utils.inspection`.
- `fairdm.contrib.plugins.utils.class_to_slug`, `check_has_edit_permission` and `sample_check_has_edit_permission`.
- `fairdm.forms.fields.LatitudeField` and `LongitudeField`.
- The `FAIRDM_CONFIG["home"]` entry, which named dashboard cards that do not exist.
- Templates nothing renders: `layouts/base.html`, `pages/spectacular.html`, `fairdm/plugin.html`, `cards/compact.html`, `cards/large.html`, `forms/widgets/array_select2.html`, `icons/missing_image - Copy.svg`, `api/docs/api_description.md`, `api/docs/dataset_list.md`, `api/docs/project_list.md`, `api/docs/sample_list.md`, `sample/sample_type_detail.html` and `admin/base_site.html`, and the components `c-components.object-card`, `c-link` and `c-project.create-button`.

### Fixed

- The `unit` filter returns a value that is neither a string nor a unit unchanged, instead of raising `UnboundLocalError`.
