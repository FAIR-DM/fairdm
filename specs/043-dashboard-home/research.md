# Research: FS-043 A signed-in person's home page shows their own work

Written at specification time. The build's research adds to it.

## Assumptions checked

Each item is something the specification takes as already working. Checked 2026-11-28 against
`main` at `7f5768d1f`, and against the prototype branch served on port 8000, whose `uv.lock` and
`pyproject.toml` are the same as `main`'s, so it renders with the same component packages.

| Assumption | How it was checked | Result |
|---|---|---|
| `/` routes a signed-in person to `fairdm/dashboard.html` through `get_dashboard_context` | Read `MVPHomeView` in the installed django-mvp (`mvp/views/extra.py`) and `FairDMHomeView` in `fairdm/views/generic.py`; `tests/test_views/test_generic.py::test_a_signed_in_user_gets_the_dashboard` | As stated. `FairDMHomeView` does not override `get_dashboard_context` today |
| The signed-in page on `main` is titled "My Dashboard" with a greeting and nothing else | Read `fairdm/templates/fairdm/dashboard.html` (one `extends` line) and `get_page_title`, `get_page_lead` | As stated |
| `main`'s greeting falls back to the username | Read `get_page_lead`, and `Person` (`USERNAME_FIELD = "email"`, `username = None`) | Greets a person with no first name as "Welcome, None!". Hence D7 |
| A portal extends the landing page through named blocks | Read `fairdm/templates/fairdm/landing.html` (`landing.*` blocks), `docs/developers/reference/home-page.md`, the how-to, and `test_a_portal_template_adds_a_section_through_a_block` | Present. The dashboard's places follow the pattern |
| The records a person holds a level on can be listed, from the record or the project above | Read `with_level` in `fairdm/core/managers.py` | Present. It reads contributions only, so a superuser gets their own records. Inactive or anonymous users get none |
| `Dataset.all_objects` reaches private datasets | Read `fairdm/core/dataset/models.py` | As stated: the default manager excludes private ones |
| Importing needs the edit level | Read `can_import` in `fairdm/contrib/import_export/plugins.py` and `fairdm/contrib/contributors/access.py` (`"import_data": ContributionLevel.EDIT`) | As stated |
| The published state needs both flags | Read `Dataset.data_is_public` and the project overview's dataset rows | As stated. Hence D2 |
| No page lists a person's private datasets or projects | Read `ContributorDatasets` (`get_public_datasets`, which is `get_visible()`), `DatasetListView` (`outside_private_projects()` on the default manager) and `ProjectListView` (`get_visible()`); CONTEXT.md, "Visibility" | As stated. Hence D3 |
| The Members tab lists no pending requests, and joining is not yet possible | Read `OrganizationMembers.get_queryset` (type of member or above, current) and `docs/users/account/organization.md` (Request to join is disabled) | As stated. Hence D6 |
| The profile edit page holds no affiliations | Requested `/contributor/<uuid>/update/` as `regular.user@example.com` on the prototype server | 200, no affiliation on the page. Hence D6 |
| Every page the panels link to is routed | Reversed on the prototype server: `project-create`, `dataset-create`, `dataset:imports`, `organization-list`, `account_api_tokens`, `api:api-docs`, `account-center`, `admin:dj_control_room_djcontrolroomdashboard_changelist`; read `fairdm/core/*/urls.py` and `fairdm/conf/urls.py` on `main` | All routed. None was added by the prototype |
| The creation pages need a signed-in person | Read `ProjectCreateView` and `DatasetCreateView` (`LoginRequiredMixin`) | As stated |
| The prototype's dashboard renders for both accounts | Requested `/` signed in as `regular.user@example.com` and `regular.user2@example.com` on the prototype server | 200 for both, with the import dialog, the public profile link, the organizations panel and Tools |
| The seeded accounts still show what `PROTOTYPE.md` says | Counted on the prototype server's database | They have drifted: `regular.user2` holds three datasets, and `regular.user` runs no organization. The seed is run again before the screens are compared |
| The overview pages draw their record lists with `ov-rows` | `grep -rn ov-rows fairdm` and `ov-row__main` | Project overview, sample overview (two lists) and measurement overview |

The host has no GDAL, so `manage.py` was run inside the prototype's container, not against `main`
directly. Everything about `main` above was read from its code.
