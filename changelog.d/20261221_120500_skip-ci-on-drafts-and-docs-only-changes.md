### Changed

- Pull request checks skip draft pull requests, and skip the test suite when only documentation or a release changed. Changes are recorded as files in `changelog.d/` instead of lines in `CHANGELOG.md`; run `uvx scriv create` to add one.
