# The Contributors tab

The Contributors tab lists the people and organizations credited on a record, and is where the people who manage the record change who is credited.

Projects, datasets, samples and measurements all have it, and it works the same way on all four. Only the roles on offer differ.

## Where to find it

Open the record's page and choose its **Contributors** tab, or choose **See all** on the record's **People** panel. **Manage** on that panel opens it for people who manage the record. The address is the record's own address followed by `contributors/`, such as `/datasets/<portal ID>/contributors/`. The same pattern holds for `/projects/`, `/samples/` and `/measurements/`.

The tab opens for exactly the people who may open the record's own page, and answers everyone else as if the record did not exist. Only people who manage the record see the controls that change it. Everyone else who may open the record sees the two lists and nothing more.

## People

A section headed **People**, with a count, lists the people credited in the order the record names them in. Each row shows the person's avatar and name, the organization they are credited from on this record, and their roles. A person with no organization shows a dash.

People who manage the record also see an **Add** button beside the heading. Each row has a menu with **Edit**, **Reorder** and **Remove**, and **Reorder** is offered when there is more than one person.

With nobody credited, the section reads "Nobody is credited on this" followed by the record's kind.

### The sheets

**Add** beside **People** opens a sheet headed "Add a person to this" followed by the record's kind. It moves through steps, and each later step has **Back**:

- The search, where you type a name or an ORCID iD in the box that says "Search by name or ORCID iD". A name nobody in the portal has, and an ORCID iD nobody holds, appear as a **New** row. People found in the portal and **People found in ORCID** are listed apart.
- **Do you mean?**, headed "Powered by ORCID", for a new name. It lists who ORCID knows under it, and **Add by name alone** skips the list.
- **Check their name**, for a person added by name alone. It asks for the given names and the family name, and **Continue** moves on.
- The affiliation, headed "Select their affiliation on this" followed by the record's kind. A search box says "Search organizations". The list shows organizations from ORCID, then from the portal profile, then the rest of the portal, and **No affiliation** skips it. A name found nowhere in the portal is a **New** row, and the portal asks the Research Organization Registry under **Do you mean?**.
- The roles, headed **Select roles**, with **What each role means** and a button that reads **Add** followed by the person's first name.

**Add** beside **Organizations** opens a sheet headed "Add an organization to this" followed by the kind, with the same search, **Do you mean?** and **Select roles** steps. Its last button reads **Add to the** followed by the kind.

**Edit** opens a sheet with three parts:

- **Select their affiliation on this** followed by the record's kind. It offers the person's own affiliations under "From their profile", other organizations in the portal, and **No affiliation**.
- **Select roles**, where you tick every role that applies.
- **Select their access**, with the three levels each with a hint. A level the person holds from a record above is the lowest on offer and the levels below it are switched off.

**Reorder** opens a list headed **People, in order**, with a drag handle and an eye beside each name, and ends with **Save order**.

## Organizations

A section headed **Organizations**, with a count, lists every organization credited on the record, in the order the people they are credited from lead the record, then the organizations credited on their own. Each row shows the organization's name and its roles. An organization that only appears because someone is credited from it shows the role Project Member where the kind of record offers it.

People who manage the record see an **Add** button beside the heading, which opens the organization sheet described under People. Each row has **Edit roles**, and **Remove** when nobody on the record is credited from that organization.

### When there are none

The section reads "No organizations yet."

## Access from other records

On a dataset, a sample and a measurement, people who manage the record also see a section headed **Access from other records**. It lists the people who can open this record only because of what they hold on a record above it, with their level and the record it comes from. They are not credited here, and their access is changed on the record above.

## The levels

A person holds one level on a record, and each level includes the ones before it.

| Level | What the person may do |
|---|---|
| Can view | Open the record, even while it is private |
| Can edit | Also change the record and the data in it |
| Can manage | Also change its contributors and their levels, change its visibility and delete it |

An organization holds no level.

## Notices

A change is confirmed in a notice. A removal's notice carries **Undo** for a few seconds. A refusal is shown on the tab and nothing is saved.

## What you can do here

- [Add a person or an organization](contributors.md), set roles, put people in order, change the organization a person is credited from and remove a contributor.
- [Give someone access to a private record](../datasets/access.md).
- Look up what a role means in [Contributor roles](contributor-roles.md).
