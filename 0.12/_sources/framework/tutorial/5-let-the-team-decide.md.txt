# 5. Let the team decide

The people who may edit a sample decide on its loans.

This part adds the page where they approve or decline a request, and a **Decide** button on each card. It ends with an approved loan. It builds on the request page [written in part 4](4-let-people-ask-for-a-loan.md).

## Write the decision page

Replace everything in `loans/pages.py` with these lines, which keep `LoanRequest` and add `LoanDecision`:

```{literalinclude} ../example/loans/pages.py
:language: python
:caption: loans/pages.py
```

`LoanDecision` is a `FairDMUpdateView`, so FairDM draws its form too, with the one field it asks for, `status`. Its `url_path` has a converter, `<int:pk>`, that names the loan. `get_queryset` narrows the page to the sample's own loans, so the address of another sample's loan answers 404.

Its `check` is `can_edit`, the second rule of `access.py`, which passes only the people who may edit the sample. A page takes no rule from its tab, so a person on the team with only the view level sees the requests and is refused this page. The three levels, view, edit and manage, are the ones in the [permissions guide](../guides/permissions.md).

## Register it

Replace everything in `loans/plugins.py` with these lines, which add `LoanDecision` to the tab's pages:

```{literalinclude} ../example/loans/plugins.py
:language: python
:caption: loans/plugins.py
:lines: 2-3, 5-11, 13-24, 27-
```

`get_queryset` marks each loan with `can_decide`, from the same `can_edit` rule the page applies, because the template that draws a loan is given the loan alone.

## Offer the button

Replace everything in `loans/templates/loans/loan_list_item.html` with these lines, which add the button:

```{literalinclude} ../example/loans/templates/loans/loan_list_item.html
:language: django
:caption: loans/templates/loans/loan_list_item.html
```

The button shows only for the people who may decide, and it links to `sample:loans-loan-decision`, the name FairDM gave the page.

## Approve a loan

1. Open the Loans tab of the sample you asked for. Your card now has a **Decide** button.
2. Select it. The page is headed **Decide on a loan**, with one field, **Status**.
3. Choose **Approved** and submit.

FairDM sends you back to the Loans tab, and the badge on the card reads **Approved**.

You have built an addon from a bare folder. It installs with one line, stores its own model, adds a tab to every sample and answers who may open each page. An addon may do more than this one does, as the [addons guide](../guides/addons.md) shows, and the [plugins guide](../guides/plugins.md) shows how a tab is built.
