# Role permissions

When you need to know exactly what a role lets someone do, look it up here. The permissions of each role are the same on every portal, and you can't change them.

You give roles on a person's page, as [Portal roles](../guides/portal-roles.md) describes. The permission names below are the ones you see under **Authentication and Authorization**, then **Groups**. A Portal Administrator can read each role there, and only a superuser can change a group. A permission you add to a role is taken away again the next time you run `migrate`, and one you remove is put back.

## Portal Administrator

| Permission | Lets you |
|---|---|
| Can view group | Read the **Groups** screen, and the **Groups** field on a person's page |
| Can view user, Can change user | Open and change people, and give them roles |
| Can view withheld profile | Open the list of withheld profiles |
| Can change Portal Identity | Change your portal's name, description and images |
| Can view Governing Authority, Can change Governing Authority | Read and change the organization that runs your portal |

## Data Curator

| Permission | Applies to |
|---|---|
| Can view, add, change and delete | Projects, datasets, samples and measurements, and their descriptions, dates and identifiers |
| Can view, add, change and delete | Sample relationships |
| Can view, add, change and delete | Every sample and measurement type your portal registers |
| Can view, add, change and delete | Literature items |
| Can view, add, change and delete | Contributions, the credits that carry a level |
| Can import data into dataset | Datasets |

## Community Manager

| Permission | Applies to |
|---|---|
| Can view and change | People |
| Can view | Withheld profiles |
| Can view and change | Organizations |
| Can view and change | Affiliations |
| Can view and change | Contributions |

Inviting and merging people, deciding **Requests to review** and editing the profiles of people and organizations all need the role itself. A role is decided by who is in its group. Removing a permission from a role's group narrows what the role may do until the next migration, which puts the permission back. A group of your own with the same permissions doesn't give you them.

## Developer

The role holds no permission. It lists you on your portal's team page and lets you into nothing.

## Groups of your own

As a superuser you can add a group for a job the roles don't cover, such as writing legal documents, and give it any permissions. On a person's page a Portal Administrator is offered only the four roles, so only you, as superuser, give such a group to people. A permission from a group of your own works in the administration interface. It never gives a right over a particular record on the portal's pages, as [Access to records](../guides/access-to-records.md#permissions-that-grant-nothing) explains.
