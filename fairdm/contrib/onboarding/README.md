# Onboarding

The app that brings a person into a portal and keeps the organisations they work for in order. It has four parts.

## The onboarding steps

The steps a person goes through to set up their profile after signing up: their name, where they work, their personal identifiers, the profiles they were credited under, a few lines about them, and a last check. `steps.py` lists the steps and what each allows, `views.py` holds their pages, and `joining.py` joins the profiles a person recognises as theirs to their account. FS-006 specifies them.

## Invitations

An invitation asks a person who was credited before they had an account to join. `invitations.py` sends it and records the answer, and the invitation page in `views.py` opens sign-up with the invited address.

## Organisation management

The pages where the people who run an organisation change its details, its members and the organisations it belongs to: `organization_views.py` and `organization_forms.py`. FS-005 specifies them.

## Community review

The page where a community manager decides what people ask the portal for, such as running an organisation nobody manages yet: `review_views.py`, `review_forms.py` and the decisions in `reviewing.py`.

The organisation search that the steps and the management pages share is `picker.py`.
