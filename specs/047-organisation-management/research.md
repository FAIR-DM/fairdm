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
| People already wait as pending members with no page to approve them | `AffiliationForm.save()` in `forms/forms.py` makes a new affiliation pending when the organization has an owner or administrator | Holds. Only the Django admin can approve them today. Note: the form counts ended managers too, which is the older form's own behaviour and FS-045's to settle. |
| Writing an administrator or owner affiliation in the Django admin needs `manage_organization`, which only an owner holds | `OrganizationPermissionBackend` in `permissions.py`, `admin.py` | Holds. The portal page lets any manager make managers (decisions D2). |
| An organization creation view exists | `OrganizationCreateView` in `views/organization.py` | Exists but no URL routes to it. |
| The prototype's take-control routes | `control_route()` and `TakeControl.post()` on `prototype-onboarding` | Manager, then managers, then email domain, then community manager, in that order. |
| An organization without registry domains takes its parent's | `domains_of()` on `prototype-onboarding` | Holds in the prototype. `main` has no domain lookup yet; FS-045 brings it for affiliations. |
