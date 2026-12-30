### Changed

- Community Managers now look after ordinary members' accounts, including accounts people sign in to: they can change an email address, deactivate an account, merge it into another person and decide claims. They still cannot act on a superuser or on another role holder, merge a profile into their own account, decide a claim they made themselves, or change their own account.
- Changing an email address, deactivating or reactivating an account, merging people and deciding a claim are now written to the activity history, naming who did it and on whom. The action and its record are saved together: if the record cannot be written, nothing is changed and an error is shown. Without the activity addon there is no history and these actions work as before.
- Changing a person's email address in the administration interface now removes the old address from the addresses they sign in with. The new address is the primary one and unverified until they confirm it.
- Merging a person now moves their claims, whether waiting or decided, and their invitations to the person kept, and the merge page counts them.
- A Portal Administrator can still give and take portal roles on someone who holds one, and changes nothing else on that person's page.
- Deactivating a superuser or another role holder is no longer open to a Community Manager or Portal Administrator.

### Security

- Setting another person's password on their page in the administration interface is now open to a superuser only. Before, anyone allowed to change people could open that route.
