# How to delete a person or organization who is credited on records

The portal refuses to delete a person or an organization while they are credited on a project, dataset, sample or measurement. A credit feeds the record's citation and its published metadata, so deleting the contributor would leave the record crediting nobody. The administration interface says so on the delete screen and lists the credits in the way.

Usually you do not need to delete at all:

- **The same person appears twice.** Merge the two records. The merge moves the credits onto the record you keep. See [How to merge two person records](merge-two-person-records.md).
- **The person asked not to be named.** A Community Manager can withhold their name instead. Their credits stay, and every page shows "Name withheld".

## Before you start

You need to be able to delete people or organizations in the administration interface. Only a superuser can delete a person. To change a record's contributors you need the manage level on the record, or the Data Curator role.

## Steps

1. In the administration interface, open the person or organization and choose **Delete**. The screen lists every credit that stops the deletion. Note the records.
2. Open each record's page in the portal and choose its **Contributors** tab.
3. For a person, choose **Remove** beside them.
4. For an organization, first choose **Edit** beside each person credited from it, pick another organization or none, and choose **Save**. Then choose **Remove** beside the organization. The portal refuses to remove it while anyone on the record is still credited from it, and names them.
5. When no record lists them, go back to the administration interface and delete the person or organization.

## The result

The person or organization is deleted. The records that credited them no longer name them, and their citations are built from the remaining contributors.
