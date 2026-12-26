# Legal documents

You write your portal's privacy policy, terms of use and impressum in the administration interface, and publish each version when it is ready. Publishing puts it in force at once, and everyone who signs in is asked to agree to it.

Your portal holds personal data and other people's work, so you usually need a privacy policy and terms of use, and in some countries an impressum. FairDM ships none of these, because what they say is your portal's own business, and installing the software does not make your portal compliant with anything. What it gives you is the machinery: documents you write in the administration interface, versions that cannot be changed once published, a page that holds people until they agree, and a record of who agreed to which wording. The machinery comes from the django-mvp-compliance package, and until you publish a document nobody is asked anything.

You need a superuser account to open the **Compliance** section of the administration interface. No role holds its permissions, so if you want someone else to write documents, you make a group with them, as the end of this guide describes.

## Kinds of document

You make each document one of three things, with its **Kind** and **Enforced** fields:

| The document is | A signed-in person who has not agreed to it |
|---|---|
| **Agreed to**, with **Enforced** ticked | Is sent to the agreement page from every page, and returned to where they were going once they agree |
| **Agreed to**, with **Enforced** unticked | Is offered it on the agreement page and never held up |
| A **Notice**, such as an impressum | Is never asked. A notice is read, not agreed to |

A new document is agreed to and enforced. Terms of use are usually enforced, and a cookie policy is often offered without being enforced.

## Writing and publishing a document

1. Open **Compliance**, then **Documents**, and choose **Add document**.
2. Enter the **Name**, such as "Privacy policy". The **Slug** fills in from the name and becomes the document's address, `/legal/privacy-policy/`. Use lowercase letters, digits and single hyphens. The slugs `agree`, `agreed`, `data`, `delete` and `deleted` are taken by other pages.
3. Choose the **Kind**, and untick **Enforced** if people may carry on without agreeing. Choose **Save**.
4. The document has no version yet, and its page has no button for a first one. Open the document again and note the number in its address, `/admin/mvp_compliance/document/3/change/` for document 3. Then go to the address that adds a version to that document:

   ```text
   https://cores.example.org/admin/mvp_compliance/version/add/?document=3
   ```

5. Write the text in **Markdown** and choose **Save**. The **Summary** is optional, and for a later version it tells people who agreed to the one before what changed. The version is a draft, which has no number and can be changed freely.
6. Open the draft from **Versions** and choose **Preview**. You see the text exactly as a reader will be served it.
7. Choose **Publish**, read the confirmation and choose **Publish** again.

You see, for example, "Version 2026.1 of Privacy policy is now published." A version's number is the year it was published and its place among that year's versions of the document. The text is served at the document's address from that moment, and everyone signed in who has not agreed to an enforced document is asked on their next page. Publishing sends nobody an email, so tell people yourself when the wording changes.

:::{admonition} A published version is fixed
:class: warning

A published version can never be changed or deleted, and the document's slug cannot change once one is published. The record of who agreed to which wording stays true that way. To correct a document, write its next version.
:::

## Changing a document

Open the version in force, from **View current version** on the document's page, and choose **Start the next version**. You get a new draft with the wording of the version in force. Change it, save, preview and publish it as before. If your draft says exactly what the version in force says, it is refused with "This says exactly what the version in force already says."

The new version replaces the old one, which is kept as superseded and listed under **Version history** on the document's page. Agreeing to a version is agreeing to that wording, so the new version is outstanding for everyone again, including those who agreed to the one before. A person's list of agreements offers them a comparison that shows what changed.

## Translations

If your portal offers more than one language, you can serve a version in each of them. On a draft, **Lock for translation** fixes the wording so translators work from text that will not move, and **Return to draft** unlocks it. On the version's page you see its languages, with **Add** for a translation not yet written and **Correct** for one that exists. You preview a translation and put it live on its own, with **Put live**, which needs its own permission. To see what is still to do, filter the **Versions** list by **Missing a translation**.

A reader is served the translation in their language when one is live, and the main wording otherwise.

## Who is asked

The check runs on every page for a signed-in person, so a version published after they signed in reaches them on their next page rather than at their next sign-in. A clear answer is remembered in their session for a short time before your portal asks again. Someone who is held can still read the documents, sign out, load the files the pages need and reach the address that ends an impersonation. Every other address sends them to the agreement page, including the API when they use it with their browser session.

Some people are never held:

- a visitor who is not signed in, because there is nobody to record an agreement for, though they can read every published document,
- a superuser,
- a person who holds the permission **Can continue without accepting enforced documents**, which can be given to a group,
- a script that calls the API with a token and no browser session.

A document with no published version asks nobody, because there is nothing in force to agree to.

The agreement page asks people to agree. It cannot tell whether they read the document, and it records agreements only for people with an account.

## What a person agreed to

Your portal records who agreed to which version, and when. A person reads their own list under **Agreements** in their account pages. The address they agreed from is recorded only when your portal turns that on with a setting, because it is personal data.

When someone asks what your portal holds about them, open **Compliance**, then **Everything held about a person**, as a superuser, and enter their email address under **Person**. You see every version they agreed to, with its date and the wording they were shown. It covers the agreements only. You find their profile and credits on their page under **Community**, then **Users**.

## Letting someone else write documents

As a superuser, you can make a group for the people who look after the documents, under **Authentication and Authorization**, then **Groups**, with the permissions they need:

- **Can add**, **Can change** and **Can view** for documents and versions, to write drafts,
- **Can publish a version**, to put a version in force, which is a separate and more trusted step,
- **Can put a translation live**, and the translation permissions, for translators,
- **Can produce everything held about a person**, for the page above.

Give the group to people on their page under **Users**. Only you, as superuser, can, because a Portal Administrator is offered the four roles and no other group.
