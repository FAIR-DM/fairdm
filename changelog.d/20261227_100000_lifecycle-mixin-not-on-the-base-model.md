### Changed

- `fairdm.db.models.Model` no longer includes django-lifecycle's `LifecycleModelMixin`, which none of the core models used. Two things follow for portal models built on it:
  - `@hook` methods stop running unless the model lists the mixin itself, as `class MyModel(LifecycleModelMixin, Model)`.
  - `save()` and `delete()` are no longer wrapped in a savepoint. If your code catches an exception from a record's `save()` or `delete()` inside a transaction (every request is one, with `ATOMIC_REQUESTS`), wrap that call in `transaction.atomic()`, or the transaction cannot run further queries. Projects and datasets keep a savepoint around `delete()`, so catching `PublishedDatasetProtect` or `PublicDatasetsProtect` works as before.
