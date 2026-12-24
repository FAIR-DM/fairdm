# Onboarding steps

This page describes the steps a person goes through to set up their profile after joining: the `Step` dataclass and the `STEPS` tuple in `fairdm.contrib.onboarding.steps`, the order the steps run in, and the record that remembers where a person is. It does not describe the screens, which are in the user guide.

## Step

`Step` is a frozen dataclass in `fairdm.contrib.onboarding.steps`. It describes one step.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `key` | `str` | None, required | The name stored in the person's record when the step is done |
| `label` | `str` or lazy string | None, required | What the person reads for the step, translated |
| `url_name` | `str` | None, required | The name of the step's URL, reversed where the step is linked |
| `required` | `bool` | `False` | The person cannot go on without finishing the step |
| `skippable` | `bool` | `True` | The person may skip the step |
| `citable` | `bool` | `False` | The step is one of the parts that make the person citable, so the dashboard lists it while it is left, which includes a citable step the person skipped |

A step's number is its position in `STEPS`, counting from 1.

## STEPS

`STEPS` is a tuple of `Step`, in the order the steps run. Nothing names a step by its position, so a step that is not in the tuple is neither listed nor counted.

The agreed order of all six steps is:

| Order | `key` | Label | Delivered by |
|---|---|---|---|
| 1 | `name` | Your name | This app |
| 2 | `affiliations` | Where you work | This app |
| 3 | `identifiers` | Personal identifiers | The identifiers feature |
| 4 | `profiles` | Is this you? | This app |
| 5 | `about` | About you | This app |
| 6 | `confirm` | Confirm your profile | This app |

`STEPS` holds all six steps, so the frame shows six steps and `confirm` is step 6. `identifiers` is citable and can be skipped. `profiles` is not citable and cannot be skipped. `identifiers` sits after `affiliations`, and `profiles` after `identifiers` and before `about`. `confirm` is required, cannot be skipped and is not citable, so the dashboard counts it once, as its own part, and never as a citable step. A portal that adds a step of its own puts its `Step` in the tuple at its place, so the steps it sits between keep their order and every later step's number moves up by one. The `url_name` of each listed step must reverse, because the run of steps links to every one of them.

## Onboarding

`fairdm.contrib.onboarding.models.Onboarding` holds one record per person who has started setting up, reached as `person.onboarding`.

| Field | What it holds |
|---|---|
| `person` | The person, one to one |
| `started` | When the person started, set when the record is created |
| `completed` | When the person confirmed, empty until then. It is the only record of confirming |
| `route` | How the person joined: `email` or `orcid`, recorded when they sign up, and empty for an account made another way |
| `done` | The keys of the steps the person finished or skipped |
| `skipped` | The keys of the steps the person skipped. A skipped step is also in `done` |
| `single_name` | The person said they have only one name |
| `independent` | The person said they work at no organization. Adding an organization or continuing with one clears it |

| Method or property | What it returns |
|---|---|
| `mark(key, skipped=False)` | Records the step in `done`, and in `skipped` when it was skipped. Marking a skipped step again, not skipped, removes it from `skipped` |
| `has_name` | True when the person's public name is not empty and the name step is in `done` |
| `run_of_steps(current)` | One dict per step in `STEPS`: `number`, `label`, `url_name`, `state` (`done`, `skipped`, `current` or `to_come`) and `can_open` |

`Onboarding.objects`, an `OnboardingManager`, adds three methods.

| Method | What it returns |
|---|---|
| `start(person)` | The person's record, created the first time |
| `is_held(user)` | True for a signed-in account that is not a superuser and whose public name is empty, or that has started, has not confirmed and has not saved the name step |
| `status_for(person)` | None when the person never started, or has confirmed with nothing left and no claim waiting. Otherwise a dict of `parts` (each citable step not yet done or skipped, then confirming, each with a `label`, a `why` and a `url_name`), `done`, `total` and `waiting`. A person who has confirmed is not asked to confirm again: their parts are the ORCID iD while none is linked, where they work while they have no organization and have not said they work independently, and any step they skipped. The `identifiers` step is listed as "Link your ORCID iD" for as long as the person has no linked ORCID iD (`Identifying(person).orcid()` is None), whether the step was done or skipped, and is not listed once an iD is linked |

## Views and forms

Each step is a view that extends `StepView`, and the addresses sit under `/welcome/`.

| Name | What it is |
|---|---|
| `StepView` | The base of every step. It needs a signed-in person, starts their record and gives the frame the run of steps, the step's number, the address of Back, the query the form posts to and the address the step goes on to. `next_url()` is the person's editing page when the step was opened with `?next=profile`, the confirm step when it was opened with `?next=confirm`, otherwise the next step in `STEPS`, and the confirm step after the last |
| `StepsIndexView` | `/welcome/`. Goes to the dashboard for a person who has confirmed, otherwise to the first step not done, which is the confirm step once every other step is done |
| `NameStepView` | `/welcome/name/`. Shows `NameForm` and the other names, and stores them on the person |
| `AffiliationsStepView` | `/welcome/where-you-work/`. Opens only for a person with a name. A GET draws the organization picker. `stage=results`, `stage=search` and `stage=details` return the picker's parts alone for htmx, the last for the organization picked by `org` (a portal organization's ID), `ror` (a ROR ID, always fetched from ROR) or `org_name` (a new organization), with `start`, `end` and `department` starting the form. A POST with `action=add` validates `AffiliationDetailsForm` and makes the affiliation through `Affiliating`, then sends htmx back to the step. A refused form is returned with what was entered. Each ROR fetch counts against the person's search limit. A ROR pick ROR cannot answer, or one past the limit, adds nothing and shows the picker with a request to try again. A new organization's name longer than an `Organization` name allows is refused in place. A POST with `action=continue` records the step and goes on, and `action=independent` records that the person works at no organization (`Onboarding.independent`) and goes on. A POST with `action=primary`, `ended` or `remove` changes one listed affiliation through `Affiliating`. Continue with neither an affiliation nor `independent` returns the page with status 400. For a person who has confirmed, the step goes on to the editing page. Back goes to the name step. The service is described in [Affiliating](affiliating.md) |
| `IdentityContext` | A mixin for a step's view, listed before the view class it extends. It adds `orcid` (the person's linked ORCID iD, or None), `orcid_account` (the allauth account behind it, or None) and `orcid_available` (False when the portal has no ORCID application, as nobody can then sign in to ORCID) to the context |
| `IdentifiersStepView` | `/welcome/personal-identifiers/`. Opens only for a person with a name. A GET draws the `c-onboarding.orcid-panel` component: the linked iD as a link to orcid.org, or the reason to link one and a POST form that starts allauth's connect flow for ORCID and returns to the step, or a line saying ORCID cannot be linked when the portal has no ORCID application. The page also draws the rows of the person's other identifiers, and adds `ids` (the rows, bound on a refused post) and `refused` (the reasons a save was refused) to the context. A POST with `action=skip` records the step as skipped and saves nothing. A POST with the rows (`ids-TOTAL_FORMS` present) saves them through `Identifying.save_other_identifiers` for the signed-in person and records the step as done in one transaction; when a row is refused it shows the page again with what was typed and records nothing. A POST without the rows records the step as done and saves nothing. A saved or skipped step goes on to `next_url()`, which for a person who has confirmed is the editing page. Back goes to the where you work step |
| `ProfilesStepView` | `/welcome/is-this-you/`. A person with no name may look at it, but saving it sends them to the name step. It lists the profiles `candidates_for` finds as one `CardSelectMultiple` of `ProfilesForm`, each card the contributor row with badges for how it matched (the same ORCID iD, a confirmed email, the same name). Choosing a card matched by ORCID iD or a confirmed email joins that profile to the account at once with `join_profile`, and says so in a message. Choosing a card matched only by name stores a `ProfileClaim` with the person's comment, for a community manager to decide, and says so. A profile that can no longer be joined gives an error message and the others continue. Profiles that are not chosen record nothing. A community manager decides a name claim on the "Requests to review" page (see [Review requests](review-requests.md)), with the buttons "Join the profiles" and "Decline". The administration lists claims and offers no way to decide one. A person with no match sees the step say so and continues |
| `InvitationView`, `InvitationAnsweredView` | `/invitation/<token>/` and `/invitation/<token>/thanks/`. Open to anyone with the link and no sign-in. The page lists what the person is credited on and takes one of three answers. See [Profile claiming](profile-claiming.md) |
| `AboutStepView` | `/welcome/about-you/`. Shows `AboutForm` and the links, and stores the image, the biography and the links on the person. It sends a person who has no name to the name step. A POST with `action=skip` stores nothing, records the step as skipped and goes on. Back goes to the personal identifiers step |
| `ConfirmStepView` | `/welcome/confirm/`. A person with no name may look at it, but confirming sends them to the name step. Shows the public name, the other names, the person's current organizations (the primary one marked when there is more than one, `organizations` in the context, and a line for `independent`), the ORCID iD as a link to orcid.org or "Not linked" with a link to the identifiers step, the biography and the links, an em dash for each empty value, and a link to change each part. It sends a person who has no name to the name step. A POST records `completed` once, adds a success message and goes to the dashboard. It changes nothing on the person. Back goes to the about step |
| `IdentityView` | `/account-center/identity/` (name `onboarding:identity`), in the Account Center and not among the steps. It needs a signed-in person, and a visitor is sent to sign in. It adds `IdentityContext`'s values and `ids` (the identifier rows, bound on a refused post), `refused` (the reasons a save was refused), `has_password` (whether the person can sign in with a password), `other_accounts` (the person's allauth accounts other than ORCID) and `email_rows` (the person's email addresses, the primary one first, each a dict with the `email` row and `orgs`, the person's current organizations the address is at). Each organization's `domains()` is read once per request, whatever the number of addresses. A POST saves the rows through `Identifying.save_other_identifiers` for the signed-in person only, adds a success message and redirects to the rows; a refused row shows the page again with what was typed. The entry is in `menus.py`, which `FairDMOnboardingConfig.ready()` loads, under an Identity group of `mvp.menus.AccountCenterMenu` |
| `FinishLaterView` | `/welcome/later/`, POST only. Goes home with a message for a person who has a name, otherwise back to the name step |
| `NameForm` | A given name, a family name, a checkbox for having one name only, and the public name |
| `OtherNameForm` | One other name as a given name and a family name |
| `OtherNameFormSet` | The rows of `OtherNameForm`, built on `BaseOtherNameFormSet`, which fills the rows from the stored other names and joins each pair back into the stored string. It allows ten rows and refuses a post of more |
| `join_names(given, family)` | The two names with a space between, leaving out an empty one. It gives the stored public name and each stored other name |
| `AffiliationDetailsForm` | The details of one place the person works: department, Since and Until (partial dates that may not be in the future, Until not before Since at each date's precision) and whether it is the primary organization, which is left out for a person with no current affiliation. An organization added by name also asks its type and city |
| `AboutForm` | A model form on `Person` with the profile image and the biography (up to 1500 characters) |
| `LinkForm` | One link, as a web address typed after a fixed `https://`. A bare address is stored with `https://` in front, a typed `https://` is not doubled, and `http://` or anything that is not a web address is refused on the link. A stored address shows without its leading `https://`, and a stored `http://` address shows in full and is refused until it is changed |
| `BaseLinkFormSet` | The rows of `LinkForm`. `links()` returns the address of every row that is kept and not empty |
| `link_formset_class(count)` | The links formset class for a person with `count` links stored. It allows `max(3, count)` rows and refuses a posted row beyond that, so a profile with more than three links keeps all of them and no row can be added past the third |
| `IdentifierForm` | One row of another identifier: a type, ResearcherID or ISNI, and a value. A row with neither is ignored. It refuses a type with no value, a value with no type, a value not in the type's format, and a value any other contributor or organization holds, an ISNI whichever way it is written. A cleaned value is the normalised one |
| `BaseIdentifierFormSet` | The rows of `IdentifierForm`. It refuses a second row of a type already given, and `rows()` returns the type and value of every kept, non-empty row |
| `IdentifierFormSet` | The formset class, with at most one row per offered type |
| `identifier_formset(person, data=None)` | The person's formset: bound to `data` when given, otherwise filled from the ResearcherID and ISNI the person holds, or one empty row when there are none |
| `MAX_LINKS` | The number of link rows offered, 3 |
| `RETURN_PARAM` | The query parameter that sends a person back to where they came from, `next` |
| `RETURN_VALUES` | The values of `RETURN_PARAM` that are followed: `confirm`, the confirm step, and `profile`, the person's editing page. Each is compared with the query and never used as an address, so any other value, including an address, is ignored. The step's form posts to the same query, and so does Back, so the way back survives a refused form and Skip |
| `CONFIRM_KEY` | The key of the confirm step, `confirm` |

`IdentityContext` is also on `ConfirmStepView`, which reads `orcid` for its ORCID row.

`StepView.return_value()` returns `confirm` or `profile` when the step was opened from there, else None, and `StepView.return_query()` returns the query string the form posts to, empty when there is none.

## OnboardingMiddleware

`fairdm.contrib.onboarding.middleware.OnboardingMiddleware` keeps a held account at the name step. It sits in `MIDDLEWARE` after `allauth.account.middleware.AccountMiddleware`, so authentication, messages and allauth's account middleware have run.

It redirects to `onboarding:name` a request that is a page load, from an account for which `Onboarding.objects.is_held` is true, and it starts the account's record first. A page load is a `GET` whose `Accept` header includes `text/html` and that carries no `HX-Request` header. The headers are read from `request.headers`, because the htmx middleware runs later. A post, an htmx request and a request that does not accept HTML are never redirected.

The exceptions are decided from the route the address resolves to, never from a list of address prefixes. An address that resolves to nothing is not redirected.

| Class attribute | What it holds |
|---|---|
| `open_namespaces` | The URL namespaces that stay open: `mvp_compliance` (the legal pages), `admin`, `api` and `hijack` (so a hijacked account can be released) |
| `open_onboarding_names` | The URL names in the `onboarding` namespace that stay open: the steps, `index`, `later`, `invitation`, `invitation-answered` and `identity`. The organization pages and the review page are held like the rest of the portal |
| `open_url_names` | The URL names that stay open: `set_language` and `javascript-catalog` |
| `open_url_name_prefixes` | The prefixes of URL names that stay open: `account_` and `socialaccount_`, which are allauth's pages under the account center, such as signing out and confirming an email address |

An address whose view comes from allauth (a module name starting with `allauth.`) stays open too, which covers the ORCID login and the two-factor pages, whose URL names carry no prefix. So does an address under `STATIC_URL` or `MEDIA_URL`.

| Method | What it does |
|---|---|
| `is_page_load(request)` | True for a `GET` that accepts HTML and is not an htmx request |
| `is_held(request)` | True when the account is held and the address is not an exception. Starts the record when it is |
| `is_open(request)` | True for an address a held account may open |

`NAME_URL` is the URL name the middleware redirects to, `onboarding:name`.

## The organization picker

`fairdm.contrib.onboarding.picker` builds what the picker on the "Where you work" step lists. `affiliation_results(person, query, here)` returns the context of the Contributors tab's `affiliation_results.html` component for one person and one search. `here` is the step's address with a query in it, which each row's address extends.

`AffiliationPicker(person, query, here)` is the class behind it, and `context()` returns the same dictionary.

| Key | What it holds |
|---|---|
| `query` | What was typed |
| `orcid` | The organizations on the person's ORCID record that they do not have, narrowed by the query, each with its dates and department in its address. An entry with no ROR ID leads to the portal organization of that name when there is one, and is added by name otherwise. Empty when the person has no valid ORCID iD |
| `orcid_label` | The heading of the ORCID group |
| `others` | The portal's organizations the person does not have, as `(organization, address)`, narrowed by name and other names |
| `ror` | The active organizations ROR finds that the portal does not hold under their ROR ID, each marked New. Only when three or more characters were typed |
| `ror_unavailable` | True when ROR could not be asked, or the person reached the search limit. The results show a line saying so, and the rest of the context is still there |
| `pick_icon` | The icon at the end of each row, `plus` |
| `new_row` | The typed name offered as a new organization, when no listed organization carries it |

`pick.html` takes an optional `icon`, and `affiliation_results.html` takes the optional `orcid_label`, `pick_icon`, `ror` and `ror_unavailable`. The Contributors tab passes none of them and draws as before.

## Other sign-in providers on Your identity

The Ways to sign in card lists the person's password and then every allauth `SocialAccount` of theirs that is not the ORCID one (`other_accounts`), each by the provider's `name`. Nothing in the portal names a provider: a portal that turns on another allauth provider, such as GitHub or an institution's sign-in, in `INSTALLED_APPS` and with a social application, sees it listed once a person connects it. Its row links to allauth's connections page, where the account is connected and removed. A provider that is on but not connected does not appear on the card.
