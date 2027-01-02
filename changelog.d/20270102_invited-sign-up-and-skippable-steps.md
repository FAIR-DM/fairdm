### Fixed

- Signing up after accepting an invitation takes only the address the invitation went to. Another address is refused on the form, naming the invited one, where it could end in a server error and leave sign-up open for any address for the rest of the session.
- Whether an onboarding step offers Skip, and says it can be skipped, follows the step's `skippable` flag, and a step that cannot be skipped refuses a skip.
