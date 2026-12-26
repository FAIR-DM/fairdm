# Prototype: adding samples and measurements, and publishing a dataset

Branch `prototype-adding-records-and-publishing`, served at http://devserver:8195. This branch is
never merged: the features are rebuilt on `main`, starting from the templates listed under
**The look**.

It shows six stories already specified on `main`, working in the running portal:

| Story | Issue | What a person can now do |
|---|---|---|
| FS-013 US-10 | https://github.com/FAIR-DM/fairdm/issues/896 | add a sample from a dataset's page or its Samples tab, choosing its type |
| FS-014 US-5 | https://github.com/FAIR-DM/fairdm/issues/897 | add a measurement from a dataset's Measurements tab and from a sample's page |
| FS-008 US-12 | https://github.com/FAIR-DM/fairdm/issues/911 | whoever adds a sample or measurement is listed on it at the manage level |
| FS-016 US-4 | https://github.com/FAIR-DM/fairdm/issues/908 | publish a dataset through a checked process: refusal, review, approval or return, history |
| FS-005 US-13 | https://github.com/FAIR-DM/fairdm/issues/879 | see whether an organisation's place follows ROR, and put ROR's place back |
| FS-008 US-10 | https://github.com/FAIR-DM/fairdm/issues/910 | see that a level given to someone with no active account has not taken effect yet |

## Seeded accounts

Run `python manage.py seed_adding_records_prototype` after `create_dev_accounts`,
`seed_overviews` and `seed_profiles`. It is safe to run again. Every password is `password`.

| Account | What it holds |
|---|---|
| `regular.user@example.com` | the team of four datasets (one missing required items, one ready to publish, one in review, one returned) with samples and measurements; manages two organisations, one following ROR and one not |
| `regular.user2@example.com` | nothing |
| `reviewer.user@example.com` | the Data Reviewer role: is told of datasets awaiting review and decides them |

## Principles, with their sources

1. **A record is added where the person already is, and the context is not asked again.** The
   dataset (and, from a sample, the sample) is set before the form opens. Source: GOV.UK Design
   System, "Question pages": ask only what you need to know
   (https://design-system.service.gov.uk/patterns/question-pages/); FS-014 US-5 ("without
   restating the dataset or the sample").
2. **A refused form keeps what was typed and says what is wrong beside the field.** Source:
   GOV.UK Design System, "Error message" and "Error summary"
   (https://design-system.service.gov.uk/components/error-message/,
   https://design-system.service.gov.uk/components/error-summary/).
3. **Publishing is a submission someone else decides, not a switch.** The team submits, a
   curator approves or returns it with a reason, and the record keeps who did what.
   Sources: Dataverse "Submit for Review" / "Return to Author"
   (https://guides.dataverse.org/en/latest/user/dataset-management.html#submit-for-review);
   Zenodo community review, accept or decline with a message to the submitter
   (https://help.zenodo.org/docs/communities/review-submissions/).
4. **An action that cannot be undone is confirmed, and the confirmation says what changes.**
   Publishing makes a dataset public for good and stops it being deleted. Source: Nielsen Norman
   Group, "Confirmation dialogs can prevent user errors (if not overused)"
   (https://www.nngroup.com/articles/confirmation-dialog/).
5. **Returning work carries its reasons; approving needs none.** A return without a reason
   leaves the team guessing. Source: GitHub pull request reviews require a comment to request
   changes and none to approve
   (https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews).
6. **An icon that carries state has a text equivalent.** The ROR symbol is an icon with a
   tooltip and an accessible name, never colour alone. Source: Nielsen Norman Group, "Icon
   usability" (https://www.nngroup.com/articles/icon-usability/); WCAG 2.2 SC 1.4.1 Use of Color.
7. **Access that is granted but not in force is marked where it is managed.** Source: GitHub
   shows a "Pending" invitation beside an organisation member who has not accepted yet
   (https://docs.github.com/en/organizations/managing-membership-in-your-organization/inviting-users-to-join-your-organization).

## Component plan

Searched with `cotton_components --text` for every piece below; each piece names the
component it uses.

### Adding a sample or measurement (FS-013 US-10, FS-014 US-5, FS-008 US-12)

| Screen | Piece | Component |
|---|---|---|
| Dataset page header | **Add** menu: samples and measurements, one entry per registered type | `c-mvp.dropdown` + `c-menu` / `c-menu.title` / `c-menu.item` (as the organisation page's Manage menu) |
| Dataset page, empty "What it holds" panel | **Add a sample** beside **Import data** | `c-button` |
| Samples / Measurements tab toolbar | **Add** for the type the tab shows, beside Import | `c-button`, in the existing `ie-tools` group |
| Sample page header | **Add measurement** menu of measurement types | `c-mvp.dropdown` + `c-menu` |
| Type chooser page (`add/sample/`, `add/measurement/`) | the types as links, with how many the dataset holds | `c-overview.row` in `ul.ov-rows`, as the dashboard's dataset picker, inside `c-overview.panel` |
| Add form page | the type's own form, dataset shown as fixed, sample preselected | `form_view.html` and `c-mvp.form.render`, as the editing pages |
| After saving | the record's page with a success toast | `c-mvp.messages` |

### Publishing (FS-016 US-4)

| Screen | Piece | Component |
|---|---|---|
| Dataset page, "Ready to publish?" | **Publish** button, available | `c-button` in the readiness slot (replaces `c-actions.pending`) |
| Publish confirmation | what publishing does, Submit for review | `c-modal`, `c-modal.header`, `c-modal.body`, `c-modal.footer` |
| Refusal | which required items are missing | `c-alert` (error, soft) in `overview.notices` |
| In review, team | state chip in the header and a line in the checklist slot | `c-overview.status`; text in the slot |
| In review, reviewer | Approve, Return with reasons | `c-alert` in `overview.notices` with `c-button`s; Return opens `c-modal` with `c-form.textarea` |
| Returned | the reviewer's reasons for the team | `c-alert` (warning, soft) |
| History | each change of state, who and when, with the reasons | `c-overview.history` |

### Organisation and ROR (FS-005 US-13)

| Screen | Piece | Component |
|---|---|---|
| Organisation header, beside the place | synchronised / not-synchronised symbol, managers only | `c-tooltip` around `c-icon` |
| Manage menu | **Sync with ROR** while off, replacing "Update from ROR" | `c-menu.item` as a form button |

### Contributors tab (FS-008 US-10)

| Screen | Piece | Component |
|---|---|---|
| Person row | "not in effect yet" note, managers only | `c-badge` in `c-contributor.item`'s secondary line slot |
| Edit sheet, under the access choice | the same note, one sentence | `c-alert` (info, soft) inside `c-contributor.tab.levels-field` |

## Decided on my own

- **One Add menu in the dataset header** for both kinds, grouped Samples / Measurements, one entry per registered type. The menu is the type question, so the chooser page is only reached from the empty "What it holds" panel and from a tab with nothing of the kind yet.
- **A Samples or Measurements tab's Add adds the type the tab shows**, as its Import does.
- **From a sample, Add measurement keeps the dataset field**, with the sample's dataset chosen, so a measurement on another group's specimen can belong to the adder's own dataset (FS-014's premise). From a dataset the dataset field is not shown.
- **Add is offered to whoever may change the dataset** (`dataset.change_dataset`, the edit level), for both kinds.
- **Publish is always pressable**; the refusal names the missing items in an error alert above the header. A refusal is not a change of state, so it is not in the history.
- **Publishing asks for confirmation** in a dialog that says three things: a reviewer checks it first, approval makes the dataset and every record public, and a published dataset can't be made private or deleted.
- **Return needs reasons; Approve needs none.** The reasons are shown to the team in a warning alert above the header until the dataset is sent again.
- **The reviewer decides from an alert above the header** on the dataset's page, which the review email links to.
- **The history is a "Publication history" panel under Timeline**, drawn with `c-overview.history`, visible to the dataset's team and to reviewers. The header chip reads "In review" while it waits.
- **ROR symbol**: a cloud with a tick in the success colour when the place follows ROR, a struck-through cloud in muted text when it was set by hand. Tooltip "Follows ROR" / "Set by hand, not from ROR"; the screen-reader name says the state in a sentence. Managers only.
- **Sync with ROR sits in the Manage menu** where "Update from ROR" was, and appears only while synchronisation is off. Saving a changed city, country or map point tells the manager "The place no longer follows ROR."
- **The "Access not in effect yet" note on a row appears only for edit or manage**, not for view: every name-only author holds view, and marking each of them would bury the ones that matter. The Edit sheet always says it for someone with no active account, because that is where the level is chosen. "No active account" means the person cannot sign in (`can_sign_in()` is false).

## Faked or skipped

| What | The rebuild does it properly in |
|---|---|
| Reviewers are emailed with `send_mail(fail_silently=True)` and an inline text; no notification in the portal | FS-016 US-4 |
| "Missing required items" is read by rendering the overview plugin's context inside the Publish view | FS-016 US-4 (move the checklist into one function both call) |
| Refusal and the return-needs-reasons error are carried to the page in the session | FS-016 US-4 |
| A reviewer can review a dataset they are on the team of | FS-016 US-4 |
| The Data Reviewer role is added to `PortalRoles` in code, with no FS-003 spec text | FS-003 / FS-016 US-4 |
| Sync with ROR reads the stored ROR record instead of fetching it again | FS-005 US-13 |
| The weekly refresh skips only the place while synchronisation is off; the spec says the whole organisation is left untouched | FS-005 US-13 |
| "Place changed turns sync off" lives in the edit view, not the model, so the administration interface and the API don't apply it | FS-005 US-13 |
| The add page checks `dataset.change_dataset` itself, not through `RecordEditingPage.verdict` | FS-013 US-10, FS-014 US-5 |
| A measurement added from a sample: the dataset choice offers every dataset the person may edit, and the sample's dataset is chosen but not sorted first | FS-014 US-5 |
| No tests, no docs, no changelog | each story |

## Component gaps

- **`c-contributor.item` has no slot for a note**, so the "Access not in effect yet" badge sits after it in the row, at the row's end, in a `c-tooltip`. Choice: add a slot to `c-contributor.item` (every page that names a contributor gains it), or keep the badge beside it as here.
- **`c-actions.pending` is no longer used under the checklist.** It stays for "Request to join" and the other unbuilt actions.

## New styling and components

None: no stylesheet rule, style block, inline style or new component. One icon name, `cloud-slash` (Bootstrap Icons `bi-cloud-slash`), is added to the icon map beside `cloud-check`. Classes used are daisyUI's or already in `fairdm-tailwind.css`. Two existing components gain one condition each: `c-contributor.tab.levels-field` (the note under the access choice) and `c-contributor.tab.person-row` (the badge), each the place the story names.

## The screens, and the seeded state to open each in

| Screen | Address (http://devserver:8195…) | Sign in as |
|---|---|---|
| Dataset with missing items: Add menu, refused Publish | `/datasets/dArpCoresMissingRecords/` | regular.user |
| Type chooser | `/datasets/dArpCoresMissingRecords/add/sample/` | regular.user |
| Add form (rock sample) | `/datasets/dArpCoresMissingRecords/add/sample/rocksample/` | regular.user |
| Add measurement from a sample | `/samples/sArpCoreTopSampe2222222/` → Add measurement | regular.user |
| Samples / Measurements tab Add | `/datasets/dArpCoresMissingRecords/samples/`, `…/measurements/` | regular.user |
| Ready to publish: Publish dialog | `/datasets/dArpPorewaterReady22222/` | regular.user |
| In review, team view | `/datasets/dArpSuspendedUnderRevie/` | regular.user |
| In review, reviewer: Approve / Return | `/datasets/dArpSuspendedUnderRevie/` | reviewer.user |
| Returned with reasons | `/datasets/dArpGrainSizeReturned22/` | regular.user |
| Published, with its history | `/datasets/dArpGeochemPubished2222/` | regular.user |
| Organisation following ROR | `/contributor/cArpWarnemundeFoowsRor2/` | regular.user |
| Organisation set by hand, Sync with ROR | `/contributor/cArpSyStationByHand2222/` | regular.user |
| Access not in effect yet (row, Edit sheet for Hanna Vogel) | `/datasets/dArpPorewaterReady22222/contributors/` | regular.user |
| Nothing offered to an outsider | any of the above | regular.user2 |

The seed command restores every state above; pressing Publish, Approve, Return or Sync with ROR changes it.

## Could add

- Locking a dataset's editing pages while it is in review, as Dataverse does, so the reviewer judges what was submitted.
- Withdrawing a dataset from review before the reviewer decides.
- A page listing the datasets awaiting review, for a reviewer with several.
- A notification in the portal beside the email to reviewers, and one to the team when the decision is made.
- A takedown request for a published dataset (FS-016 US-5, https://github.com/FAIR-DM/fairdm/issues/296): designed alongside the checked process, not shown here because it is not one of these six stories.
