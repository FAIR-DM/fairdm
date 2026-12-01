# Research: FS-045 Add, end and remove the organisations you work at, with ROR

The full investigation is done when the feature is planned. This file holds what was checked while
specifying.

## Assumptions checked

Each was checked against `main` at `dcafea51a` by reading the code and the tests that cover it.
The test suite could not be run on the machine the specification was written on, because the GDAL
library is missing there.

| Assumption in the specification | Where on `main` | Result |
|---|---|---|
| An affiliation has a type of pending, member, administrator or owner, a primary flag, and partial start and end dates | `Affiliation` in `fairdm/contrib/contributors/models.py` | Holds. `start_date` and `end_date` are `PartialDateField`s. |
| One affiliation per person and organization, and one primary affiliation per person | `Affiliation.Meta.constraints`, `Affiliation.clean` | Holds. Both are database constraints. |
| Saving a primary affiliation clears the previous one | `Affiliation.save` | Holds, in one transaction. |
| A pending or ended primary affiliation names no organization | `Person.primary_affiliation`, tests `test_a_pending_or_ended_primary_affiliation_names_no_organization` and `test_a_pending_primary_affiliation_names_its_organization_nowhere` | Holds. |
| An organization's people list leaves out pending and ended affiliations | `plugins/organisation.py` `get_queryset`, test `test_pending_and_former_members_are_listed_for_no_viewer` | Holds. |
| An ended owner affiliation confers no ownership | `AffiliationQuerySet.owners` | Holds. Basis of D5. |
| A new affiliation is pending when the organization has managers | `AffiliationForm.save` in `forms/forms.py` | Holds, counting owners and administrators without checking the end date. This feature counts current ones only (D2). |
| The person's editing page leaves affiliations out and tells them where email and sign-ins are managed | `PersonProfileForm.Meta.fields` in `forms/profile.py`, `contributors/plugins/update.html`, test `test_the_page_links_to_the_account_centre` | Holds. The notice is where D9 adds organizations. |
| The Contributors tab has an affiliation picker: ORCID record first, the person's, then the portal's, a typed name as a new row | `plugins/tab_people.py` `affiliation_flow` and `affiliation_results`, `cotton/contributor/tab/affiliation_results.html`, `pick.html`, `foot.html`, `new_row.html`, `contributors/tab/sheets/affiliation_search.html` | Holds. ROR results are a separate step there (`stage=ror`), not a group in the list. The prototype adds the group through new context, so the tab's own steps render as before. |
| ROR is searched and fetched on `main` | `Ror` in `services/registries.py`, `Organization.from_ror` | Holds. The search returns active organizations with display name and detail. It does not return domains, which the build adds (planning notes). |
| ORCID affiliations are read on `main` | `Orcid().affiliations` in `services/registries.py` | Holds for name, ROR ID, whether current and the end year. Start date and department are not read (D11). |
| A partial date can be checked against today and compared with another | django-mvp-forms 0.11 `PartialDateField.limit` and `PartialDateField.span` | Holds. `span("2020-03")` gives 1 to 31 March 2020 and `span("2020")` the whole year, which is what FR-006's comparison at each date's precision uses. |
| Request to join on an organization's page does nothing yet | `contributors/overview/organization.html`, drawn with `c-actions.pending` | Holds. Nobody can add their own affiliation on `main`. |

## Planning notes answered

| Note | Adopted? | Reason |
|---|---|---|
| The prototype's step, form and helpers are the design | Adopted for the screens, **not adopted for the code** | The prototype's faked ORCID records, its own ROR client and its department kept in `person.config` are replaced by `Orcid`, `Ror` and a field on `Affiliation` |
| Port the page and the two partials | Adopted | The page stays a template. The two partials become Cotton components, because the standard is components and never `{% include %}` |
| The prototype's changes to `affiliation_results.html` and `pick.html` | Adopted, as optional inputs | Every new input is optional, so the Contributors tab renders as before. Its own tests are the check |
| CSS rules the step uses | Adopted | Only the rules `onboarding.css` still lacks are added |
| Organization picker (portal plus ROR) | Adopted | Built here from the tab's own markup. FS-047 reads `picker.py` and the service, and the plan names it as the second use |
| A partial date | Adopted as it is | `PartialDateField` and `PartialDateInput` from django-mvp-forms 0.11 |
| A row with actions at the end | Adopted | `c-list` with `c-contributor.row` and its actions slot. This is the first feature to use them, as FS-044's research recorded |
| Fields with a label, an asterisk and help text | Adopted | Crispy renders the form |
| ORCID and ROR records | Adopted | `Orcid().affiliations` and `Ror`. No second client |
| Duplication to remove | Adopted | `create_organization` and `organization_from_ror` in `services/affiliating.py` are the one place organizations are added |
| No change to any other repository | Adopted | |
| Reuse components first | Adopted | The only new components are the picker and the details step, both the tab's markup given a different page |
| Required fields marked, no "(optional)", an em dash for empty, one card per step | Adopted | The step sits in the frame's one card |
| Where the department is stored (D8) | Settled | `Affiliation.department`, a `CharField`. It is read from the affiliation, so it follows the one person at the one organization |
| Where ROR's domains are kept | Settled | In the organization's `synced_data`, which a sync from ROR already fills with the raw record that carries `domains`. An organization without them is fetched once and the record stored |
| Reading the start date and department from ORCID (D11) | Settled | `Orcid.affiliations_from` reads `start-date` and `department-name` from the same entry it reads the end date from, and returns them with the row |
| The `independent` answer (D10) | Settled | `Onboarding.independent`, a boolean on the record FS-044 built |

## What the build rests on, checked

| Assumption | Where | Result |
|---|---|---|
| The ROR v2 record has `domains` | `tests/test_contrib/test_contributors/recorded/ror-record.json` and `ror-search.json` | Holds. `Ror.record_of` does not read it yet |
| ORCID gives a start date and `department-name` in each employment summary | ORCID's public API schema. The recorded activities answer holds neither, so the build adds them to its test data | Holds in the schema. `Orcid.affiliations_from` reads only the end date |
| An organization has a `parent` | `Organization.parent` in `models.py` | Holds. D3 reads it |
| A person's confirmed addresses are allauth `EmailAddress` rows with `verified=True` | allauth, used by the account centre | Holds |
| Another person's affiliation cannot be reached by guessing its key | Each action filters `person=request.user` | Built as FR-015 |
| `StepView` follows `?next=confirm` only | `RETURN_PARAM` and `RETURN_VALUE` in `views.py` | Holds. The plan adds one more value, `profile` |

## The prototype read

`AffiliationsStep` in the prototype's `fairdm/contrib/onboarding/views.py` was read in full, with
`AffiliationDetailsForm` and the ROR and domain helpers in `services.py`. Where it differs from
what this specification requires, the decision is in `decisions.md`: ending an owner affiliation
(D5), where the department is stored (D8), and the managers counted (D2).
