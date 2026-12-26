# Contributors

Credit everyone who worked on your project, dataset, sample or measurement, so their names travel with it wherever it's cited.

Fieldwork, lab work and data management rarely show up in a list of papers. When you credit a colleague on a record, the work they did is attributed to them, and someone who wants to reuse your data knows who collected it and who to ask. A record with nobody credited is hard to cite and hard to trust. You credit people and organizations in the same way on all four kinds of record. Only the roles you can give them change from one kind to the next.

Crediting someone and giving them access are related but not the same. A person you credit can open the record even while it's private, and you choose separately whether they may [change it](access.md).

## Credit a person

You need **Can manage** on the record, or on the project or dataset above it. Only managers see **Add**.

1. Open the record and select its **Contributors** tab.
2. Select **Add** beside **People**.
3. In the box that says **Search by name or ORCID iD**, type your colleague's name or paste their ORCID iD. People already in the portal are listed first, and anyone already credited on this record isn't offered again.
4. Select your colleague. If they aren't in the portal yet, select the **New** row. Under **Do you mean?** you see who ORCID knows by that name. Select the right person, or select **Add by name alone** and confirm their **Given names** and **Family name** under **Check their name**, then select **Continue**.
5. Under **Select their affiliation on this** and the kind of record, choose the organization they did the work from. The organizations on their ORCID record come first, then the ones on their profile, then everything else in the portal. Select **No affiliation** to credit them on their own.
6. Under **Select roles**, tick what they did.
7. Select the last button, which reads **Add** followed by their first name.

Your colleague now appears last under **People**, with the organization and roles you chose. They get no email about it, so tell them yourself.

Someone you add from ORCID gets a profile made from their ORCID record, with no account behind it. When they later sign in with ORCID, they can [claim that profile](your-profile.md#claim-a-profile) and every credit on it. If someone in the portal already holds that ORCID iD, their existing profile is credited instead of a second one.

```{admonition} A new person can open a private record
:class: note
Everyone you credit starts at **Can view**. On a private record that means they can open it and read everything in it, but can't change it.
```

## Credit an organization

Credit an institute, funder or company in its own right when it took part as a body, for example the agency that funded the fieldwork. You need the same **Can manage** level.

1. On the **Contributors** tab, select **Add** beside **Organizations**.
2. Type the organization's name in the box that says **Search organizations**.
3. Select it. If it isn't in the portal yet, select the **New** row, then choose the right one from what the Research Organization Registry (ROR) knows, under **Do you mean?**, or select **Add by name alone**.
4. Under **Select roles**, tick its roles.
5. Select **Add to the** followed by the kind of record.

You don't need to credit an organization that a person is credited from. It appears under **Organizations** on its own.

Organizations hold no access. Crediting a university gives none of its staff a way into a private record.

## Choose their roles

A role says what someone did: collected the samples, curated the data, led the project. Each kind of record offers its own set of [roles](../reference/contributor-roles.md).

1. On the **Contributors** tab, open the menu on the person's row and select **Edit**. For an organization, select **Edit roles**.
2. Under **Select roles**, tick every role that applies and untick any that don't. **What each role means** opens the list of roles.
3. Select **Save**.

Everything on the sheet is saved together, so if one part is refused, nothing changes.

On a project or a dataset, everyone you credit holds Project Member, and you can't untick it. When you create a project or a dataset yourself, you're credited as Creator, Project Member and Contact Person, at **Can manage**.

Roles never change what anyone may do on the record. Someone credited as Data Collector on your dataset can't edit it unless you also give them **Can edit**.

## Who the citation names

Choose roles with the citation in mind, because roles decide who it names. A project's or a dataset's citation names the people with Creator. A sample's citation names the people with Collector, and a measurement's names the people with Collection. Someone credited with other roles is still listed on the record but left out of its citation.

## Put people in order

Your people appear, and are cited, in the order you set. Someone you add later goes to the end. Removing or editing someone leaves everyone else where they were.

1. Open the menu on any person's row and select **Reorder**. You only see it when more than one person is credited.
2. Drag each person by their handle into place. With a keyboard, focus a handle and use the arrow keys.
3. Select **Save order**.

You can't reorder organizations by hand. They follow the people credited from them, in those people's order, and then come the organizations credited in their own right. Wherever your record names people and organizations together, the people come first.

## Leave someone uncited

Sometimes a person belongs on the record but not in its formal citation, for example a technician who wants credit for their part without being an author.

1. Open the menu on any person's row and select **Reorder**.
2. Close the eye beside the person's name.
3. Select **Save order**.

They stay listed on the **Contributors** tab but leave the citation, its downloads and the creator lists of the record's [metadata](metadata-formats.md). If you close every eye, the citation names the organizations instead.

## Change their organization

The organization you credit someone from is where they did the work. It stays put when they move. If your co-author leaves for another university next year, your dataset still credits the institute where the cores were collected. The credit also doesn't follow their profile: someone credited with no affiliation stays that way, whatever their profile says.

1. Open the menu on the person's row and select **Edit**.
2. Under **Select their affiliation on this** and the kind of record, choose one of their own organizations, listed first under **From their profile**, any other organization in the portal, or **No affiliation**.
3. Select **Save**.

Only the organization changes. Their roles and access stay as they were. Choosing an organization here doesn't add it to the person's profile.

The organization you replaced stays under **Organizations** until you remove it.

## Remove a contributor

1. Open the menu on the person's row and select **Remove**. For an organization, select **Remove** on its row.
2. If you removed the wrong one, select **Undo** in the notice. It's there for a few seconds.

**Undo** puts them back with the same roles, organization, access and place in the order. If you add the same person again later, they start from scratch at **Can view**.

Removing someone also takes away the access their credit gave them. Two things stop a removal:

- **The last manager.** A record always keeps someone who can manage it. You see a message ending **Give someone else “Can manage” first.**, so give another person **Can manage** before you remove this one.
- **An organization someone is credited from.** You only see **Remove** on an organization when nobody on the record is credited from it. Change those people's organization, or remove them, first.

## Why credit matters

A credit holds what a data repository asks for about each author: the name, the given and family names, the ORCID iD or ROR ID, and the one organization they were credited from. That's why you're asked for these details when you credit someone. The DataCite metadata written for your dataset carries them, so a repository gets your authors and their institutions without you typing them out again. If someone corrects their name or adds an ORCID iD to their profile, every record that credits them shows the change.
