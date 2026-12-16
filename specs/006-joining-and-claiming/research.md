# FS-006 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/010-profile-claiming/research.md
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/044-onboarding-steps/research.md (all of it: the setting-up steps, and the rows on the home page's setting-up panel, which FS-021 also takes)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/045-affiliations-with-ror/research.md (all of it: the "Where you work" step is where a person adds their affiliations, which FS-005 also takes)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/046-personal-identifiers/research.md (all of it: the "Personal identifiers" step shares the ORCID panel and the identifier rows with the Your identity page, which FS-004 also takes)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/047-organisation-management/research.md (all of it: taking control of an organisation is read here, members and managers in FS-005)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/048-community-review/research.md

Each section below keeps its own D-numbers and R-numbers. A D-number in research.md refers to the decisions section of the same topic in decisions.md, except under "Joining and claiming a profile", whose D-numbers are decision records written into the research itself and kept here as they were.

## Joining and claiming a profile

**Feature:** 010-profile-claiming
**Date:** 2026-02-18
**Status:** Planning

---

### Overview

This research document captures findings specific to implementing the profile claiming and account linking features described in [the 2026-02 specification](https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/010-profile-claiming/spec.md). For foundational research on polymorphic FK structure, unclaimed state semantics, and merge feasibility, see [009 research](https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/research.md) (Supplementary Research section, Q1-Q4).

---

### Decision Records

#### D1: Primary Claiming Mechanism = ORCID Pre-Signup Intercept

**Decision:** ORCID claiming via `pre_social_login` hook is the primary claiming flow.

**Rationale:**

- Highest security (ORCID is a trusted identity provider)
- Lowest complexity (no merge required — activate unclaimed Person before account creation)
- Already architecturally supported (existing adapter at fairdm/contrib/contributors/adapters.py)
- Fewest edge cases (no duplicate FK conflicts, no session invalidation)

**Implementation note:** The current adapter has a bug in the `is_active=False` branch (raises `ImmediateHttpResponse` to redirect to signup instead of activating the person in place). See [009 research Q4](https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/research.md#q4-allauth--existing-inactive-user) for the fix.

**Alternatives considered:**

- Email-based claiming: More complex, requires mandatory email verification, higher security risk
- Token-based claiming: Good for admin-initiated claiming but doesn't support self-service
- Post-signup merge: Highest complexity, most edge cases

**Status:** Approved for FS-006 implementation

---

#### D2: Email-Based Claiming Requires Mandatory Email Verification

**Decision:** Email-based claiming (via `save_user` adapter hook) will ONLY be enabled when `ACCOUNT_EMAIL_VERIFICATION = "mandatory"`.

**Rationale:**

- Without email verification, anyone who knows (or guesses) a pre-enrolled email can claim that researcher's entire profile
- This is an unacceptable account takeover risk
- Mandatory verification ensures the claimant actually controls the email address

**Implementation:**

```python
def save_user(self, request, user, form, commit=True):
    if getattr(settings, "ACCOUNT_EMAIL_VERIFICATION", "none") != "mandatory":
        # Email claiming is unsafe — skip it
        return super().save_user(request, user, form, commit=commit)
    # ... email claiming logic ...
```

**Activation trigger:** Use `allauth.account.signals.email_confirmed` signal to activate the unclaimed Person after verification, not at signup time.

**Status:** Approved for FS-006 implementation

---

#### D3: Token-Based Claiming for Admin-Initiated Flows

**Decision:** Implement one-time claim links using Django's `TimestampSigner` with 7-day expiration.

**Rationale:**

- Most secure non-ORCID claiming mechanism
- Admin can send claim link to researcher's known email
- Time-limited, single-use, HMAC-signed (resistant to forgery)
- Works for researchers without ORCID

**Security properties:**

- Token includes Person PK signed with HMAC-SHA256
- Max age: 7 days (configurable via `CLAIM_TOKEN_MAX_AGE` setting)
- Token invalidated on first successful claim (Person is deleted or activated)
- Leakage risk equivalent to "reset password" link (acceptable standard)

**Implementation pattern:** See [009 research Q2.2d](https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/research.md#q2-non-orcid-claiming-approaches) for `generate_claim_token()` and `validate_claim_token()` utilities.

**Status:** Approved for FS-006 implementation

---

#### D4: Name Matching for Suggestions Only, Never Auto-Claim

**Decision:** Fuzzy name matching will generate suggestions for admin review but will NEVER auto-claim profiles.

**Rationale:**

- Names are not unique identifiers (same name, different person is common in academia)
- Name formatting variance is high ("J. Smith", "John Smith", "Smith, John")
- Even 95%+ similarity scores produce false positives at portal scale
- Auto-claim based on name match = unacceptable risk of merging wrong people

**Implementation:**

- Use `rapidfuzz.fuzz.token_sort_ratio` with threshold 0.85
- Return results directly to admin UI (on-demand, no DB persistence)
- Admin must manually confirm before claim/merge

**Algorithm choice:** Token sort ratio (vs Levenshtein, Jaro-Winkler, Soundex) because it handles name part reordering ("Smith, John" ↔ "John Smith") without false positives.

**Status:** Approved for FS-006 implementation

---

#### D5: Post-Signup Merge as Last Resort Only

**Decision:** Post-signup merge (Person B already registered, then discovered duplicate Person A) is supported but discouraged.

**Rationale:**

- High complexity: Session invalidation, FK reassignment, unique constraint conflict resolution
- Risk of data loss if not implemented correctly
- Pre-signup interception (ORCID, email, token) is always preferable

**When unavoidable:**

- Admin discovers duplicate after researcher has registered and accumulated contributions
- Both Person A (unclaimed) and Person B (active) have valuable data to preserve

**Implementation requirements:**

- Must run in `transaction.atomic()` to prevent partial merges
- Must handle `unique_together` conflicts (Contribution, OrganizationMember)
- Must invalidate all sessions for `person_discard`
- Must reassign allauth EmailAddress, SocialAccount, guardian UserObjectPermission
- Must delete true duplicate Contribution records before FK reassignment

**Detailed algorithm:** See [009 research Q3](https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/research.md#q3-edge-cases-for-claiming) for full `merge_persons()` implementation.

**Status:** Approved for FS-006 implementation (edge case handler)

---

#### D6: Audit Trail for All Claiming Events

**Decision:** All claiming events (successful claims, merge operations, failed attempts) will be logged to `ClaimingAuditLog` and optionally to django-activity-stream.

**Rationale:**

- Security: Detect unauthorized claim attempts
- Compliance: Provide audit trail for data governance
- Support: Help admins debug claiming issues

**Logged events:**

- ORCID claim (pre-signup interception)
- Email claim (post-verification activation)
- Token claim (one-time link usage)
- Manual admin claim/merge
- Failed claim attempts (expired token, wrong email, etc.)

**Fields to log:**

- `claimed_person` (the unclaimed Person being claimed)
- `claiming_user` (the authenticated user claiming, if applicable)
- `claim_method` (ORCID, EMAIL, TOKEN, ADMIN_MANUAL)
- `timestamp`
- `ip_address` (for security auditing)
- `success` (boolean)
- `failure_reason` (if success=False)

**Status:** Approved for FS-006 implementation

---

#### D7: django-invitations Integration with Claiming Flows

~~**Decision:** Use django-invitations' `INVITATIONS_INVITATION_ONLY` setting to complement claiming flows for invitation-restricted portals.~~

> **Superseded 2026-08-31:** django-invitations is removed (GPL-3.0, incompatible with this
> project's MIT license, issue #266). The invitation-only signup gate now lives on FairDM's own
> `FAIRDM_INVITATION_ONLY_SIGNUP` setting (`fairdm/conf/settings/auth.py`), read by the same
> `AccountAdapter.is_open_for_signup()` this decision describes. The rest of D7 — that token claims
> bypass the gate, ORCID claiming intercepts before it, and email claiming is inherently compatible
> — is unaffected by the setting rename.

**Rationale:**

- Some portals restrict signup to invited users only (`INVITATIONS_INVITATION_ONLY = True`)
- Claiming via token link MUST bypass the invitation-only restriction (admin already vouches for the person)
- Claiming via ORCID social login MUST respect the portal's invitation policy unless the person has an existing unclaimed profile (pre-social-login intercept happens before invitation check)
- Email claiming is inherently compatible: the admin pre-assigns an email, so the person was effectively "invited" to that profile

**Implementation:**

- `AccountAdapter.is_open_for_signup()` already checks `INVITATIONS_INVITATION_ONLY`
- Token claim flow stores token in session; `is_open_for_signup()` MUST check for pending claim token in session and allow signup if valid
- ORCID pre-social-login intercept happens before signup check, so invitation-only does not block ORCID claiming of existing profiles

**Status:** Approved for FS-006 implementation

---

#### D8: Privacy and Security Design Principles

**Decision:** Treat user privacy and data security as first-class, non-negotiable concerns across all claiming pathways.

**Rationale:**

- Profile claiming involves identity linking — incorrect links mean one person gains access to another's attribution history
- Research data portals may contain sensitive attribution information
- GDPR and institutional data governance requirements apply

**Security controls by pathway:**

| Pathway | Identity Verification | Risk Level | Mitigation |
|---------|----------------------|------------|------------|
| ORCID | External IdP (ORCID.org) | Low | Trusted third-party verification |
| Email | Email verification (mandatory) | Medium | allauth mandatory email verification |
| Token | Admin vouches + HMAC-signed link | Medium | Single-use, 7-day expiry, HMAC-SHA256 |
| Merge | Admin-only operation | Low | Requires admin permission, transaction atomic |
| Name match | Suggestion only | N/A | Never auto-claims; admin review required |

**Additional security requirements:**

- All claim events logged with IP address for forensic analysis
- Rate limiting on token claim endpoint (prevent brute force)
- Claim tokens MUST NOT be guessable (TimestampSigner provides cryptographic signing)
- Session invalidation for merged accounts prevents stale session exploitation
- CSRF protection on all claim form submissions
- No PII leakage in claim URLs (token is opaque signed string, not plain PK)

**Status:** Approved for FS-006 implementation

---

### Technical Findings Summary

#### Polymorphic Merge Safety

**Finding:** Polymorphic FK reassignment is safe when both instances are the same subtype (Person → Person).

**Key insights from research:**

- `polymorphic_ctype` does NOT need updating when merging same-subtype instances
- FK reassignment via `.update(contributor_id=new_pk)` works correctly
- CASCADE deletion order matters: reassign FKs first, THEN delete the discard person
- Must use `transaction.atomic()` to prevent partial merges

**Source:** [009 research Q1](https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/research.md#q1-django-polymorphic-fk-reassignment--merge-feasibility)

---

#### Allauth Adapter Hook Ordering

**Finding:** The `pre_social_login` hook for ORCID claiming has a bug in the current implementation.

**Current behavior:**

- Active unclaimed Person → correctly handled (activates and connects)
- Inactive unclaimed Person → redirects to signup → creates duplicate Person ❌

**Root cause:** The `else` branch at adapters.py:~65 raises `ImmediateHttpResponse` to redirect, allowing allauth to continue normal signup flow.

**Correct behavior:** Activate the unclaimed Person and connect the social account IN `pre_social_login`, then raise `ImmediateHttpResponse` to complete login immediately (bypassing signup form).

**Source:** [009 research Q4.4a](https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/research.md#q4-allauth--existing-inactive-user)

---

#### Email Claiming Security Risk

**Finding:** Email-based claiming without mandatory email verification is HIGH RISK.

**Attack scenario:**

1. Admin pre-enrolls researcher as unclaimed Person with email="<target@example.com>"
2. Attacker registers with email="<target@example.com>" (if verification not required)
3. Attacker gains access to researcher's entire contribution history and identifiers

**Mitigations required (ALL must be active):**

- `ACCOUNT_EMAIL_VERIFICATION = "mandatory"`
- Rate-limit signup attempts
- Activate Person only AFTER email confirmation signal
- Log all claiming events to audit trail
- Optionally: Notify researcher at original email when profile is claimed

**Source:** [009 research Q2.2a, Q4.4c](https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/research.md#q2-non-orcid-claiming-approaches)

---

#### Unique Constraint Conflicts During Merge

**Finding:** `Contribution.unique_together = ("content_type", "object_id", "contributor")` causes `IntegrityError` if both persons have contributions to the same object.

**Resolution strategy:**

1. Before bulk FK update, identify duplicate Contribution records
2. Merge roles from duplicate B into duplicate A (if different roles)
3. Delete duplicate B
4. Then reassign remaining Contribution FKs

**Code pattern:**

```python
for contrib_b in Contribution.objects.filter(contributor_id=discard_pk):
    try:
        contrib_a = Contribution.objects.get(
            contributor_id=keep_pk,
            content_type=contrib_b.content_type,
            object_id=contrib_b.object_id,
        )
        contrib_a.roles.add(*contrib_b.roles.all())  # Merge roles
        contrib_b.delete()
    except Contribution.DoesNotExist:
        contrib_b.contributor_id = keep_pk
        contrib_b.save()
```

**Source:** [009 research Q3.3a](https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/research.md#q3-edge-cases-for-claiming)

---

#### D9: django-super-deduper — Evaluated and Rejected as Dependency

**Investigated:** 2026-03-31
**Package:** [mighty-justice/django-super-deduper](https://github.com/mighty-justice/django-super-deduper)
**Latest release:** v0.1.4 (May 2020) — last commit 3 years ago

**What it does:**

`django-super-deduper` provides a `MergedModelInstance` class that introspects a model's `_meta.get_fields()` to discover all related fields (FK, O2O, M2M, GenericRelation) and migrates them from alias objects to a primary object. The core API is:

```python
from django_super_deduper.merge import MergedModelInstance

merged = MergedModelInstance.create(
    primary_object=person_keep,
    alias_objects=[person_discard],
    keep_old=False,           # delete alias after merge
    merge_field_values=True,  # copy non-empty alias field values onto primary
)
```

It also provides `create_with_audit_trail()` which returns `(primary_object, list_of_modified_objects)`.

**Relevant capabilities for Profile Claiming merge (the `merge_persons()` service):**

| Capability | Supported? | Notes |
|---|---|---|
| FK reassignment (O2M) | ✅ | Auto-discovers via `get_fields()`; catches `ValidationError` from unique constraints |
| M2M reassignment | ✅ | Removes from alias, adds to primary |
| O2O reassignment | ✅ | Only if primary side is empty (null) |
| Field value fill-in | ✅ | Primary empty fields filled from alias |
| Unmanaged model skip | ✅ | `field.related_model._meta.managed` guard |
| Polymorphic models | ⚠️ | Uses `isinstance(alias, primary.__class__)` check — works for same-subtype merges, but does not handle `polymorphic_ctype` or pointer tables explicitly |
| `transaction.atomic()` | ❌ | Caller must wrap; library does NOT provide atomicity |
| Session invalidation | ❌ | Not in scope for the library |
| Guardian perm transfer | ❌ | Not in scope for the library |
| Audit logging | ❌ | Only debug logging to Python logger, no structured event log |
| allauth records | ⚠️ | Would discover and attempt to reassign `EmailAddress`/`SocialAccount` FKs, but has no awareness of allauth's unique constraints |

**Critical blocking limitation — Contribution role data loss:**

The library handles `ValidationError` from `validate_unique()` during FK reassignment by:
1. Setting the FK to `None` if the field is nullable
2. **Deleting the object** if the field is not nullable

For `Contribution`, the `contributor` FK is **not nullable** and `unique_together = ("content_type", "object_id", "contributor")`. When `person_keep` and `person_discard` both have a `Contribution` to the same object, the library would **silently delete the duplicate Contribution record** rather than merging its `roles` M2M data into the surviving record.

This is domain-incorrect for FairDM: a contributor's role data (e.g., "Conceptualization", "Investigation") would be dropped without warning. Our existing research (D5, Q3 in 009 research) already identified the correct approach — merge roles first, then reassign — which django-super-deduper cannot do without domain knowledge.

**Compatibility with Django 5.x:**

The package declares `Django >= 1.11` as its only constraint. There are no Django 5.x test results, no CI pipeline runs on Django 5.x, and the `_meta.get_fields()` API it relies on has been stable since Django 1.8. Likely functional but not tested or validated against the project stack.

**Maintenance status:**

| Metric | Value |
|---|---|
| Latest release | v0.1.4 — May 2020 |
| Last commit | ~3 years ago (CI queue name update only) |
| GitHub stars | 32 |
| Open issues | 2 |
| Open PRs | 11 (unreviewed) |
| Python support declared | 3.6 only |
| Test coverage | ~90% on Python 3.6 / Django 1.11 |

The package is effectively abandoned. Adopting it means carrying an unmaintained transitive dependency for functionality we are better positioned to implement in-house.

**Net assessment — Do Not Use as dependency:**

The ~30 lines of FK-discovery boilerplate it saves are completely offset by:

1. **Incorrect `unique_together` resolution** — deletes Contribution records instead of merging roles (data loss, unacceptable)
2. **Security gaps** — no session invalidation, no guardian permission transfer; these are non-negotiable for the merge operation
3. **No atomicity** — caller must still wrap everything in `transaction.atomic()`
4. **Audit trail incompatibility** — library has no hook to emit `ClaimingAuditLog` events
5. **Abandoned package** — last real update 2020, no Django 5 validation
6. **Marginal savings** — the remaining custom scaffolding (roles merge, allauth reassignment, sessions, permissions, audit log) is the majority of the work regardless

**Decision: Implement `merge_persons()` in-house without this dependency.**

The library's source code (particularly `_handle_o2m_related_field` in `merge.py`) is a useful reference implementation for the FK-discovery loop pattern and the `validate_unique()` error-handling structure. The implementation of `merge_persons()` may draw on it as inspiration for the internal structure of `_reassign_contributions()` and related helpers, but should not install or import it.

**Status:** Rejected for FS-006 — implement `merge_persons()` directly in `fairdm/contrib/contributors/services/merge.py`

---

### Open Questions

*No open questions at this time. All claiming mechanisms have been researched and decision records are complete.*

---

### References

- [Feature 009 Research: Supplementary Research on Claiming & Merging](https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/research.md#supplementary-research-contributor-claiming--merging)
- [django-allauth documentation: Adapter methods](https://docs.allauth.org/en/latest/account/advanced.html#creating-and-populating-user-instances)
- [Django cryptographic signing: TimestampSigner](https://docs.djangoproject.com/en/stable/topics/signing/)
- [django-polymorphic documentation: Queryset methods](https://django-polymorphic.readthedocs.io/en/stable/queryset_methods.html)

## Setting up a profile in steps

Read against `main` on 2026-12-01, with the prototype on `prototype-onboarding` as the agreed
design (`PROTOTYPE.md`, "2. Onboarding in six steps", "The shared pieces", "The look").

### Assumptions checked

Each one is something the specification takes as already working on `main`, checked against the
code at the commit the branch starts from.

| Assumption | How it was checked | Result |
|---|---|---|
| An email sign-up on `main` gets an account with no name | Read `fairdm/contrib/contributors/forms/account.py` (`SignupForm` adds only a crispy helper to allauth's form, which asks for email and password) and `Person.save` in `fairdm/contrib/contributors/models.py`, which fills `name` from `first_name` and `last_name` | Holds. The public name is empty after an email sign-up |
| `Person` has the fields the steps write: `first_name`, `last_name`, `name`, `alternative_names` (a list of strings), `profile`, `links` (a list), `image` | Read `Contributor` and `Person` in `fairdm/contrib/contributors/models.py` | Holds |
| The profile edit page accepts `http://` links and any number of them, and other names one per line | Read `PersonProfileForm` in `fairdm/contrib/contributors/forms/profile.py` (`LinesField` with `URLValidator(schemes=["http", "https"])`, no limit) | Holds. Hence the edge cases on stored links and stored other names |
| The dashboard has a named `dashboard.getting_started` place, empty, at the top of the wide column, and a portal can replace any place | Read `fairdm/templates/fairdm/dashboard.html` and 043's FR-013 to FR-015 (the dashboard, now FS-021); `tests/test_templates/test_dashboard_places.py` fills `dashboard.getting_started` | Holds. The place belongs to issue 769, so setting up takes a new one |
| django-mvp's formset component draws tabular rows with an add button and respects `max_num` | Read `mvp/templates/cotton/mvp/form/formset/index.html` in django-mvp 0.41.1, the version locked in `uv.lock` (`layout` prop with `tabular`, `add-label`, `formset.max_num` in its Alpine state) | Holds |
| django-mvp-forms provides `ImageInput`, `CharactersLeftTextarea` and the daisyUI layout for crispy's `PrependedText` | Imported from django-mvp-forms 0.11.2 (as locked) in a fresh environment; found `mvp_forms/templates/daisyui/layout/prepended_appended_text.html`; `crispy_forms.bootstrap.PrependedText` imports | Holds |
| A `URLField` typed without a scheme gets `https://` | `forms.URLField().clean("example.org")` on Django 6.0.9 returns `https://example.org` | Holds |
| daisy-cotton has the steps, progress and alert components the frame uses, and django-mvp its messages and brand logo | Listed the installed templates: `cotton/steps/`, `cotton/progress.html`, `cotton/alert.html`, `cotton/mvp/messages.html`, `cotton/mvp/brand/` | Holds |
| `c-list` and `c-contributor.row` exist on `main` | Found `fairdm/templates/cotton/list/` and `fairdm/contrib/contributors/templates/cotton/contributor/row.html` | Holds |
| The shared test database and the project's environment run the dashboard tests | `tests/test_templates/test_dashboard_places.py` run from a checkout of the branch against a shared PostGIS database | Holds. Six tests pass |

### Planning notes, answered

Each of the maintainer's notes (`planning-notes.md`) answered under its own words.

| Note | Adopted? | Reason |
|---|---|---|
| A row: mark or avatar, name, meta line, actions at the end becomes `c-list` with `c-contributor.row` | Adopted for the pieces, **not used by this feature** | Nothing in the three steps or the panel is a contributor row: the confirm step is a labelled summary and the panel is a list of parts left. The first sibling that lists people or organisations (the organisations step, FS-006) adopts the two components, which are on `main` already. Nothing is built here |
| "Why we ask" is daisy-cotton's alert as it is, and the form field's help text | Adopted | The name step carries one `c-alert` for why a name is asked in parts. Every other explanation is a field's help text |
| Fields with a label, an asterisk when required and help text are crispy forms everywhere | Adopted | The name step's fields and the about you step's fields are Django forms drawn by crispy's `FormHelper` in the daisyUI pack, so the prototype's hand-built "What should we call you?" becomes a form field. This is the first use of crispy on the steps. FS-004 to FS-006 are the second use |
| Repeatable rows with an add button are django-mvp's `c-mvp.form.formset` | Adopted | Other names (`OtherNameFormSet`) and links (`LinkFormSet`). This is the first use. FS-004 and FS-005 reuse it for identifiers and organisations |
| A web address with https:// is a plain `URLField` with crispy's `PrependedText` | Adopted | `HttpsInput`, `HttpsField` and the widget template are not ported. The field's own clean rejects `http://` and refuses a non-web address. A person who types `https://` in front of the address typed gets it dropped before the field cleans, so it is never doubled |
| Profile image is django-mvp-forms `ImageInput(aspect_ratio=1, show_input=False, height=9, mask="circle")` | Adopted | As `PersonProfileForm` uses it. First use on the steps |
| The home page draws the onboarding panels twice. One copy once the dashboard can order its sidebar above the main column on a phone | Adopted | The panel's place is one block, drawn once. The page's grid puts it first on a narrow screen and at the top of the side column from `lg` up (decision D13) |
| Inline `style=` attributes stand in for spacing utilities | Adopted | The ported templates use Tailwind and daisyUI utilities. The ported CSS file keeps only the rules for classes the frame, fields and summary use |

### What already exists

One line per piece the plan would write, with the first place on the checklist where the search
stopped.

- **The steps' frame, the run of steps and the progress bar**: daisy-cotton's `c-steps`,
  `c-steps.step` and `c-progress`, django-mvp's `c-mvp.brand.logo` and `c-mvp.messages`. Installed
  packages. The frame template is new, ported from the prototype's `welcome/base.html`.
- **A card holding the step**: daisyUI's card classes as the prototype uses them. The browser and
  the installed stylesheet.
- **Name, biography, links and image fields**: `Person` on `main` already stores each. The
  prototype's forms are rebuilt as crispy forms (a new module, `fairdm/contrib/onboarding/forms.py`).
- **Repeatable rows**: `c-mvp.form.formset`. An installed package.
- **A profile image input**: `ImageInput` in django-mvp-forms. An installed package.
- **A biography counter**: `CharactersLeftTextarea` in django-mvp-forms. An installed package.
- **A web address with a fixed prefix**: `PrependedText` and its daisyUI layout. Installed packages.
- **A message**: `django.contrib.messages` and `c-mvp.messages`. Installed packages.
- **Holding a signed-in account at a page**: no middleware on `main` does this.
  `mvp_compliance.middleware.AgreementMiddleware` holds an account at a page until it agrees, and is
  read as the pattern for what is exempt. A new middleware in the new app. Nothing installed fits,
  because the condition is this portal's.
- **The record of which steps are done**: no model on `main`. A new model, `Onboarding`.
- **The list of steps**: nothing on `main`. A new small module in the new app holding `Step` and
  the tuple `STEPS`.
- **The steps' base view, the model's methods and manager, the links and other-name forms**: new
  code in the new app. The one thing that exists is `split_name` in
  `fairdm/contrib/contributors/plugins/tab_people.py`, which splits a name at its last space as the
  spec wants, and is reused.
- **The dashboard's panel**: a new component in `fairdm/templates/cotton/dashboard/`, beside the
  existing ones, drawn with `c-overview.panel`, which exists on `main`.

### Unknowns settled

- **Where the new app lives**: `fairdm/contrib/onboarding`, label `onboarding`, as the prototype's
  app, added to `INSTALLED_APPS` after `fairdm.contrib.identity`. The `identity` app is the portal's
  identifier vocabulary and is not the place for setting up.
- **How the later steps plug in**: each later step's feature adds its own `Step` to `STEPS` at its
  place in the agreed order (decision D11).
- **How the home page learns what is left**: the view's `get_dashboard_context` gains one entry,
  `dash["setting_up"]`, as FS-021 built every other panel's data. The prototype's `onboarding_tasks`
  template tag is not ported.
- **The hold**: a middleware after authentication and messages, answering only a `GET` full page
  load. Its exceptions are matched on the resolved address, not a fixed list of prefixes, where the
  prototype listed prefixes.
- **A stored link that is not `https://`**: shown in full under the prefix and refused on saving
  with an error that names the fix. A prefix already typed is never doubled.

## The "Where you work" step

The full investigation is done when the feature is planned. This file holds what was checked while
specifying.

### Assumptions checked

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

### Planning notes answered

| Note | Adopted? | Reason |
|---|---|---|
| The prototype's step, form and helpers are the design | Adopted for the screens, **not adopted for the code** | The prototype's faked ORCID records, its own ROR client and its department kept in `person.config` are replaced by `Orcid`, `Ror` and a field on `Affiliation` |
| Port the page and the two partials | Adopted | The page stays a template. The two partials become Cotton components, because the standard is components and never `{% include %}` |
| The prototype's changes to `affiliation_results.html` and `pick.html` | Adopted, as optional inputs | Every new input is optional, so the Contributors tab renders as before. Its own tests are the check |
| CSS rules the step uses | Adopted | Only the rules `onboarding.css` still lacks are added |
| Organization picker (portal plus ROR) | Adopted | Built here from the tab's own markup. FS-005 reads `picker.py` and the service, and the plan names it as the second use |
| A partial date | Adopted as it is | `PartialDateField` and `PartialDateInput` from django-mvp-forms 0.11 |
| A row with actions at the end | Adopted | `c-list` with `c-contributor.row` and its actions slot. This is the first feature to use them, as FS-006's research recorded |
| Fields with a label, an asterisk and help text | Adopted | Crispy renders the form |
| ORCID and ROR records | Adopted | `Orcid().affiliations` and `Ror`. No second client |
| Duplication to remove | Adopted | `create_organization` and `organization_from_ror` in `services/affiliating.py` are the one place organizations are added |
| No change to any other repository | Adopted | |
| Reuse components first | Adopted | The only new components are the picker and the details step, both the tab's markup given a different page |
| Required fields marked, no "(optional)", an em dash for empty, one card per step | Adopted | The step sits in the frame's one card |
| Where the department is stored (D8) | Settled | `Affiliation.department`, a `CharField`. It is read from the affiliation, so it follows the one person at the one organization |
| Where ROR's domains are kept | Settled | In the organization's `synced_data`, which a sync from ROR already fills with the raw record that carries `domains`. An organization without them is fetched once and the record stored |
| Reading the start date and department from ORCID (D11) | Settled | `Orcid.affiliations_from` reads `start-date` and `department-name` from the same entry it reads the end date from, and returns them with the row |
| The `independent` answer (D10) | Settled | `Onboarding.independent`, a boolean on the record FS-006 built |

### What the build rests on, checked

| Assumption | Where | Result |
|---|---|---|
| The ROR v2 record has `domains` | `tests/test_contrib/test_contributors/recorded/ror-record.json` and `ror-search.json` | Holds. `Ror.record_of` does not read it yet |
| ORCID gives a start date and `department-name` in each employment summary | ORCID's public API schema. The recorded activities answer holds neither, so the build adds them to its test data | Holds in the schema. `Orcid.affiliations_from` reads only the end date |
| An organization has a `parent` | `Organization.parent` in `models.py` | Holds. D3 reads it |
| A person's confirmed addresses are allauth `EmailAddress` rows with `verified=True` | allauth, used by the account centre | Holds |
| Another person's affiliation cannot be reached by guessing its key | Each action filters `person=request.user` | Built as FR-015 |
| `StepView` follows `?next=confirm` only | `RETURN_PARAM` and `RETURN_VALUE` in `views.py` | Holds. The plan adds one more value, `profile` |

### The prototype read

`AffiliationsStep` in the prototype's `fairdm/contrib/onboarding/views.py` was read in full, with
`AffiliationDetailsForm` and the ROR and domain helpers in `services.py`. Where it differs from
what this specification requires, the decision is in `decisions.md`: ending an owner affiliation
(D5), where the department is stored (D8), and the managers counted (D2).

## The "Personal identifiers" step

Written while specifying. The full investigation is the build's.

### Assumptions checked

Each was checked on `main` at `dcafea51a`, by reading the code or running it.

| Assumption | How it was checked | Result |
|---|---|---|
| allauth's email, connections, set-password and change-password pages are routed under the Account Center | `reverse()` for `account_email`, `socialaccount_connections`, `account_set_password`, `account_change_password` and `account-center`, run in the development image | Routed at `/account-center/email/`, `/account-center/3rdparty/`, `/account-center/password/set/`, `/account-center/password/change/` and `/account-center/` |
| The ORCID sign-in address is FairDM's wrapper, which answers 404 without an application | `resolve("/account-center/orcid/login/")`, and `fairdm/contrib/contributors/views/orcid.py` | The wrapper resolves first. It turns `SocialApp.DoesNotExist` into a 404 |
| Connecting ORCID after joining puts nothing on the profile | Counted receivers of allauth's `social_account_added` and `social_account_removed` in the development image, and read `SocialAccountAdapter` | No receivers. Only `save_user`, at sign-up, writes the ORCID identifier |
| A signed-in person connecting ORCID is not guarded from the claim path | Read `SocialAccountAdapter.pre_social_login` and `claim_via_orcid` | Not guarded: it claims an unclaimed profile holding the iD and connects the ORCID account to it, whatever the login's process. Decided in D2 |
| allauth refuses to link an account already linked to another account | Read `allauth/socialaccount/internal/flows/connect.py`, `do_connect` | Refused with `connected_other` |
| allauth refuses to unlink the only linked account without a password or a confirmed email | Read `validate_disconnect` in the same file | Refused with `no_password` or `no_verified_email` |
| An identifier value is unique across identifier tables, and one per type per contributor | Read `AbstractIdentifier` in `fairdm/core/abstract.py` and `ContributorIdentifier.clean` | Both hold: `value` is unique, `clean` checks every identifier model, and a constraint allows one row of a type per contributor |
| ISNI and ResearcherID are concepts the contributor identifier type accepts | Read `tests/fixtures/vocabularies/identifier-types.ttl` (the published vocabulary's copy) and `ContributorIdentifier.type` | Both are members of the contributor collection the field is limited to. The person collection holds only ORCID iD and ResearcherID |
| A new ORCID identifier fetches the ORCID record and fills only a blank name | Read `ContributorIdentifier.dispatch_sync_task`, `sync_contributor_identifier` and `apply_orcid_record` | As assumed |
| No view lets a person edit their own identifiers | Searched for uses of `UserIdentifierForm` and `UserIdentifierFormSet` | Defined in `fairdm/contrib/contributors/forms/forms.py`, used nowhere |
| The Account Center menu can take a new entry | Read `mvp_accounts/menus.py` and the prototype's `onboarding/menus.py` | `AccountCenterMenu` takes a `MenuGroup` of `AccountEntry` items, as the prototype adds |
| ISNI is stored without spaces | Read `IdentifierFilter` in `fairdm/api/filters.py` and `AbstractIdentifier.get_absolute_url` | The filter matches a value with its spaces removed, as ISNI "is written in groups of four and stored without them". The resolver address strips spaces too |

### The build's investigation

Read against `main` at `4d3c455b2`, after specifications 044 and 045 were delivered.

#### What the planning notes asked, answered

- **The prototype's screens and code.** Adopted as the design. The step, Your identity, the
  identifier rows and the ORCID panel are rebuilt on `main`'s parts. Its test provider, its
  provider switch and its `services.py` fakes are not carried over.
- **The ORCID provider.** Adopted: allauth's `orcid` provider, which `main` configures. The
  claim-on-connect guard is tested with it (decision D2).
- **One ORCID panel.** Adopted: one Cotton component draws the step's section and Your identity's
  card.
- **Rows with `c-list` and `c-contributor.row`.** Adopted for the ways to sign in and the email
  addresses, which are rows of a mark, a name, a meta line and an action. `c-contributor.row`
  takes a contributor, which a sign-in method and an email are not. The plan therefore draws these
  rows with `c-list` and its list items, not with `c-contributor.row` (decision D12).
- **Alert and help text.** Adopted: `c-alert` where the step explains why, the field's help text
  elsewhere.
- **Crispy for the rows.** Adopted: the rows' helper draws the fields, as the links' rows do.
- **ORCID and ROR records through the existing fetch.** Adopted: a new ORCID identifier queues
  `sync_contributor_identifier`, so linking reaches the record through it.

#### What already exists

| Piece the plan needs | Where the search stopped |
|---|---|
| Sign in to ORCID | An installed package: allauth's `orcid` provider and `provider_login_url` with `process="connect"` |
| Whether an ORCID application is configured | An installed package: `get_adapter().list_apps(request, provider="orcid")` |
| Unlinking and its refusals | An installed package: allauth's connections page and `validate_disconnect` |
| Email addresses and whether they are confirmed | An installed package: allauth `EmailAddress` |
| Which organizations an email shows a person works at | This repo: `Organization.domains()` and the host rule in `Affiliating.has_confirmed_email_at` (FS-005). The rule is lifted into a method both read (decision D13) |
| The frame, `StepView`, `?next=` return, `Onboarding.mark` | This repo, FS-006 |
| Repeatable rows | An installed package: django-mvp's `c-mvp.form.formset` with `layout="tabular"` |
| A row with an action at its end | This repo: `c-list` |
| A web-address row | Not needed: no identifier is a web address |
| The ORCID icon | This repo: `c-icons.orcid` |
| Checking a value is held by another profile | This repo: `AbstractIdentifier.clean` loops over every identifier model. Its comparison is exact, so the spaces-free comparison an ISNI needs is new code in one service |
| ResearcherID and ISNI constants | This repo: `fairdm/core/vocabularies.py` holds `ISNI`. `RESEARCHER_ID` is new code beside it |
| Linking puts the iD on the profile, unlinking takes it off | New code: one service class and two receivers |
| The guard on connect | New code in `SocialAccountAdapter.pre_social_login` |
| The identifier rows' form and formset | New code: `UserIdentifierForm` is a model form over the person collection that offers ORCID as a typed type, so it is not adapted (decision D11) |
| Your identity page | New code: a view, a template and the menu entry |

#### Findings that shape the plan

- `social_account_added` is sent only by `SocialLogin.connect`, which a sign-up never calls, so the
  receiver never runs on the sign-up path that already writes the iD.
- `social_account_removed` is sent by `disconnect` after the account is deleted, with the deleted
  account, so the receiver reads its `uid` to find the identifier to take off.
- An identifier held by the person already (linking the same iD again) needs no write.
- A person's confirmed-email rule: FS-005 reads only verified addresses. Your identity
  lists every address, so the organization note on an address is read per address.
- `AffiliationsStepView.next_url` returns the editing page for a person who finished setting up.
  The identifiers step does the same, so Your identity is not the only way back for them (D14).
- Migrations: none. The feature stores nothing new.

## Taking control of an organisation

Written with the specification. The build's full research adds to it.

### Assumptions checked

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
| People already wait as pending members with no page to approve them | `AffiliationForm.save()` in `forms/forms.py` makes a new affiliation pending when the organization has an owner or administrator | Holds. Only the Django admin can approve them today. Note: FS-006 settled this for the step where people say where they work: only current managers count, and it decides the affiliation's type itself. The older form is not used by this feature. |
| Writing an administrator or owner affiliation in the Django admin needs `manage_organization`, which only an owner holds | `OrganizationPermissionBackend` in `permissions.py`, `admin.py` | Holds. The portal page lets any manager make managers (decisions D2). |
| An organization creation view exists | `OrganizationCreateView` in `views/organization.py` | Exists but no URL routes to it. |
| The prototype's take-control routes | `control_route()` and `TakeControl.post()` on `prototype-onboarding` | Manager, then managers, then email domain, then community manager, in that order. |
| An organization without registry domains takes its parent's | `domains_of()` on `prototype-onboarding`, then `Organization.domains()` on `main` after FS-005 | Holds. FS-005 delivered the lookup: an organization with a registry identifier uses the registry's list, and only one with no identifier takes its parent's. The spec's FR-005 is read that way. |

### Planning notes answered

| Note | Answer | Reason |
|---|---|---|
| Port the four pages, never redraw them | **Adopted** | Each page keeps the prototype's cards, order and wording. Its rows become `c-list` with `c-contributor.row`, as the where-you-work step draws them. |
| The row component | **Adopted** | `c-list` with `c-contributor.row` and its actions slot is on `main` (FS-005). The prototype's `ob-row` is not ported. |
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

### What already exists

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

## The community manager's review page

The full investigation comes with the plan. This file holds what the specification assumes already
works, checked on `main` before the specification was put up for review.

### Assumptions checked

- **Who holds the Community Manager role.** `PortalRoles.is_held_by()` in `fairdm/portal_roles.py`
  answers it from group membership, for active accounts only, and says a superuser in no group holds
  no role. Covered by `tests/test_portal_roles.py`. The page uses it as it is.
- **A community manager already maintains unclaimed profiles.** `Person.is_editable_by()` in
  `fairdm/contrib/contributors/models.py` gives the role, alone among roles, the right to edit a
  profile nobody can sign in to. The page's access follows the same rule.
- **Joining a profile to an account.** `join_profile()` in
  `fairdm/contrib/contributors/services/claiming.py` takes the profile under a lock, refuses one
  that is claimed, deactivated or gone, calls `merge_persons()` (contributions, identifiers,
  affiliations, allauth email addresses and stored permissions in one transaction), keeps the
  profile's names among the account's other names and writes the claiming log. The page joins
  through it.
- **The Community menu.** The `Community` group exists in `fairdm/menus.py`, holding People,
  Organizations and Team. The review page's entry joins it.
- **Credits a viewer may see.** `Contributor.get_visible_contributions(user)` in
  `fairdm/contrib/contributors/models.py` lists only credits on records a profile may name, so the
  review page can follow the portal's visibility rules.
- **Naming in citations and metadata.** `Contribution.in_citation` exists and leaves a person
  listed on the record while taking them out of the citation and the creator lists. It is read in
  `fairdm/core/project/transforms.py`, `fairdm/core/project/plugins.py`,
  `fairdm/core/dataset/plugins.py` and the contributors tabs. `contributor_to_datacite` in
  `fairdm/contrib/contributors/utils/transforms.py` writes the name, given and family names and the
  default identifier. Withholding a name must reach all of these: there is no single place today.
- **DOIs.** Nothing on `main` registers a DOI with a registry. Metadata reaches one only through a
  publication addon reading the portal's metadata, so withholding there covers the next submission.
- **Email.** `main` sends no email of its own outside allauth. The claimant's outcome email is the
  first, sent through Django's mail settings like allauth's.
- **What this feature reads from its dependencies.** `ProfileClaim` and `Invitation`
  (`fairdm/contrib/onboarding/models.py`) and `OrganizationRequest`
  (`fairdm/contrib/contributors/models.py`) are on `main`, built by
  https://github.com/FAIR-DM/fairdm/issues/790, https://github.com/FAIR-DM/fairdm/issues/791 and
  https://github.com/FAIR-DM/fairdm/issues/787. The claim admin decides a claim inline today, and
  `Managing.approve_request` and `decline_request` decide only the requests that go to an
  organization's managers.

### Planning notes answered

- **The prototype's review page and its `ReviewRequests` view. Adopted.** The page's three parts, the
  titled success alert for a confirmed email at an organization the profile is credited at, and the
  actions are ported. Its `is_community_manager`, its inline decisions and its overwrite of a
  withheld person's name are not.
- **No change to another repository. Adopted.** Nothing in daisy-cotton or django-mvp-forms
  changes.
- **Reuse the portal's components. Adopted.** `c-list` with `c-contributor.row`, the credit list
  component `c-onboarding.credit-list`, django-mvp's messages and cards.
- **Required fields marked, no "(optional)", crispy forms. Adopted.** The decline reason is a form
  field with help text. It is not required, so it has no asterisk.
- **An empty value shows an em dash, one card per part. Adopted.**
- **The alert with a title is kept as the prototype draws it. Adopted.** `c-alert` holding the title
  and text, as `welcome/profiles.html` draws it.
- **`is_community_manager` in the prototype. Not adopted.** `PortalRoles.is_held_by` is the one
  answer (D1).
- **`verified_emails`, `domain_email` and `orcid_of`. Replaced by what is on `main`.**
  `Affiliating.confirmed_email_at()` answers "is there a confirmed address at this organization",
  and `Identifying.orcid` answers the ORCID iD.
- **`merge_persons` does not check the discarded profile. Settled differently.** The join goes
  through `join_profile`, which checks (D10).
- **Withholding must reach every place the portal names a person. Adopted, by one change at
  the source** (D14): the name and everything that names the person are moved out of the profile
  into a record kept for the person, so every reader of the profile, today's and later ones,
  finds the placeholder. No reader needs its own check.

### What already exists

| Piece the plan needs | First place the search stopped |
|---|---|
| Deciding who may open the page | `PortalRoles.is_held_by` (`fairdm/portal_roles.py`) |
| Joining a claimed profile to an account | `join_profile` (`contributors/services/claiming.py`) |
| The claim, the invitation answer and their decision fields | `ProfileClaim` and `Invitation` (`onboarding/models.py`), no new field |
| The request to manage, its approval and decline | `OrganizationRequest` and `Managing.approve_request`, `decline_request`, extended to decide a request that goes to the community |
| Listing a profile's credits by kind | `credits_of()` and `c-onboarding.credit-list`. It lists what a visitor may open, which is what a profile page names |
| A confirmed email at an organization's domain | `Affiliating.confirmed_email_at()` |
| A claimant's ORCID iD | `Identifying.orcid` |
| Emailing | `send_mail` with templates under `onboarding/email/`, as the invitation does |
| The page's rows, avatar, cards, alert, messages | `c-list`, `c-contributor.row`, `c-contributor.avatar`, `c-card`, `c-alert`, django-mvp's messages |
| A form with a label, help text and an optional reason | Django forms with crispy, as `TakeControlForm` |
| Role check on a menu entry | `check=` on a `MenuItem` in `fairdm/menus.py` |
| Naming a withheld person nowhere | new code: `WithheldProfile` and `withhold_name`, since nothing on `main` stores a profile's details apart from the profile |
| Restoring a withheld profile | new code in the same service, used by tests and a later screen |
| Seed data for the review page | `demo/seed/organization_management.py` is the pattern; a new `review_requests.py` is new code |
