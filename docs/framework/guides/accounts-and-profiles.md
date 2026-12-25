# Accounts and profiles

A person's account and their profile are one record, and FairDM moves it between four states with services you can call and hook into. Onboarding, ORCID, claiming, review and the agreement check are each a place where that record changes hands, so each is a place to extend it.

A person can be named on a record long before they have an account, as a [ghost](contributors-and-credit.md#ghost-people) made by crediting or an import. This guide shows how that profile becomes theirs, and builds on the loans addon of the [plugins guide](plugins.md), whose borrowers are people. [Profile claims](../../users/explanation/profile-claims.md) tells the same story from the person's side.

```pycon
>>> from fairdm.contrib.contributors.models import Person
>>> ghost = Person.objects.create_unclaimed(first_name="Jane", last_name="Doe")
>>> ghost.account_state.value
'ghost'
```

## Four account states

`Person.account_state` is derived, never stored, from `is_active`, `is_claimed` and `email`. The first that fits wins: `inactive` for a deactivated person, `claimed` once the owner has taken the profile over, `invited` for an unclaimed person who has an email address, and `ghost` for the rest. `PersonQuerySet` has a filter for each, such as `Person.objects.ghost()`. A person who can sign in is one whose account is active and claimed or signed in to, which `can_sign_in()` says.

## Onboarding steps

A new account goes through six steps that set up its profile, under `/welcome/`. They are the `Step` objects of the `STEPS` tuple, and every part of the flow reads that tuple:

```pycon
>>> from fairdm.contrib.onboarding.steps import STEPS
>>> [step.key for step in STEPS]
['name', 'affiliations', 'identifiers', 'profiles', 'about', 'confirm']
```

| Step | Address | Required | Skippable |
|---|---|---|---|
| `name` | `/welcome/name/` | Yes | No |
| `affiliations` | `/welcome/where-you-work/` | No | No |
| `identifiers` | `/welcome/personal-identifiers/` | No | Yes |
| `profiles` | `/welcome/is-this-you/` | No | No |
| `about` | `/welcome/about-you/` | No | Yes |
| `confirm` | `/welcome/confirm/` | Yes | No |

An `Onboarding` record for each person remembers the keys of the steps they finished or skipped, and `mark(key, skipped=False)` adds one. `OnboardingMiddleware` holds an account until it has a public name. From then on every page load goes to `/welcome/name/`, except the steps, allauth's pages, the legal pages, the admin, the API and static files. It decides that from the route the address resolves to rather than from a list of prefixes, and builds the list of open step names from `STEPS`, so a step added to the tuple needs no change to the middleware. `STEPS` is a tuple in code and not a setting. To add a step to FairDM, write a view that extends `StepView`, give it an address in the `onboarding` namespace and put its `Step` in the tuple. Its `url_name` must reverse, because the run of steps links to every one.

## ORCID identity

An ORCID iD proves who someone is only when they signed in to ORCID, so FairDM counts it only then. `Identifying(person).orcid()` returns the iD when the person has an allauth ORCID account and their profile holds an ORCID identifier equal to the account's `uid`, and `None` for either alone. Linking and unlinking an account keep the profile in step through two receivers on allauth's `social_account_added` and `social_account_removed`:

```pycon
>>> from allauth.socialaccount.models import SocialAccount
>>> from fairdm.contrib.contributors.services.identifying import Identifying
>>> account = SocialAccount.objects.create(
...     user=person, provider="orcid", uid="0000-0002-1825-0097"
... )
>>> Identifying(person).link_orcid(account)
>>> Identifying(person).orcid()
'0000-0002-1825-0097'
```

The identifiers a person types are the ones a sign-in can't prove, a ResearcherID or an ISNI. `Identifying.normalise` upper-cases a value, strips its spaces and returns it only when it matches the type's pattern, so `a-1234-2008` is stored as `A-1234-2008` and an ISNI without its spaces. `Identifying.holder_of` finds the identifier, on any profile, that already holds a value, and `save_other_identifiers` refuses a value that another profile holds. Importing people from a list of ORCID iDs is a [how-to of its own](../how-to/import-people-from-orcid.md), and so is [syncing a profile without Celery](../how-to/sync-a-profile-from-orcid-or-ror-without-celery.md).

## Claiming and merging

A profile is claimed by three routes, and each has a service:

- **`claim_via_orcid`** claims the unclaimed profile that holds the iD a person just signed in with. `SocialAccountAdapter.pre_social_login` calls it. A claimed profile is left alone, because an identifier row written by an import doesn't prove identity.
- **`claim_via_email`** claims an unclaimed person when their address is confirmed, and only when `ACCOUNT_EMAIL_VERIFICATION` is `"mandatory"`.
- **`join_profile`** joins an unclaimed profile to an account that is already signed in, and is what the "Is this you?" step calls.

`join_profile` keeps the account and deletes the profile, so everything the profile held has to move. `merge_persons` does the moving: credits, identifiers, affiliations, email addresses and sign-ins. Where both people are credited on one record the kept credit takes the higher level and the roles of both. A refusal is a `ClaimingError`, whose message is safe to show:

```python
from fairdm.contrib.contributors.exceptions import ClaimingError
from fairdm.contrib.contributors.models import ClaimMethod
from fairdm.contrib.contributors.services.claiming import join_profile

try:
    join_profile(account, profile, ClaimMethod.EMAIL)
except ClaimingError as refused:
    message = str(refused)
```

When `profile` is already claimed, `message` is "This profile has already been claimed." and the refusal is logged.

Every outcome, failures included, is written to `ClaimingAuditLog`. `candidates_for(person)` finds the profiles that may be theirs. A `Candidate` is `strong` when the ORCID iD or a confirmed address matched, and then the step joins it at once. A match by name alone is only recorded, with `ask`, as a `ProfileClaim` for a community manager.

```{admonition} A merge deletes the profile and what points at it
:class: warning

`merge_persons` moves FairDM's own models and then deletes the profile. A model of yours with a foreign key to `Person` is deleted with it when the key is `CASCADE`. The loans addon would lose every loan of a ghost borrower the day the ghost was claimed.
```

Hook in where the data is still there. `merge_persons` writes its log entry before it deletes the profile, in the same transaction, and names both people in the entry's `details`. A receiver on the log moves the loans first:

```{literalinclude} ../example/loans/merging.py
:language: python
:caption: loans/merging.py
```

Connect it from the addon's `ready()` by importing the module. To act on a claim by sign-in instead, connect `post_save` on `Person` and read `update_fields`. Both `claim_via_orcid` and `claim_via_email` save only `is_claimed` and `is_active`, while `join_profile` and `merge_persons` never save `is_claimed`, so the receiver doesn't hear a join. A claim of your own that no service wrote is recorded with `log_claiming_event` and `ClaimMethod.ADMIN_MANUAL`, a method nothing in FairDM uses.

## The review page

A match by name, a request to manage an organization nobody manages, and an answer to an invitation of "it isn't me" wait for a community manager. They are listed at `/review/requests/`, named `onboarding:review-requests`, which opens only for someone who holds the Community Manager portal role: a visitor is sent to sign in and everyone else, a superuser in no group included, gets 403.

`Reviewing(by)` carries the decisions, and the page is a thin layer over it. Each decision locks the row, reads its status again inside the lock and refuses a second decision, so two managers deciding at once get one answer:

```python
from fairdm.contrib.onboarding.models import ProfileClaim
from fairdm.contrib.onboarding.reviewing import Reviewing, ReviewRefused

[claim] = ProfileClaim.objects.waiting()
try:
    Reviewing(manager).approve_claim(claim)
except ReviewRefused as refused:
    message = str(refused)
```

Approving joins the claimed profile to the claimant's account with `join_profile` and emails the claimant afterwards. A decision that is made twice refuses with "That claim is already decided.", and a manager can't decide their own claim. The admin lists claims and invitations but offers no action, so the page is the one place they are decided.

## The profile form

A person, an organization's owner and a community manager edit a profile on one page, the `Update` plugin of the contributor overview. The form it shows comes from `FAIRDM_PROFILE_FORMS`, which names a dotted path for `person` and for `organization`. A kind left out keeps FairDM's form. The sediment cores portal drops the languages field from its people:

```{literalinclude} ../example/loans/profile.py
:language: python
:caption: loans/profile.py
```

```python
FAIRDM_PROFILE_FORMS = {"person": "loans.profile.PersonProfileForm"}
```

A field left out of `Meta.fields` is removed from the form. A `sections` tuple groups fields under headings, and a field no section names is drawn after the last one. The page supplies the `<form>` tag and the buttons, so the form carries neither. Who may open the page is the contributor's own `is_editable_by`: the person themselves, or a community manager while nobody can sign in to the profile. The shipped forms and `LinesField` are in the [profile forms reference](../reference/profile-forms.md).

## Legal documents

FairDM installs django-mvp-compliance, whose `AgreementMiddleware` holds a signed-in person at `/legal/agree/` until they have accepted every enforced document that is published. A visitor is never held, and FairDM ships no documents, so the check asks nobody until a portal publishes one. The pages that stay reachable are the agree page, the legal pages, sign-out and static files, plus any address beneath an entry of `MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS`. FairDM sets it to `["/hijack/"]`, so an addon with a public page of its own extends the list in its setup module instead of replacing it:

```python
MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS = [
    *MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS,
    "/loan-policy/",
]
```

`MVP_COMPLIANCE_AGREEMENT_EXEMPT_USERS` lists usernames to let through, and an account that holds the `mvp_compliance.skip_agreement` permission is let through too. A list setting given as a string is reported by `manage.py check` as `mvp_compliance.E003`, and an interval that isn't a number as `mvp_compliance.E004`. The [legal documents reference](../reference/legal-documents.md) lists the pages and permissions.
