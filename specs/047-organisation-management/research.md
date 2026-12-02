# Research: Take control of an organisation's page and manage its people

Written with the specification. The build's full research adds to it.

## Assumptions checked

Each behaviour the specification takes from `main` was read in the code on `main` at
`dcafea51a`.

| Assumption | Where it was checked | Result |
|---|---|---|
| A person holds one affiliation per organization | `Affiliation.Meta.constraints` (`unique_affiliation_person_organization`) and `Affiliation.clean()` in `fairdm/contrib/contributors/models.py` | Holds. Taking control raises an existing affiliation rather than adding one. |
| Affiliation types are pending, member, administrator and owner | `Affiliation.MembershipType` | Holds: 0 to 3. No new type is needed. |
| An ended affiliation gives no right to manage | `Organization.is_managed_by()` filters `affiliations.current()`, which is `end_date__isnull=True` | Holds. |
| Owner and administrators may edit the profile, and community managers too | `Organization.is_editable_by()` | Holds. The people page's access follows the same people. |
| Handing ownership on is a single step that demotes the owner to administrator and refuses an ended, pending, unjoined or deactivated member | `Organization.transfer_ownership()` | Holds. Covered by `tests/test_contrib/test_contributors/test_models.py`. |
| The organization page offers a Manage menu with members shown as not available | `contributors/overview/organization.html`, `can_manage` from `Organization.is_managed_by()` in `plugins/overview.py` | Holds: "Manage members" and "Update from ROR" are disabled items today. |
| People already wait as pending members with no page to approve them | `AffiliationForm.save()` in `forms/forms.py` makes a new affiliation pending when the organization has an owner or administrator | Holds. Only the Django admin can approve them today. Note: FS-045 settled this for the step where people say where they work: only current managers count, and it decides the affiliation's type itself. The older form is not used by this feature. |
| Writing an administrator or owner affiliation in the Django admin needs `manage_organization`, which only an owner holds | `OrganizationPermissionBackend` in `permissions.py`, `admin.py` | Holds. The portal page lets any manager make managers (decisions D2). |
| An organization creation view exists | `OrganizationCreateView` in `views/organization.py` | Exists but no URL routes to it. |
| The prototype's take-control routes | `control_route()` and `TakeControl.post()` on `prototype-onboarding` | Manager, then managers, then email domain, then community manager, in that order. |
| An organization without registry domains takes its parent's | `domains_of()` on `prototype-onboarding`, then `Organization.domains()` on `main` after FS-045 | Holds. FS-045 delivered the lookup: an organization with a registry identifier uses the registry's list, and only one with no identifier takes its parent's. The spec's FR-005 is read that way. |

## Planning notes answered

| Note | Answer | Reason |
|---|---|---|
| Port the four pages, never redraw them | **Adopted** | Each page keeps the prototype's cards, order and wording. Its rows become `c-list` with `c-contributor.row`, as the where-you-work step draws them. |
| The row component | **Adopted** | `c-list` with `c-contributor.row` and its actions slot is on `main` (FS-045). The prototype's `ob-row` is not ported. |
| Fields built by hand in the new-organization and take-control pages | **Adopted** | Both become Django forms drawn with crispy. |
| The organization picker | **Adopted** | `AffiliationPicker` and the tab's results component are reused. The picker gains a second use that leaves out the person's ORCID record and sends a row to the page for taking control, or fills in a parent. |
| Initials mark | **Adopted** | `c-contributor.avatar` draws an organization. |
| A web address with `https://` in front | **Adopted** | A `URLField` laid out with crispy's `PrependedText` in this feature's plain form. The about step's field template exists only because formset rows ignore a helper's layout, which does not apply to a form. |
| ORCID and ROR records | **Adopted** | `Ror` in `services/registries.py` and `Organization.domains()`. |
| One service adds an organization and makes its owner | **Adopted** | `Affiliating.create_organization`, extended with a parent, a website and a description. |
| The older `OrganizationSearch` and `org_results.html` | **Adopted** | They exist only on the prototype branch, so there is nothing to delete on `main`. |
| Inline `style=` attributes | **Adopted** | Spacing utilities and the stylesheet's existing classes. |
| `OrganizationCreateView` and its form | **Adopted** | Replaced and deleted. See decision D12. |
| The prototype's services against `Organization.is_managed_by()` and its siblings | **Adopted** | `control_route`, `make_manager`, `approve_request`, `managers_of`, `role_in`, `domain_email`, `domains_of` and `verified_emails` become one service class over `AffiliationQuerySet.managers()`, `Organization.domains()` and `Organization.transfer_ownership()`. `organization_for_ror` is `Ror().profile`. |
| The Community menu entry | **Adopted** | An item beside People and Organizations, shown to signed-in people. |
| "Manage members" disabled item | **Adopted** | It becomes a link to the people page. "Update from ROR" stays disabled. |
| Development data | **Adopted** | A seed command, `seed_organization_management`, in the demo app. |

## What already exists

| Piece | Where the search stopped |
|---|---|
| Rows with a mark, name, meta line and actions | This repo: `c-list`, `c-contributor.row`, `c-contributor.avatar` |
| The organization picker | This repo: `AffiliationPicker`, `c-contributor.tab.affiliation-results`, `c-contributor.tab.pick` and `c-onboarding.affiliation-search` |
| An organization from a registry record, its domains and parent's domains | This repo: `Ror().profile`, `Organization.domains()` |
| A confirmed email at an organization | This repo: `Affiliating.has_confirmed_email_at` and `Organization.has_email_at` |
| Current managers | This repo: `AffiliationQuerySet.managers()` and `owners()`, `Organization.is_managed_by()`, `is_editable_by()` |
| Handing ownership on | This repo: `Organization.transfer_ownership()` |
| Adding an organization and making its owner | This repo: `Affiliating.create_organization`, extended here |
| A `URLField` laid out with `https://` in front | An installed package: crispy's `PrependedText` in the daisyUI pack. The about step's field template is for formset rows only |
| The page frame, page title and lead | This repo: `FairDMTemplateView` with `page_view.html` |
| The record of a request to manage | New code: one model, `OrganizationRequest` |
| The service that decides who manages an organization | New code: `Managing` |
| The four pages and the form | New code, ported from the prototype |
