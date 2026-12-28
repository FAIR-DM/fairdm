# Changing the base views

This page is for maintainers who change the view classes in `fairdm/views/base.py`. How a portal developer uses those classes is in [Base views](../framework/reference/base-views.md), and why they are layered is in the [Views guide](../framework/guides/views.md).

## Keep the layer thin

Each of the seven classes is django-meta's `MetadataMixin` listed ahead of one django-mvp view. Add behaviour here only when every portal view should receive it. Behaviour that belongs to one page goes in that page's view.

Four classes add nothing beyond the composition:

- `FairDMTemplateView`
- `FairDMDetailView`
- `FairDMCreateView`
- `FairDMUpdateView`

`FairDMTemplateView` sets no `template_name`, so a view that names none shows django-mvp's placeholder page. `FairDMListView` and `FairDMTableView` set `paginate_by`. `FairDMDeleteView` adds only the metadata mixin to django-mvp's deletion page: django-mvp handles restricted relations and the `?back` address itself.

## Docstrings

A change to a view's attributes, hooks or context updates its class docstring in the same change. The docstring format is set out in [Code documentation](standards/code-documentation.md).

## Tests

`tests/test_views/test_base.py` holds a concrete subclass of each of the seven classes and checks that it answers, that `meta` is in the context, and that the context carries the object or form the view promises. `FairDMTableView` has a separate test for its default page size. Add a test there for each new behaviour.
