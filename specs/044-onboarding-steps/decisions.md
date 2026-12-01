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

**ADR:** none — a reading of the issue for this feature, nothing downstream inherits it

## D1. Steps whose work is not yet delivered are not listed

**Ambiguity.** The issue says six steps, but three belong to later work and the build order puts
this feature first.

**Chosen.** The order of all six is fixed now. A step is listed and counted only once its own work
is installed, so this feature alone shows three steps.

**Why.** A placeholder step would be a screen neither the prototype nor `main` has. Listing only
delivered steps needs none, and each later piece goes in at its fixed place.

**ADR:** none — follows from the tuple of steps recorded in the ADR on that tuple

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

**ADR:** docs/adr/0049-a-person-with-no-name-is-held-at-the-name-step.md

## D3. Starting setting up before joining sends people there

**Ambiguity.** Sending a new account to the steps on sign-up belongs to issue 789, which depends on
this feature.

**Chosen.** Until 789 is delivered, setting up starts the first time a person opens a step or is
held at the name step.

**Why.** Keeps this feature usable on its own without taking 789's adapter work.

**ADR:** none — local to this feature's start of setting up

## D4. Confirming needs only the name

**Ambiguity.** The prototype's confirm step refuses while where you work or "Is this you?" is
neither done nor skipped.

**Chosen.** Confirming needs only the name.

**Why.** The issue says only the name is required and every other step can be skipped. A step the
person never opened is no different from one they skipped.

**ADR:** none — local to this feature's confirm step

## D5. Confirming does not change visibility

**Chosen.** Confirming records setting up as finished and nothing else.

**Why.** The prototype's success message says the profile "is live" but its code changes nothing
about visibility. Changing visibility would be a new rule nobody agreed.

**ADR:** none — a statement that nothing changes, so there is nothing to inherit

## D6. The home page panel gets its own place

**Ambiguity.** The prototype puts the panel into the dashboard's `getting_started` place and moves
that place to the side column. Issue 769 owns that place, in the wide column, for a different list.

**Chosen.** A new named place at the top of the side column, shown once at the top of the page on
a narrow screen. `getting_started` stays as FS-043 built it. FS-043's list of places is updated in
the same pull request as the build.

**Why.** Both panels then have their own place and a portal that already filled `getting_started`
is not moved.

**ADR:** none — superseded in detail by the place's ADR, the panel is local to the dashboard page

## D7. What the panel lists

**Chosen.** The parts that make a person citable, and confirming: with this feature alone, the
name and confirming. Where you work and the ORCID iD are added by their own work. About you is not
listed. The "in review" note comes with issue 790.

**Why.** It is the prototype's task list, with each sibling's item left to the sibling.

**ADR:** none — what one panel lists is local to the feature

## D8. Links stored before this feature

**Chosen.** About you shows every stored link. A link that is not `https://` is refused on saving
until changed or removed. More than three stored links are all kept, and none can be added past
the third.

**Why.** The profile edit page on `main` accepts `http://` and any number of links. Dropping a
stored link silently would lose data the person did not remove, and the issue's rule is that a
link is an `https://` address.

**ADR:** none — local to how stored links are shown on one step

## D9. No menu entries for the steps

**Chosen.** The steps get no menu entry. The way back is the home page panel.

**Why.** The prototype adds none for them: its menu entries are for managing an organisation,
reviewing requests and "Your identity", which belong to issues 787, 788 and 786.

**ADR:** none — a choice not to add something

## D10. The profile edit page is not changed

**Chosen.** Its rules for links and other names stay as they are.

**Why.** Not asked for, and outside the issue. The difference between the two (one accepts
`http://`) is noted as an open risk.

**ADR:** none — a choice not to change a page

## D11. The steps this feature delivers are a tuple, in the agreed order

**Ambiguity.** The run of steps lists all six in a fixed order, but three steps belong to other
work and must not be listed until they are delivered.

**Chosen.** `STEPS` is a tuple of the three steps this feature delivers (your name, about you,
confirm). The developer reference states the agreed order of all six. The feature that delivers
each of the others adds its step to the tuple at its place in that order.

**Why.** Nothing then names a step by position, and a missing step needs no placeholder. A
registration mechanism for three entries, with no second user of it in main yet, would be more
machinery than a tuple the next feature edits.

**ADR:** docs/adr/0050-the-steps-of-setting-up-are-a-tuple.md

## D12. The record keeps only what this feature needs

**Chosen.** `Onboarding` holds the person, when setting up started and was confirmed, the steps
done, the steps skipped and whether the person has only one name. The prototype's route, "no
organisation" and "finish later" fields are left out.

**Why.** The route is recorded by the sign-up work (issue 789), "no organisation" belongs to the
organisations step (issue 785), and finishing later is a redirect that changes nothing about the
person's progress.

**ADR:** none — the record's fields are a model detail of this feature

## D13. The panel's place is a direct child of the dashboard's body

**Ambiguity.** The panel must be drawn once, first on a narrow screen and at the top of the side
column on a wide one, and a place with nothing in it must draw no wrapper. A block inside the side
column is below the whole main column on a narrow screen. A block that draws a wrapper breaks the
dashboard's rule for empty places.

**Chosen.** `dashboard.setting_up` is a block directly in the dashboard's body, before the two
columns. The page's grid puts any such element above the columns on a narrow screen and in the
first row of the side column from `lg` up, and changes the grid only when one exists. A portal
that fills the place puts one element there. The place is documented as first in page order, with
its position at each width.

**Why.** One copy of the panel, no wrapper, and a portal that replaces or empties the place
removes it at every width because there is only one.

**ADR:** docs/adr/0051-the-setting-up-place-holds-one-element.md

## D14. Confirming sets one timestamp

**Chosen.** Confirming sets `completed` and nothing else. The confirm step is not recorded as
"done" separately, and what is left on the home page reads `completed`.

**Why.** There is one fact, when the person confirmed. A second flag for the same fact can drift.

**ADR:** none — a field of one model

## D15. A step returns to confirm by a fixed value

**Chosen.** "Change" opens the step with `?next=confirm`. Any other value is ignored. The step
saves and goes to the confirm step instead of the next step.

**Why.** An open redirect is not wanted and the only place a person can come back to is the
confirm step.

**ADR:** none — local to the steps' own return address

## D16. The message on confirming says setting up is finished

**Chosen.** The success message says that setting up is finished. It does not say the profile is
"live".

**Why.** Confirming changes nothing about who can see the profile (D5), and a message that said
otherwise would be wrong.

**ADR:** none — wording of one message

## D17. "Has a name" means the name step is saved

**Ambiguity.** The hold keeps an account at the name step when its public name is empty, and also
when it has started setting up and not saved the name step, even if a public name is stored. Finish
later, Sign out, which steps open and confirming all say "once the person has a name".

**Chosen.** "Has a name" means the public name is not empty and the name step is saved: the
opposite of being held. A named account that opens the steps by their address is held and offered
Sign out until it saves the name step, which opens filled and needs one Continue. Finish later and
every later step are offered once it has.

**Why.** One rule for who is held and who may leave, so Finish later never sends a person to a
page the hold sends straight back. The consequence, that a state-changing record is made on a GET
of a step address, follows from the approved clarification that opening the steps starts setting
up. It is recorded here for veto.

**ADR:** docs/adr/0049-a-person-with-no-name-is-held-at-the-name-step.md

## D18. Group 2's tests are updated where the about step changes what they assert

**Decision.** Two tests written for the name step alone now describe two steps. After saving the
name the person goes to the about step, not the home page, and the run has two steps, so the
name step's number is 1 of 2 and one step after it cannot open without a name. The home page is
still where the last step goes.

**Why.** The name step was the last step when those tests were written. Adding the about step to
`STEPS` changes the answer, not the rule.

**Revisit if.** A step is added between the name and the about step.

**ADR:** none — a test update that follows from adding a step

## D19. Group 2 and 3's tests are updated where the confirm step changes what they assert

**Decision.** The about step goes on to the confirm step, not the home page, and the run holds
three steps, so the name step is 1 of 3, the about step is 2 of 3, and without a name two steps
after the name step cannot open. Four tests written for a two-step run and updated: the two that
asserted the home page after saving or skipping the about step, the step numbers, and the
openable steps of the run.

**Why.** The confirm step is now in `STEPS`, so it is the step after the last one. The rule did
not change, the answer to it did.

**Revisit if.** A step is added after the confirm step.

**ADR:** none — a test update that follows from adding a step

## D20. The setting-up entry is in the dashboard context only while something is left

**Decision.** `dash["setting_up"]` is added to the dashboard context only when `get_setting_up`
returns something. `get_setting_up` itself returns `None` for a visitor, a person who never
started and one who confirmed. The template reads `dash.setting_up`, so a missing key and `None`
behave the same.

**Why.** An existing test asserts the exact set of keys of `dash`, and a key that is always there
would have changed it.

**Revisit if.** A portal template needs to tell a missing key from `None`.

**ADR:** none — local to the dashboard's context for this panel

## D21. The page fixture of the dashboard places tests moves to module level

**Decision.** `portal_page`, the fixture that makes the home view draw the test-only template,
moves out of `TestDashboardPlaces` to the module, so the new class that fills the setting-up place
can use it. No assertion of an existing test changes.

**Why.** Two classes need the same fixture and a copy would drift.

**ADR:** none — a test layout change

## D22. The links list opens with one empty row, and the name step draws the public name last

**Decision.** The links formset is built with `extra=1`, so the about step opens with one empty
row after the stored links, as the prototype's does. `max_num` stays the larger of three and the
number stored and `validate_max` stays on, so the extra row is only offered while the total stays
within the most rows. On the name step the public name is drawn by a second crispy helper
(`public_name_helper`, with no form tag and no second form token) after the explanation and the
live preview, so the order is the prototype's. The two tests that counted the rows of an
untouched links list now expect the one empty row.

**Why.** A person sees an address field ready to fill instead of having to find "Add a link"
first, and the screens read as the prototype's. A saved empty row stores nothing, because a row
with no address is dropped when the links are collected.

**Revisit if.** An empty row is found to count towards the maximum when a person has three
stored links.

**ADR:** none — local to the about and name steps

The link rows are drawn by the formset row, which draws each field through `as_crispy_field`.
That filter reads the helper's `field_template` and not its layout, so the `https://` before the
address is drawn by a field template (`onboarding/fields/https_field.html`) and not by
`PrependedText`, which only a layout applies.

## D23. The setting-up panel follows the prototype's title, padding and a line under each row

**Decision.** The panel is no longer the tighter side panel, is titled "Finish onboarding", and
shows a line under the link of the name and confirm parts saying why it matters. Those lines
are chosen in the panel's template by the part's step address, because the parts the home view
passes carry only a label and an address. FR-016 to FR-018 word neither the title nor the lines.

**Why.** The panel is meant to look as the approved prototype does. Changing what the parts carry
would touch the model and steps modules, which this change leaves alone.

**Revisit if.** A later feature adds a part to set up, which then needs its own line.

**ADR:** none — local to the panel
