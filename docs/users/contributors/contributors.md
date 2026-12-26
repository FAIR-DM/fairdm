# Contributors

A contributor is a person or organization credited on a record, with the roles they held and the organization they worked from.

A portal records who took part in each project, dataset, sample and measurement for three reasons. Someone deciding whether to reuse data needs to know who collected it and who to contact. Fieldwork, curation and data management are often invisible in a publication list, and a credit makes that work attributable. A team can also see who did what, which helps with audits and funder reports. A record with no attribution is hard to cite and hard to trust, so the portal treats credit as part of the record. All of it is done on a record's [Contributors tab](contributors-tab.md).

## People and organizations

A contributor is either a person or an organization.

- A **person** is an individual. A person can also sign in, so the same record serves as the credit on a dataset and as its author's account. A person is shown with their ORCID iD.
- An **organization** is a university, institute, company, agency, funder or similar body. It can belong to another organization, such as a department inside a university. An organization is shown with its ROR ID.

Both identifiers are persistent and resolved outside the portal, so a credit can be matched with the same person or institution elsewhere. The two kinds are separate because only a person has an account and an email address, and only an organization has a type, a parent and a place on a map.

## What a credit holds

A contributor is attached to a record through a **credit**. A credit says that this contributor took part in this record, and it holds:

- the **roles** the contributor held, chosen from a controlled list so that two portals mean the same thing by the same word. A credit with no roles is listed without any.
- the **organization the person was credited from**, which is where they worked when they did the work.
- a [level of access](../datasets/access.md#access-levels), for a person only. It says what they may do on the record and is separate from the roles.

A contributor appears on a record once, and all their roles on it are gathered on that one credit. A **role** says how someone took part and never changes what they may do.

## The roles each kind offers

The [roles on offer](contributor-roles.md) depend on the record's kind.

| Record | Roles |
|---|---|
| Project | Creator, Project Leader, Project Member, Project Manager, Contact Person, Other |
| Dataset | Creator, Contact Person, Data Collector, Data Curator, Data Manager, Editor, Producer, Related Person, Researcher, Project Leader, Project Manager, Project Member, Supervisor, Work Package Leader, Rights Holder, Other |
| Sample | Collector, Preparer, Archivist, Destroyer, Restorer |
| Measurement | Preparation, Collection, Support |

Everyone added to a project or a dataset, person or organization, holds Project Member. The role is ticked and cannot be unticked.

The person who creates a project or a dataset is credited on it at the **Can manage** level with the roles Creator, Project Member and Contact Person. A superuser who creates one is not credited, because a superuser cannot be a contributor and the portal never offers one.

## Adding a contributor

You need the **Can manage** level on the record or on the record above it.

1. Open the record's page and choose its **Contributors** tab.
2. Choose **Add** beside **People** to credit a person, or beside **Organizations** to credit an organization.
3. Type a name. The portal's own matches come first, and someone already credited on the record is not listed.
4. Choose a match. For a person, a name or ORCID iD the portal does not have appears as a **New** row. Choosing it asks ORCID who it knows under that name. Choose the person you mean, or add them by name alone and confirm their given names and family name. A person added from ORCID gets a profile made from their ORCID record, with no account, and can claim it later by signing in with ORCID. A profile that already holds the iD is used instead of a second one.
5. For an organization, a **New** row asks ROR the same way. Choose the organization you mean, or add it by name alone.
6. For a person, choose the organization they are credited from on this record. The organizations on their ORCID record come first, then those on their portal profile, then the rest of the portal. An organization picked from ORCID is matched in the portal by its ROR ID, and one is made only when nothing matches.
7. Tick the contributor's roles, then choose the last button, which reads **Add** followed by the person's first name, or **Add to the** followed by the record's kind for an organization.

**Back** returns to the step before. Closing the sheet adds nobody. ORCID and ROR searches are limited to a number a minute for each person, and a registry that cannot be reached is said so in the step. The portal never adds someone from a registry it could not ask.

The contributor is credited last in their list. A person starts at **Can view**, so on a private record they can open it and cannot change it. An organization holds no access. Nobody is emailed. To give a person more access, [raise their level](../datasets/access.md#let-a-colleague-in).

## Roles and citation

To change what someone did, open the menu on the person's row and choose **Edit**, or **Edit roles** on an organization's row. Under **Select roles**, tick every role that applies and untick the ones to take away, then choose **Save**. **What each role means** opens the roles reference. Everything on the sheet is saved together, so one refused part saves nothing.

Roles decide who a record's citation names. A project's and a dataset's citation names the people with the Creator role. A sample's names its Collectors, and a measurement's names the people with the Collection role.

## Putting people in order

The order is the order the record names its people in, its citation included. A contributor you add later is placed last in their own list, and removing or editing someone leaves everyone else where they were.

1. Choose **Reorder** on any person's row. It is offered when there is more than one person.
2. Drag a person by their handle to where they belong. With the keyboard, focus the handle and use the arrow keys.
3. Choose **Save order**.

Organizations follow the people they are credited from, then those credited on their own, and are not reordered by hand. Wherever a record names both together, the people come first.

### Leaving someone out

Each person in the sheet has an eye beside their name. With it open, the person is named in the record's citation, its citation downloads and the creator lists of its metadata. Close it and the person is still credited and listed on the tab but left out of formal citations. The eyes are saved with the order and every eye starts open. Organizations are always named, and when every person is left out the citation names the organizations.

## The credited organization

A person's profile records where they work now. A credit records where they worked then. If the credit copied the organization from the profile, a dataset collected at one institute would change its attribution to a second institute the day the author moved there, and the record would change without anyone editing it. So the organization is chosen when the person is credited and does not follow the profile. A person credited with none is shown with none, whatever their profile says. Choosing one here also adds nothing to the person's own affiliations.

To change it, open the menu on the person's row and choose **Edit**. Under **Select their affiliation on this** followed by the record's kind, choose one of the person's own affiliations, listed first under "From their profile", any other organization in the portal, or **No affiliation** to credit the person on their own. Then choose **Save**. Only the organization changes. The roles and level stay as they were.

The organization you replaced stays under **Organizations** until you remove it.

## Removing a contributor

Open the menu on the person's row and choose **Remove**, or choose **Remove** on an organization's row. A notice offers **Undo** for a few seconds, and **Undo** puts the contributor back with the same roles, level, organization and place in the order. A person added again later starts at **Can view**.

Two things can stop a removal:

- A record always keeps a manager. The portal refuses to remove the only person who can manage it, with "…is the only person who can manage this" followed by the record's kind and "Give someone else “Can manage” first." Give someone else that level first.
- An organization cannot be removed while anyone on the record is credited from it. Change their organization or remove them first.

A removed person loses the access their credit gave them. A level they hold on a record above stays, and it is changed on that record's own tab.

## Why credit works this way

A credit carries the properties DataCite asks of a creator: a name, whether it is a personal or organizational name, given and family names, name identifiers with their scheme, and the one affiliation. A caller can cite a dataset without first requesting every author and then every author's institution. The credit does not say which roles make someone a DataCite creator, because a portal's roles are finer than DataCite's types and a portal can add its own. Whatever exports a record as DataCite metadata makes that choice. The reasoning is in [ADR 0030](../../adr/0030-a-credit-carries-what-datacite-asks-of-a-creator.md).

A change to a person's name or identifier appears on every credit they hold, because a credit reads those from the contributor. An affiliation on a credit is one organization or none, and an export writes it as a list of one. A credit held by an account that public people lists leave out is still returned by the API, with no profile address, so a record's attribution stays complete.
