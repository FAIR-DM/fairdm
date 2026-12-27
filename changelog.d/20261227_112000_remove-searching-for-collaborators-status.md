### Removed

- The project status **Searching for collaborators** is gone, together with the notice it put at the top of a project's page. Every project that had it is now **In progress**. A project's `status` in the REST API runs from `0` to `3`, and a request that sends `4` is refused with a validation error.
