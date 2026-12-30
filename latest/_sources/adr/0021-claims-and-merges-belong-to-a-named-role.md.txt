# ADR 0021 — Profile claims and merges belong to a named role, not to superusers

**Status:** accepted

## Decision

Minting a profile claim link and merging one person record into another are decided by permissions
the Community Manager role holds, rather than by `is_superuser`.

## Why

**The reasoning that made them superuser-only is still sound, and it no longer points where it did.**
A claim token is a credential, and a merge destroys the discarded person's identity, so neither is an
ordinary staff operation. That was written when the only alternative to a superuser was anybody
carrying the staff flag — a flag every administrative helper had. A role a portal administrator
grants to a named person is a third thing, and it is exactly the person whose job this is.

**Looking after people is a role the framework now ships.** Leaving the two operations that job most
needs behind a superuser account means either the work does not get done or somebody is handed a
superuser account to do it, which is the outcome the role set exists to prevent.

## Consequences

**What the role is for.** A portal's community, and not its superuser, handles account problems. A
Community Manager looks after ordinary members' accounts, including accounts people sign in to:
changing an email address, deactivating, merging and deciding claims. A Portal Administrator may do
the same through the administration interface, except that merging and inviting stay with the
Community Manager. A superuser continues to hold everything.

**Three narrow safeguards go with those powers, and nothing more.**

- *The person acted on.* A Community Manager or Portal Administrator cannot act on a superuser or on
  another holder of a shipped role. That covers the email address, deactivation, merging, and edits
  to the name, biography and picture. The administration interface and `Person.is_editable_by` give
  the same answer, because both ask `Person.may_be_cared_for_by`. Giving and taking portal roles is
  not account care: a Portal Administrator still changes the roles of another role holder, and of
  nobody else who is out of reach, as the Portal Administrator role is for. Setting a password for
  another person is a superuser's alone, for it takes the account over.
- *The acting person's own benefit.* A role holder cannot merge a profile into their own account,
  cannot decide a claim they made, cannot change their own account in the administration interface
  (so cannot raise their own groups or permissions).
- *A record of every action.* Each change of address, deactivation, reactivation, merge and claim
  decision by a role holder is written to the activity history, naming who did it and on whom. The
  action and its record happen in one transaction, so an action that cannot be recorded is not
  made. The contributors app sends a signal and the activity addon listens, so a portal without the
  addon has no history and account care still works.

**The role is decided by group membership.** A person holds a shipped role when they belong to its
group, and the safeguards read membership only. Removing a permission from the group narrows what
the role may do until the next migration, when `PortalRoles.reconcile()` restores it. A portal that
wants a smaller set of powers makes a group of its own, which is never a shipped role.
