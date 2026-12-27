### Changed

- `fairdm.db.models.Model` no longer includes django-lifecycle's `LifecycleModelMixin`, which none of the core models used. A portal model that puts `@hook` methods on a FairDM base model must now list `LifecycleModelMixin` among its own bases, as `class MyModel(LifecycleModelMixin, Model)`. Without it the hooks stop running.
