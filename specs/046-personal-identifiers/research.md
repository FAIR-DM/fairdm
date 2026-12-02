# Research: FS-046 Link ORCID and add other personal identifiers

Written while specifying. The full investigation is the build's.

## Assumptions checked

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

## The build's investigation

Read against `main` at `4d3c455b2`, after specifications 044 and 045 were delivered.

### What the planning notes asked, answered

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

### What already exists

| Piece the plan needs | Where the search stopped |
|---|---|
| Sign in to ORCID | An installed package: allauth's `orcid` provider and `provider_login_url` with `process="connect"` |
| Whether an ORCID application is configured | An installed package: `get_adapter().list_apps(request, provider="orcid")` |
| Unlinking and its refusals | An installed package: allauth's connections page and `validate_disconnect` |
| Email addresses and whether they are confirmed | An installed package: allauth `EmailAddress` |
| Which organizations an email shows a person works at | This repo: `Organization.domains()` and the host rule in `Affiliating.has_confirmed_email_at` (specification 045). The rule is lifted into a method both read (decision D13) |
| The frame, `StepView`, `?next=` return, `Onboarding.mark` | This repo, specification 044 |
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

### Findings that shape the plan

- `social_account_added` is sent only by `SocialLogin.connect`, which a sign-up never calls, so the
  receiver never runs on the sign-up path that already writes the iD.
- `social_account_removed` is sent by `disconnect` after the account is deleted, with the deleted
  account, so the receiver reads its `uid` to find the identifier to take off.
- An identifier held by the person already (linking the same iD again) needs no write.
- A person's confirmed-email rule: specification 045 reads only verified addresses. Your identity
  lists every address, so the organization note on an address is read per address.
- `AffiliationsStepView.next_url` returns the editing page for a person who finished setting up.
  The identifiers step does the same, so Your identity is not the only way back for them (D14).
- Migrations: none. The feature stores nothing new.
