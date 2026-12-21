# ADR 0049 — A person with no name is held at the name step

**Status:** accepted

## Decision

`OnboardingMiddleware` redirects to the name step a page load by a signed-in, non-superuser account
that `Onboarding.objects.is_held` reports as held. An account is held when its public name is empty,
or when it has started setting up, has not confirmed and has not saved the name step. A superuser is
never held, and an account that has a name and never opened a step is left alone. A page load is a
`GET` whose `Accept` header includes `text/html` and that carries no `HX-Request` header. The pages
that stay open are decided from the resolved route, not from a list of path prefixes.

"Has a name" means the same thing everywhere: the public name is not empty and the name step is
saved, the opposite of being held. Finish later, the steps a person may open and confirming all use
it.

## Why

- An email sign-up gets no name, because allauth's form asks for none and `Person.save` builds the
  name from empty parts. An account with no name cannot be credited on a dataset.
- `createsuperuser` makes nameless accounts too, and holding an operator would get in the way of
  running the portal.
- One rule for who is held and who may leave means Finish later never sends a person to a page that
  the hold sends straight back.
- Deciding the open pages from the resolved route keeps them in step with the URL configuration,
  where a list of prefixes drifts.

## Revisit if

Accounts are created with a name in every path, so that an empty public name can no longer happen.
The hold then covers only a person who has started setting up and left the name step.
