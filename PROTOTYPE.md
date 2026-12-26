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
| Type chooser page (`add/sample/`, `add/measurement/`) | the types as links, with how many the dataset holds | `c-import.import-menu`'s list markup is import-specific (see Component gaps); the page uses `c-mvp.list.row`-free plain `menu` from daisyUI via `c-menu` |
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

(Filled as the build goes.)

## Faked or skipped

(Filled as the build goes.)

## Could add

- A takedown request for a published dataset (FS-016 US-5, https://github.com/FAIR-DM/fairdm/issues/296): designed alongside the checked process, not shown here because it is not one of these six stories.
