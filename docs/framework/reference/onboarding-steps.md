# Onboarding steps

A new account goes through the steps in `fairdm.contrib.onboarding.steps.STEPS`, and everything that draws, counts or guards the flow reads that tuple. This page lists the step objects, the record that remembers where a person is, each step's view and form, the middleware that holds an account at the first step, and the picker the where-you-work step draws.

```python
from fairdm.contrib.onboarding.steps import STEPS

[step.key for step in STEPS]
# ['name', 'affiliations', 'identifiers', 'profiles', 'about', 'confirm']
```

The [accounts guide](../guides/accounts-and-profiles.md#onboarding-steps) teaches how the flow holds an account and how to add a step.

## Step

`Step` is a frozen dataclass. See {py:class}`~fairdm.contrib.onboarding.steps.Step`.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `key` | `str` | Required | The name stored in `Onboarding.done` when the step is finished |
| `label` | lazy `str` | Required | What the person reads for the step |
| `url_name` | `str` | Required | The URL name to reverse. Every step in `STEPS` must reverse |
| `required` | `bool` | `False` | The person cannot go on without finishing the step |
| `skippable` | `bool` | `True` | The person may skip the step |
| `citable` | `bool` | `False` | The step is one of the parts that make the person citable, so the home page lists it while it is left, a skipped one included |
| `task` | lazy `str` | `""` | What the home page asks of the person, when it differs from `label` |
| `why` | lazy `str` | `""` | The line under the task on the home page |

```python
from django.utils.translation import gettext_lazy as _

from fairdm.contrib.onboarding.steps import Step

Step(key="loans", label=_("Lending"), url_name="onboarding:loans")
```

## STEPS

A step's number is its position in the tuple, counting from 1. Nothing names a step by position, so a step that is not in the tuple is neither listed nor counted.

| No. | `key` | Label | Address | `url_name` | `required` | `skippable` | `citable` | `task` |
|---|---|---|---|---|---|---|---|---|
| 1 | `name` | Your name | `/welcome/name/` | `onboarding:name` | Yes | No | Yes | Tell us your name |
| 2 | `affiliations` | Where you work | `/welcome/where-you-work/` | `onboarding:affiliations` | No | No | Yes | Add where you work |
| 3 | `identifiers` | Personal identifiers | `/welcome/personal-identifiers/` | `onboarding:identifiers` | No | Yes | Yes | Link your ORCID iD |
| 4 | `profiles` | Is this you? | `/welcome/is-this-you/` | `onboarding:profiles` | No | No | No | |
| 5 | `about` | About you | `/welcome/about-you/` | `onboarding:about` | No | Yes | No | |
| 6 | `confirm` | Confirm | `/welcome/confirm/` | `onboarding:confirm` | Yes | No | No | |

The `why` lines are "Every record you're credited on cites it.", "It goes into your credits with its ROR ID." and "It identifies you on every DOI the portal publishes.", for the first three.

## URL names

All sit in the `onboarding` namespace, and the address of each step is above.

| Name | Address | View |
|---|---|---|
| `index` | `welcome/` | `StepsIndexView` |
| `later` | `welcome/later/` | `FinishLaterView` |
| `name`, `affiliations`, `identifiers`, `profiles`, `about`, `confirm` | The steps above | The step views below |
| `invitation` | `invitation/<uuid:token>/` | `InvitationView` |
| `invitation-answered` | `invitation/<uuid:token>/thanks/` | `InvitationAnsweredView` |
| `identity` | `account-center/identity/` | `IdentityView` |
| `organization-manage`, `organization-pick`, `organization-new`, `organization-take-control`, `organization-people` | `manage/organizations/…` | [Managing](managing.md#views-before-the-people-page) |
| `review-requests` | `review/requests/` | [Review requests](review-requests.md) |

```python
from django.urls import reverse

reverse("onboarding:name")  # "/welcome/name/"
```

## Onboarding

`Onboarding` holds one record per person who has started, reached as `person.onboarding`. See {py:class}`~fairdm.contrib.onboarding.models.Onboarding`.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `person` | `OneToOneField` | Required | The person |
| `started` | `DateTimeField` | Set on creation | When they started |
| `completed` | `DateTimeField` | `None` | When they confirmed. The only record of confirming |
| `route` | `CharField` | `""` | `Onboarding.Route.EMAIL` (`email`, "Email and password") or `Onboarding.Route.ORCID` (`orcid`, "ORCID"), written when they sign up |
| `done` | `JSONField` | `[]` | The keys of the steps finished or skipped |
| `skipped` | `JSONField` | `[]` | The keys of the steps skipped. A skipped step is in `done` too |
| `single_name` | `BooleanField` | `False` | The person has only one name |
| `independent` | `BooleanField` | `False` | The person works at no organization. Adding an organization clears it |

| Member | Returns |
|---|---|
| `mark(key, skipped=False)` | Records the key in `done`, and in `skipped` when skipped. Marking a skipped step again, not skipped, removes it from `skipped`. Saves |
| `has_name` | `True` when the person's public name is not empty and `name` is in `done` |
| `run_of_steps(current)` | One dictionary per step: `number`, `label`, `url_name`, `state` (`done`, `skipped`, `current` or `to_come`) and `can_open`. A step opens once it is done, skipped or reached, and every step opens once the person has a name |

```python
record = Onboarding.objects.start(ada)
record.mark("identifiers", skipped=True)
```

### OnboardingManager

| Method | Returns |
|---|---|
| `start(person)` | The person's record, created the first time |
| `is_held(user)` | `True` for a signed-in account that is not a superuser and whose public name is empty, or that has started, has not confirmed and has not saved the name step |
| `status_for(person)` | `None` when the person never started, or has confirmed with nothing left and no claim waiting. Otherwise `{"parts", "done", "total", "waiting"}` |

`parts` holds, for each citable step not yet done or skipped, then confirming, a dictionary of `label`, `why` and `url_name`. `total` is the number of citable steps plus one, `done` is `total` minus the parts, and `waiting` counts the person's pending profile claims. The `identifiers` part reads "Link your ORCID iD" for as long as `Identifying(person).orcid()` is `None`, done or skipped, comes right after the name and is dropped once an iD is linked. A person who has confirmed is not asked to confirm again, and their parts are the iD while none is linked, where they work while they have no organization and have not said they work independently, and any step they skipped. The confirming part reads "Confirm your profile" with the line "Your profile goes live when you confirm it.".

## Views

Each step is a view extending `StepView`, which requires sign-in.

### StepView

`StepView` starts the person's record and gives the frame the run of steps. See {py:class}`~fairdm.contrib.onboarding.views.StepView`.

| Attribute | Default | What it does |
|---|---|---|
| `step_key` | `None` | The step's key |
| `needs_name` | `False` | Redirects to the first step until the person has a name. A GET of a view with `shown_without_name` is let through |
| `shown_without_name` | `False` | A person with no name may look at the step, and saving it waits for the name |
| `record` | `None` | The person's `Onboarding`, set on dispatch |

| Method | Returns |
|---|---|
| `position()` | The index in `STEPS`, or `None` |
| `back_url()` | The address of the step before, keeping the way back, or `None` on the first |
| `return_value()` | `confirm` or `profile` when `?next=` holds it, otherwise `None` |
| `return_query()` | `?next=confirm` or `?next=profile`, or `""` |
| `next_url()` | The person's editing page for `?next=profile`, the confirm step for `?next=confirm`, otherwise the next step, and the confirm step after the last |

The context holds `record`, `run`, `number`, `total`, `back_url`, `return_query`, `completed`, `can_finish_later` (not confirmed and has a name) and `can_sign_out` (not confirmed and no name). `RETURN_PARAM` is `"next"` and `RETURN_VALUES` is `("confirm", "profile")`, compared with the query and never used as an address, and the form and Back both keep the query.

### StepsIndexView

`welcome/` redirects to `home` for a person who has confirmed, otherwise to the first step not in `done`, and to `home` when none is left.

### NameStepView

`welcome/name/` shows `NameForm` and the other names, and in one transaction stores `first_name`, `last_name`, `name`, `alternative_names` and `Onboarding.single_name`, then marks the step.

### AffiliationsStepView

`welcome/where-you-work/` needs a name. Its `stage` query values answer for htmx with a part of the picker alone, and its POST `action` values decide what the step does.

| `stage` (GET) | Answers with |
|---|---|
| `results` | The picker's results |
| `search` | The picker's search |
| `details` | The details of the organization picked by `org` (a portal uuid), `ror` (a ROR ID, always fetched) or `org_name` (a new organization), with `start`, `end` and `department` starting the form |

| `action` (POST) | What it does |
|---|---|
| `add` | Validates `AffiliationDetailsForm` and adds the affiliation through `Affiliating`, then answers htmx with `HX-Redirect` to the step and a message "Added %(organization)s." A refused form returns the details with what was typed. A name longer than an `Organization` name allows is refused in place with "The name is longer than %(longest)d characters." |
| `primary:<pk>`, `ended:<pk>`, `remove:<pk>` | Calls `make_primary`, `end` or `remove` of `Affiliating` on the person's own affiliation, a 404 for another's. A refusal is an error message |
| `independent` | Sets `Onboarding.independent`, marks the step and goes on |
| `continue` | Marks the step and goes on. With no affiliation and not `independent` it returns the page with status 400 and "Add where you work, or choose that you're not affiliated with an organization." |

Every ROR fetch counts against the person's search limit. A pick ROR cannot answer, or one past the limit, adds nothing and shows the picker with a request to try again. Back goes to the name step. For a person who has confirmed, the step goes on to the editing page. Each change goes through [`Affiliating`](affiliating.md).

### IdentityContext

`IdentityContext` is a mixin listed before the view class it extends. It adds `orcid` (the linked iD or `None`), `orcid_account` (the allauth account or `None`) and `orcid_available` (`False` when the portal has no ORCID application). `IdentifiersStepView`, `ConfirmStepView` and `IdentityView` use it.

### IdentifiersStepView

`welcome/personal-identifiers/` needs a name. It draws `c-onboarding.orcid-panel` and the rows of the person's other identifiers, and adds `ids` and `refused` to the context.

| POST | What it does |
|---|---|
| `action=skip` | Marks the step skipped and saves nothing |
| The rows (`ids-TOTAL_FORMS` present) | In one transaction saves them with `Identifying.save_other_identifiers` and marks the step. A refused row shows the page again with what was typed and records nothing |
| Neither | Marks the step done and saves nothing |

A saved or skipped step goes to `next_url()`, which for a person who has confirmed is the editing page. Back goes to the where-you-work step. The ORCID iD itself is kept by [`Identifying`](identifying.md).

### ProfilesStepView

`welcome/is-this-you/` may be looked at without a name, and saving needs one. It offers the profiles `candidates_for` finds, leaving out those the person already decided, as one `CardSelectMultiple` of `ProfilesForm`.

| Chosen card | Result |
|---|---|
| A strong match | `joining.join`, and the message "%(count)d profile joined to yours. Its credits are now yours." |
| A name match | `joining.ask` with the person's note, and the message "A community manager will check that profile and tell you by email." |
| A strong match that fails with `ClaimingError` | The error "%(name)s can no longer be joined to your profile." and the others continue |

Cards not chosen record nothing. The step is marked either way, and the context holds `candidates`, `joined`, `pending`, `orcid_linked`, `other_names` and `claim_docs_url`. [`join` and `ask`](profile-claiming.md#joining) record a chosen card.

### AboutStepView

`welcome/about-you/` needs a name. It shows `AboutForm` and the links, and in one transaction stores `image`, `profile` and `links` and marks the step. `action=skip` stores nothing and marks it skipped. Back goes to the Is this you? step.

### ConfirmStepView

`welcome/confirm/` may be looked at without a name, and confirming needs one. The context holds `person`, `identifiers_shown` (label and shown value of each other identifier), `organizations` (current ones, the primary first), and `IdentityContext`'s values. A POST sets `completed` once, adds the message "Your profile is live." and redirects to `home`. It changes nothing on the person.

### FinishLaterView

`welcome/later/` accepts POST only. For a person with a name it adds the message "Your profile is saved as it is. Pick up where you left off from your home page." and goes to `home`. Otherwise it adds "Tell us your name first. Everything after it can wait." and goes to the name step.

### IdentityView

`account-center/identity/` requires sign-in and sits in the Account Center under an Identity group of `AccountCenterMenu`, loaded from `menus.py`. It adds `IdentityContext`'s values and:

| Context key | What it holds |
|---|---|
| `ids`, `refused` | The identifier rows, bound on a refused post, and the reasons a save was refused |
| `has_password` | Whether the person can sign in with a password |
| `other_accounts` | The person's allauth accounts other than ORCID, each shown by its provider's name |
| `email_rows` | One dictionary per address, the primary first, with `email` and `orgs`, the person's current organizations the address is at. Each organization's `domains()` is read once per request |

A POST saves the rows with `Identifying.save_other_identifiers` for the signed-in person only, adds "Your identifiers are saved." and redirects to `#identifiers`. A refused row shows the page again. A portal that turns on another allauth provider sees it listed once a person connects it.

### InvitationView and InvitationAnsweredView

`InvitationView` and `InvitationAnsweredView` need no sign-in and send `Referrer-Policy: same-origin`. A closed invitation renders `onboarding/join/invitation_closed.html`, and an unknown token is a 404. A valid answer of `join` puts `account_verified_email` in the session and redirects to `account_signup?email=<address>`. The other two answers redirect to `invitation-answered`. [`answer`](profile-claiming.md#invitations) stores them.

```python
reverse("onboarding:invitation", kwargs={"token": invitation.token})
```

## Receivers

Defined in `fairdm.contrib.onboarding.signals`, both on allauth's `user_signed_up`.

| Receiver | What it does |
|---|---|
| `record_how_the_person_joined` | Starts the person's record and sets `route` to `orcid` when a social login signed them up, `email` otherwise |
| `record_the_answer_of_an_invitation` | For each of the person's invitations with no answer and an address they have verified, sets the answer `joined` and the time |

## Forms

All forms draw no `form` tag.

| Name | What it holds |
|---|---|
| `NameForm(person=None, single_name=False)` | `given_name` and `family_name` (150 characters each), `single_name` and `public_name` (255). The given name is required, with "Enter your given names", or "Enter your name" when `single_name` is set. The family name is required, with "Enter your family name, or tick that you have only one name", unless `single_name` is set, and is cleared then. `initial_for(person, single_name)` fills the form, leaving `public_name` empty when it is only the two names together, and `stored_name()` returns the public name given, otherwise the two names together |
| `OtherNameForm` | One other name as `given_name` and `family_name`. `joined()` returns it as stored, `""` for an empty or deleted row |
| `OtherNameFormSet` | Rows of `OtherNameForm` built on `BaseOtherNameFormSet`, with deletion and at most `MAX_OTHER_NAMES` (10). `for_names(names, **kwargs)` builds a row for each stored name, split at the last space with a single word as a family name, and `names()` returns the stored string of every kept row |
| `join_names(given, family)` | The two names with a space, leaving out an empty one |
| `AffiliationDetailsForm(new_org=False, first=False)` | `department`, `start` and `end` (partial dates not in the future, `end` not before `start` at each date's precision, with "This is before the date you started.") and `main`. `new_org` adds `type` (default `OrganizationType.OTHER`) and `city`, and `first` leaves out `main` |
| `AboutForm` | A model form on `Person` with `image` and `profile` (up to 1500 characters) |
| `LinkForm` | `url`, up to 500 characters, drawn after a fixed `https://`. A bare address is stored with `https://`, a typed `https://` is not doubled, and `http://` or anything that is not a web address is refused. A stored address shows without its leading `https://` |
| `BaseLinkFormSet` | `links()` returns the address of every kept, non-empty row |
| `link_formset_class(count)` | A links formset class allowing `max(MAX_LINKS, count)` rows, so a profile with more than three links keeps them all. `MAX_LINKS` is 3 |
| `IdentifierForm(person=None)` | `type` (ResearcherID or ISNI) and `value` (100 characters). An empty row is ignored. Refused: a type with no value, "Enter the identifier, or remove this row.", a value with no type, "Choose what kind of identifier this is.", a value not in the format, "That is not in the %(label)s format, such as %(example)s.", a value another profile holds, "Another profile in the portal already holds that %(label)s." The cleaned value is the stored one |
| `BaseIdentifierFormSet` | Refuses a second row of one type with "You have already given an identifier of this type.". `rows()` returns the `(type, value)` of every kept, non-empty row |
| `IdentifierFormSet`, `identifier_formset(person, data=None)` | At most one row per offered type, prefix `ids`. Bound to `data` when given, otherwise filled from the ResearcherID and ISNI the person holds, or one empty row |
| `ProfilesForm(candidates=())` | `profiles` (cards) and `note` (1000 characters). `candidates` maps a profile's key to its `Candidate`, `needs_review` is `True` when any card matched by name only, and `chosen()` returns the selected candidates |
| `InvitationForm` | `answer` (`InvitationForm.JOIN` `"join"`, `NOT_ME` `"not-me"` or `OBJECT` `"object"`), `objection` and `note` (1000). `OBJECT` requires an objection, "Choose why you would like not to be listed." |

Other constants are the key names `NAME_KEY`, `AFFILIATIONS_KEY`, `IDENTIFIERS_KEY`, `PROFILES_KEY`, `ABOUT_KEY` and `CONFIRM_KEY`, the formset prefixes `OTHER_NAMES_PREFIX` (`others`) and `LINKS_PREFIX` (`links`), and `CLAIM_DOCS_URL`.

```python
from fairdm.contrib.onboarding.forms import IdentifierForm

form = IdentifierForm({"type": RESEARCHER_ID, "value": "a-1234-2008"}, person=ada)
form.is_valid()
form.cleaned_data["value"]  # "A-1234-2008"
```

## OnboardingMiddleware

`OnboardingMiddleware` redirects a page load from a held account to `onboarding:name`, after starting the account's record. It belongs in `MIDDLEWARE` after `allauth.account.middleware.AccountMiddleware`. See {py:class}`~fairdm.contrib.onboarding.middleware.OnboardingMiddleware`.

A page load is a `GET` whose `Accept` header includes `text/html` and that has no `HX-Request` header, read from `request.headers` because the htmx middleware runs later. A post, an htmx request and a request that does not accept HTML are never redirected. Which addresses stay open is decided from the route the address resolves to, never from a prefix, and an address that resolves to nothing stays open.

| Class attribute | What it holds |
|---|---|
| `open_namespaces` | `mvp_compliance`, `admin`, `api` and `hijack` |
| `open_onboarding_names` | The URL names in `onboarding` that stay open: the `url_name` of every step, `index`, `later`, `invitation`, `invitation-answered` and `identity`. The organization pages and the review page are held like the rest of the portal |
| `open_url_names` | `set_language` and `javascript-catalog` |
| `open_url_name_prefixes` | `account_` and `socialaccount_` |

An address whose view comes from a module starting with `allauth.`, and one under `STATIC_URL` or `MEDIA_URL`, stays open too. A step added to `STEPS` is open without a change here, because the names are built from the tuple.

| Method | Returns |
|---|---|
| `is_page_load(request)` | `True` for a `GET` that accepts HTML and is not an htmx request |
| `is_held(request)` | `True` when the account is held and the address is not open. Starts the record when it is |
| `is_open(request)` | `True` for an address a held account may open |

`NAME_URL` is `"onboarding:name"`.

```python
MIDDLEWARE = [
    "allauth.account.middleware.AccountMiddleware",
    "fairdm.contrib.onboarding.middleware.OnboardingMiddleware",
]
```

## The organization picker

`AffiliationPicker(person, query, here)` builds what the picker on the where-you-work step lists, and `context()` returns it. `here` is the step's address with a query in it, which each row's address extends. `affiliation_results(person, query, here)` returns the same dictionary. See {py:class}`~fairdm.contrib.onboarding.picker.AffiliationPicker`.

| Key | What it holds |
|---|---|
| `query` | What was typed |
| `orcid` | The organizations on the person's ORCID record that they do not have, narrowed by the query, each with its dates and department in its address. Empty when the person has no valid iD |
| `orcid_label` | "From your ORCID record" |
| `others` | The portal's organizations the person does not have, as `(organization, address)`, narrowed by name and other names |
| `ror` | The active organizations ROR finds that the portal does not hold under their ROR ID, each marked New. Only once `ROR_MIN_CHARACTERS` (3) characters are typed |
| `ror_unavailable` | `True` when ROR could not be asked or the person reached the search limit |
| `pick_icon` | `plus` |
| `new_row` | The typed name offered as a new organization, when no listed organization carries it |

The constants are `ROR_MIN_CHARACTERS`, `ROR_ADDRESS` (`https://ror.org/{}`), and `MANAGE_PICKER` and `PARENT_PICKER`, the label, placeholder and `organizations=True` that the organization pages' searches read. `OrganizationPicker` and the organization pages are in [Managing](managing.md#organizationpicker).

```python
from fairdm.contrib.onboarding.picker import affiliation_results

affiliation_results(ada, "Geological", "/welcome/where-you-work/?x=1")["new_row"]
```
