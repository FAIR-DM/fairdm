# 4. Publish the terms of use

Your portal holds other people's work, so you ask everyone who signs in to agree to how it may be used. The terms are in force the moment you publish them.

In this part you add a document for your terms of use, write its first version, preview it and publish it. You finish with your colleague asked to agree to the terms the next time they open a page.

## Add the document

1. In the administration interface, under **Compliance**, choose **Documents**, then **Add document**.
2. Enter `Terms of use` as the **Name**. The **Slug** fills in as `terms-of-use`.
3. Leave **Kind** as **Agreed to** and **Enforced** ticked.
4. Choose **Save and continue editing**.

You see the message "The document “Terms of use” was added successfully. You may edit it again below." The page's address ends in the document's number, such as `/admin/mvp_compliance/document/1/change/`. Note the number.

## Write its first version

1. Go to the address that adds a version to that document, with its number at the end:

   ```text
   https://cores.example.org/admin/mvp_compliance/version/add/?document=1
   ```

2. In **Markdown**, write the terms. A short text is enough for now:

   ```markdown
   # Terms of use

   Data you add to Sediment Cores stays yours. Data you make public may be
   reused by anyone under the licence you choose for it, with credit to you.
   ```

3. Choose **Save**. You see the message "The version “Terms of use (draft)” was added successfully.", and the version is listed with the status **Draft**.

## Preview and publish

1. Choose the draft, then **Preview**. The page is headed "This is what a reader will be served" and shows the terms as a reader sees them.
2. Choose **Back to this version**, then **Publish**. The page asks "Publish this version?". Choose **Publish** again.

The page reads "Version 2026.1 of Terms of use is now published.", with the year it is now.

## See the result

In the private window, where you are signed in as yourself, open `https://cores.example.org/legal/terms-of-use/`. It shows the terms as version 2026.1. Ask your colleague to open any page of your portal. They land on a page headed "Documents to agree to", which lists the terms. Once they tick **I agree** and choose **Agree and continue**, they go on to the page they asked for.

To correct the terms later, you write a new version, because a published version never changes, as [Legal documents](../guides/legal-documents.md) describes.

In [part 5](5-check-the-configuration.md), you check what the portal's configuration still needs.
