### Changed

- Projects, datasets, samples and measurements now take their `contributors`, `dataset`, `local_id`, `visibility` and `created_by` fields from shared abstract models, and samples and measurements take their `location`, `location_elevation` and `location_uncertainty` fields from one. The columns do not change. What does change is below.
- The reverse lookup from a contribution to its record is now named after the record's model on every kind (`dataset`, `project`, `sample` and `measurement`). Before, only datasets had it.
- `local_id` is indexed on samples as it already was on measurements, and `visibility` is indexed on projects through the field, not a separate named index. Projects and datasets name the `created_by` reverse relation `created_projects` and `created_datasets` as before.
- The `dataset` field of a sample or a measurement is described as the dataset the record belongs to, and the help text of `local_id` and `visibility` is the same on every kind that has them. Projects, samples and measurements carry an `IDENTIFIER_TYPES` address as datasets do.
- `Project.VISIBILITY` is now `Project.VISIBILITY_CHOICES`, the name datasets already used. Change `project.VISIBILITY` in your own templates and code.
