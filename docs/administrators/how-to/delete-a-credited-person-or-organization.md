# Delete a credited person or organization

You can't delete a person or an organization while they are credited on a project, dataset, sample or measurement, because the credit feeds the record's citation and published metadata. To delete one, you take them off every record first.

You rarely need to delete. When the same researcher appears twice, merge the two, as [Duplicates and merging](../guides/duplicates-and-merging.md) describes, and the credits move onto the record you keep. When a person has asked not to be named, a Community Manager withholds their name and the credits stay, as [People and profiles](../guides/people-and-profiles.md#withholding-a-name) describes. This guide is for what is left: a profile that never should have existed, such as a test entry, or an organization made by mistake.

You need a superuser account to delete a person or an organization. To remove a contributor from a record, you need the **Can manage** level on it, or the Data Curator role.

## Find the records

In the administration interface, open the person under **Community**, then **Users**, or the organization under **Organizations**, and choose **Delete**. The page lists the credits that stop the deletion, under a heading that says deleting would require deleting protected related objects. Note the records they belong to.

## Remove the person's credits

1. Open the record's page in the portal and choose **Contributors**.
2. Choose **Remove** beside the person, and confirm.

You can't remove the last person who can manage a record: the portal refuses. Give someone else **Can manage** first.

## Remove the organization's credits

An organization can be credited on a record itself, and people on the record can be credited from it. Both have to go.

1. Open the record's page in the portal and choose **Contributors**.
2. For each person credited from the organization, choose **Edit**, pick another organization or none, and choose **Save**.
3. Choose **Remove** beside the organization, and confirm.

If you remove the organization while someone is still credited from it, the portal refuses with a message that names them, such as "University of Bergen cannot be removed while Ingrid Halvorsen, Tomas Berg are credited from it."

You can't delete an organization that owns a project either. Open the project under **Project**, then **Projects**, and clear its **Owner** in the **Access & Visibility** section, or choose another.

## Delete

When no record lists them, return to the administration interface, choose **Delete** again and confirm.

The person or organization is gone, and you'll see that the records that credited them no longer name them. Their citations are built from the contributors that remain. A person's affiliations and email addresses go with them, and an organization's members lose that affiliation.
