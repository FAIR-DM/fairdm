# 4. Let people ask for a loan

A tab can lead to more pages, and each is a plugin of its own.

This part adds the page where anyone signed in asks to borrow a sample. It ends with a request in the Loans tab. It builds on the tab [added in part 3](3-add-a-loans-tab.md).

## Write the request page

Create `loans/pages.py`. For now it holds the one page:

```{literalinclude} ../example/loans/pages.py
:language: python
:caption: loans/pages.py
:lines: 1-25
```

`LoanRequest` combines `Plugin` with FairDM's `FairDMCreateView`, which draws the form itself, so the page needs no template. The form asks for the `purpose` and nothing else. `form_valid` fills in the sample and the borrower from the page, so nobody can ask for a loan of another sample, or in another person's name. Its `check` is `signed_in`, the third rule of `access.py`, which lets in anyone with an account, whether or not they are on the team.

## Hang it under the tab

A page belongs to a tab through `extra_views`. Open `loans/plugins.py` and add an import below `from .models import Loan`, and an `extra_views` line under `check`:

```{literalinclude} ../example/loans/plugins_part_4.py
:language: python
:caption: loans/plugins.py
:lines: 2-3, 5-11, 13-24, 27-
```

The page takes its address from the tab's, with its own segment added: `/samples/<uuid>/loans/request/`. Its URL name is `sample:loans-loan-request`. The [Plugins guide](../guides/plugins.md#pages-under-one-tab) gives the rest of the rules for these pages.

## Ask for a sample

1. Open the Loans tab of a sample and add `request/` to the end of the address. The tab doesn't link to the page, so the address is how you reach it.
2. The page is headed **Request a loan**, with one field, **Purpose**. Write `Pollen counts for a lake record` and submit it.

FairDM sends you back to the sample's page. Open its **Loans** tab. The list holds one card. It names you, shows the purpose under your name and carries the badge **Requested**.

Anyone signed in can open that address, so a researcher from another institution can ask for a sample. They don't see the tab and can't read the list. The next part lets the team [decide on the request](5-let-the-team-decide.md).
