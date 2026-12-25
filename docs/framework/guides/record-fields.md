# Record fields

A record field is a search box over projects, datasets, samples, measurements, people or organizations. It offers a person only what they may see, and accepts only what it would have offered.

This guide builds on [Plugins](plugins.md) and gives the loans addon a form for asking to borrow a sample, in which the borrower picks the dataset and then the sample. The form is a `ModelForm` of the addon's `Loan`, with the sample chosen by a record field:

```{literalinclude} ../example/loans/forms.py
:language: python
:caption: loans/forms.py
```

A search box is a way to read records. Someone who types "granite" and is shown a private dataset's name has learned that it exists, even if they can't open it. A field therefore never offers a record by name unless its user may see it, by the rule that decides [who may open a record](../../users/explanation/record-access.md), and a filter on a public list follows the same rule, because a filter is a second way to read the list ([ADR 0015](../../adr/0015-a-records-own-dataset-decides-and-a-row-never-links-past-it.md)).

## Adding one to a form

FairDM has a single and a multiple field for each kind of record, such as `DatasetChoiceField` and `ProjectMultipleChoiceField`, and they take Django's `ModelChoiceField` arguments, except the `queryset`. The field decides what it offers, so you never pass one. The [record fields reference](../reference/record-fields.md) lists every field and argument.

The field finds the person through the form's `request` attribute, as FairDM's own record forms have one, so `BorrowForm` takes the request and keeps it. A view builds the form inside the request, and the cleaned values are records:

```python
from loans.forms import BorrowForm

form = BorrowForm(request.POST, request=request)
if form.is_valid():
    loan = form.save(commit=False)
    loan.borrower = request.user
    loan.save()
```

`form.cleaned_data["dataset"]` is a `Dataset` and the loan's `sample` is the chosen sample. A form built outside any request, in a script or a test, accepts what is in the field's `queryset` and nothing by default.

## What a field offers

How much a field offers depends on what the form does with the choice, so each field takes one of three scopes:

| Scope | Offers | Use it when the form |
|---|---|---|
| `public` | Public records, to everyone | Filters a public list |
| `view` (the default) | Public records, and those the person may view | Links to a record |
| `edit` | Only the records the person may edit | Places something inside a record |

A sample can't be put in a dataset the person may only read, so a field that places a record inside another asks for `edit`. `BorrowForm` only links a loan to a sample, so it keeps the default. Take a person with the view level on **Read-only cores**, the edit level on **Our cores** and no part in **Someone else's cores**, beside the public **Lake Tana**. A `DatasetChoiceField` offers them **Lake Tana**, **Our cores** and **Read-only cores**, and `scope="edit"` offers **Our cores** alone. To a visitor it offers **Lake Tana** and, at `scope="edit"`, nothing.

Each scope has an address of its own, so a request can't ask for more than its address gives. FairDM could have read the scope from a query parameter, but then a request could ask for a wider one. A separate view for each scope turns "which records does this page offer?" into "which address does it call?", and the field fixes the answer when it is created ([ADR 0038](../../adr/0038-each-autocomplete-scope-is-its-own-view.md)). The view address is `autocomplete:dataset-view`, and a person searching "cores" there is shown **Our cores** and **Read-only cores** under "Your datasets", then **Lake Tana cores** under "Public datasets". Their own records come first, because the record someone wants is usually one they work on.

A page that lists one person's records gives its field that person as `owner`, which can't be given with a `scope`. It offers their private records to them and public records to everyone else. Create the field when the page is built, because the person belongs to the page:

```python
from fairdm.contrib.autocomplete.fields import ProjectMultipleChoiceField

projects = ProjectMultipleChoiceField(owner=person)
```

## What a field accepts

A browser can only send a key it was offered, but a form is a request like any other and a person can post any key they like. A field therefore accepts a value only when it would have offered that record to the same person, and refuses any other with the error code `invalid_choice`. A person who posts a dataset that isn't theirs to see, with a sample from it, gets `invalid_choice` on both fields, and nothing says whether either exists.

FairDM builds every field on django-tomselect ([ADR 0037](../../adr/0037-autocomplete-fields-are-built-on-django-tomselect.md)) and replaces only its validation. The library rebuilds the view without the arguments the field was given and with the query string of the page the form sits on, so a scope set when the field was made would be lost and a page's own search would narrow what is allowed. The field asks its own view instead, for the request's user.

A record can point at something its editor may not see, such as a loan of a sample in a dataset the editor has no part in. If saving the form dropped that value, the link would vanish without anyone choosing to remove it. So the field also accepts the value already stored, and shows it as "Private record", with no name. It never offers that record in a search.

:::{admonition} A form needs a request
:class: warning

A field finds its person through `form.request`, then through a request given to the field as `given_request`, then through the request django-tomselect's middleware holds for the thread. A form built where none of them exists, such as in a script, has nobody to ask, so it accepts only what is in the field's `queryset`, which is nothing by default.
:::

## Narrowing one field by another

`BorrowForm` offers a sample only from the chosen dataset, because `sample` names `dataset` as `depends_on`. In the browser the field searches only that dataset's samples and clears its choice when the dataset changes. On submit it reads the dataset from the form's own data, never from the page's address, because a value in the address is something the visitor can edit. A sample of any other dataset is refused with `invalid_choice`, and with no dataset chosen the field isn't narrowed.

`prefer` only orders. A measurement may be made on a sample of another dataset, because provenance crosses dataset boundaries, so narrowing there would forbid a valid record. A form for borrowing a sample from anywhere lists the chosen dataset's samples first, under a heading of their own, and still accepts every sample the person may view:

```{literalinclude} ../example/loans/anywhere_forms.py
:language: python
:caption: loans/anywhere_forms.py
```

`depends_on` and `prefer` take `"dataset"` or `"polymorphic_ctype"`, for samples and measurements. Any other name raises `ValueError` when the field is created, with a message such as `depends_on must be one of dataset, polymorphic_ctype, not 'name'`.

## One sample type

The sediment cores portal lends its cores and nothing else, so its form keeps the sample field to `SedimentSample`. The `type` argument offers that type only, and refuses a rock sample whose key was posted:

```{literalinclude} ../example/loans/sediment_forms.py
:language: python
:caption: loans/sediment_forms.py
```

`type` must be a subclass of the kind's model, so a field for projects or datasets, or a model of another kind, raises `ValueError` when it is created. The multiple field takes `type` in the same way.

## A dataset filter

A filter is a record field in a filter set, and a list that has one needs the same care as a form. `RecordMultipleFilter` draws the multiple field of one kind, at the `public` scope unless told otherwise, so a visitor and a signed-in researcher are offered the same records:

```{literalinclude} ../example/loans/dataset_filters.py
:language: python
:caption: loans/dataset_filters.py
```

Build the filter set with the request, as FairDM's list views do, or the field has no person to ask. Choosing several datasets keeps the loans of samples in any of them. The list filters FairDM ships use the same class, such as the project filter on the dataset list and the dataset filter on the sample list.

## Filtering by keywords

A portal filters its project list by the keywords of the vocabularies it chooses, one filter for each. The setting `FAIRDM_PROJECT` lists the address of each vocabulary, here the sediment texture vocabulary of the example portal:

```python
import fairdm

fairdm.setup()

FAIRDM_PROJECT = {
    "keywords": ["https://vocab.example.org/sediment-texture"],
}
```

The filter panel of the project list then shows a filter named `keywords_sediment-texture`, which is `keywords_` and the last part of the address, labelled with the vocabulary's own name, **Sediment texture**. It lists only the concepts that at least one project carries. Choosing two keywords in one filter keeps the projects that carry both, so each further keyword narrows the list. FairDM sets `"keywords"` to an empty list, and the list then has a single `keywords` filter over every vocabulary. The vocabulary must already be loaded, as the [fields guide](../../portal-developers/guides/fields.md#loading-the-vocabulary) shows.

## Limits on a request

The addresses serve public pages, so anyone can call them. Each view fixes what a request could use to make a search expensive or revealing: 20 results to a page whatever size is asked for, no page past the 25th, a search cut to 100 characters, and only the filters the view names. Each caller is also limited over a short window and a day, with allowances kept apart from the API's ([ADR 0039](../../adr/0039-autocomplete-addresses-are-limited-per-caller.md)), and one over a limit gets `429` and a `Retry-After` header.

People and organizations are public information in a portal, so their fields take the `public` scope only, with one address for everyone.
