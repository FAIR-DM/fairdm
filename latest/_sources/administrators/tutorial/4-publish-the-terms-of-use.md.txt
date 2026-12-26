# 4. Publish the terms of use

Your portal holds other people's work, so you ask everyone who signs in to agree to how it may be used. You publish the terms, and they are in force at once.

In this part you write your portal's terms of use as a document, add its first version, check how it reads and publish it. You finish with your colleague asked to agree the next time they open a page.

## Add the document

1. In the administration interface, under **Compliance**, choose **Documents**, then **Add document**.
2. Enter `Terms of use` as the **Name**. The **Slug** fills in as `terms-of-use`.
3. Leave **Kind** as **Agreed to** and **Enforced** ticked.
4. Choose **Save and continue editing**.

The page's address ends in the document's number, such as `/admin/mvp_compliance/document/1/change/`. Note the number.

## Write its first version

1. Go to the address that adds a version to that document, with its number at the end:

   ```text
   https://cores.example.org/admin/mvp_compliance/version/add/?document=1
   ```

2. In **Markdown**, write the terms. A short text will do for now:

   ```markdown
   # Terms of use

   Data you add to Sediment Cores stays yours. Data you make public may be
   reused by anyone under the licence you choose for it, with credit to you.
   ```

3. Choose **Save**. The version is listed as a draft.

## Preview and publish

1. Choose the draft, then **Preview**. The page shows the terms exactly as a reader will be served them.
2. Go back to the draft and choose **Publish**. Read the confirmation page and choose **Publish** again.

The page reads "Version 2026.1 of Terms of use is now published.", with the year it is now.

## See the result

Open `https://cores.example.org/legal/terms-of-use/` in the private window, where you are signed in as yourself. Ask your colleague to open any page of the portal. They are taken to a page headed **Documents to agree to**, which lists the terms, and they return to where they were going once they choose **Agree and continue**.

To correct the terms later, you write their next version, because a published version never changes, as [Legal documents](../guides/legal-documents.md) describes.

In [part 5](5-check-the-configuration.md), you check what the portal's configuration still needs.
