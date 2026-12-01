# Decisions: FS-044 Set up a profile in six steps after joining

Each decision below was made while specifying, from the issue, the prototype and the code on
`main`, and is open to veto at the specification review.

## D0. The reading of the issue this specification is written from

**Ambiguity.** The issue was specified without a round of questions, so its reading was settled
here.

**Chosen.** A person who has joined is taken through the steps of setting up a profile in a
full-screen frame. This feature builds the frame, the name, about you and confirm steps, the hold
at the name step, finishing later, and the home page panel of what is left. The other three steps
(where you work, personal identifiers, "Is this you?") are filled in by their own issues (785, 786,
790). New: a person who has joined can give their name in parts, describe themselves and confirm
their profile in one guided run, and pick it up from the home page; a portal developer can replace
the new home page panel like any other.

**Why.** It is the issue's own list, the prototype's feature 2, and the build order agreed on
2026-12-01 in the prototype's hand-over.

## D1. Steps whose work is not yet delivered are not listed

**Ambiguity.** The issue says six steps, but three belong to later work and the build order puts
this feature first.

**Chosen.** The order of all six is fixed now. A step is listed and counted only once its own work
is installed, so this feature alone shows three steps.

**Why.** A placeholder step would be a screen neither the prototype nor `main` has. Listing only
delivered steps needs none, and each later piece goes in at its fixed place.

## D2. Who is held at the name step

**Ambiguity.** The prototype holds only accounts that have a setting-up record. The issue says "an
account with no name yet".

**Chosen.** A signed-in account with an empty public name, or one that has started setting up and
not saved the name step. Superusers are never held. Accounts with a name that never open the steps
are untouched.

**Why.** On `main` an email sign-up gets no name at all (allauth's form asks for none and
`Person.save` builds the name from empty parts), so the issue's reading catches exactly the
accounts that cannot be credited. `createsuperuser` makes nameless accounts too, and holding an
operator would get in the way of running the portal. The prototype exempts them as well.

## D3. Starting setting up before joining sends people there

**Ambiguity.** Sending a new account to the steps on sign-up belongs to issue 789, which depends on
this feature.

**Chosen.** Until 789 is delivered, setting up starts the first time a person opens a step or is
held at the name step.

**Why.** Keeps this feature usable on its own without taking 789's adapter work.

## D4. Confirming needs only the name

**Ambiguity.** The prototype's confirm step refuses while where you work or "Is this you?" is
neither done nor skipped.

**Chosen.** Confirming needs only the name.

**Why.** The issue says only the name is required and every other step can be skipped. A step the
person never opened is no different from one they skipped.

## D5. Confirming does not change visibility

**Chosen.** Confirming records setting up as finished and nothing else.

**Why.** The prototype's success message says the profile "is live" but its code changes nothing
about visibility. Changing visibility would be a new rule nobody agreed.

## D6. The home page panel gets its own place

**Ambiguity.** The prototype puts the panel into the dashboard's `getting_started` place and moves
that place to the side column. Issue 769 owns that place, in the wide column, for a different list.

**Chosen.** A new named place at the top of the side column, shown once at the top of the page on
a narrow screen. `getting_started` stays as FS-043 built it. FS-043's list of places is updated in
the same pull request as the build.

**Why.** Both panels then have their own place and a portal that already filled `getting_started`
is not moved.

## D7. What the panel lists

**Chosen.** The parts that make a person citable, and confirming: with this feature alone, the
name and confirming. Where you work and the ORCID iD are added by their own work. About you is not
listed. The "in review" note comes with issue 790.

**Why.** It is the prototype's task list, with each sibling's item left to the sibling.

## D8. Links stored before this feature

**Chosen.** About you shows every stored link. A link that is not `https://` is refused on saving
until changed or removed. More than three stored links are all kept, and none can be added past
the third.

**Why.** The profile edit page on `main` accepts `http://` and any number of links. Dropping a
stored link silently would lose data the person did not remove, and the issue's rule is that a
link is an `https://` address.

## D9. No menu entries for the steps

**Chosen.** The steps get no menu entry. The way back is the home page panel.

**Why.** The prototype adds none for them: its menu entries are for managing an organisation,
reviewing requests and "Your identity", which belong to issues 787, 788 and 786.

## D10. The profile edit page is not changed

**Chosen.** Its rules for links and other names stay as they are.

**Why.** Not asked for, and outside the issue. The difference between the two (one accepts
`http://`) is noted as an open risk.
