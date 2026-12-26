# Role permissions

When you need to know exactly what a role lets someone do, look it up here. FairDM fixes each role's permissions, so they are the same on every portal.

You give roles on a person's page, as [Portal roles](../guides/portal-roles.md) describes. The permission names below are the ones you see under **Authentication and Authorization**, then **Groups**, where a Portal Administrator can read each role and only a superuser can change a group. A permission you add to a role there is taken away again the next time the database is brought up to date, and one you remove is put back.

## Portal Administrator

| Permission | Lets you |
|---|---|
| Can view group | Read the **Groups** screen, and the **Groups** field on a person's page |
| Can view user, Can change user | Open and change people, and give them roles |
| Can change Portal Identity | Change your portal's name, description and images |
| Can view Governing Authority, Can change Governing Authority | Read and change the organization that runs your portal |

## Data Curator

| Permission | Applies to |
|---|---|
| Can view, add, change and delete | Projects, datasets, samples and measurements, and their descriptions, dates and identifiers |
| Can view, add, change and delete | Sample relationships |
| Can view, add, change and delete | Every sample and measurement type your portal registers, worked out from the types each time the roles are set |
| Can view, add, change and delete | Literature items |
| Can view, add, change and delete | Contributions, the credits that carry a level |
| Can import data into dataset | Datasets |
| Can publish dataset | Datasets |

## Community Manager

| Permission | Applies to |
|---|---|
| Can view and change | People |
| Can view and change | Organizations |
| Can view and change | Affiliations |
| Can view and change | Contributions |

Holding the role, not these permissions, is what lets you invite and merge people, decide **Requests to review** and edit the profiles of people nobody can sign in to and of organizations. A group of your own with the same permissions does not give you those.

## Developer

The role holds no permission. It lists its holders on your portal's team page and lets them into nothing.

## Groups of your own

As a superuser you can add a group for a job the roles do not cover, such as writing legal documents, and give it any permissions. A Portal Administrator is offered only the four roles on a person's page, so only you, as superuser, give such a group to people. A permission from a group of your own works in the administration interface, and never gives a right over a particular record on the portal's pages, as [Access to records](../guides/access-to-records.md#permissions-that-grant-nothing) explains.
