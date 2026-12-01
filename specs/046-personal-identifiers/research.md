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
