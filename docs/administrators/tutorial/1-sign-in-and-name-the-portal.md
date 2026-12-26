# 1. Sign in and name the portal

Your portal introduces itself on every page, and a new one still uses the name it was generated with. You start by giving it the name your community knows it by.

In this part you sign in to the administration interface, save your portal's name and description in its identity, and set the site record that every citation names as publisher. You finish with the name in your portal's header.

## Sign in

1. Open the administration interface at the portal's address followed by `/admin/`:

   ```text
   https://cores.example.org/admin/
   ```

2. Enter the superuser's email address and password, and choose **Log in**.

The home page of the administration interface lists its sections, from **Accounts** to **User Sessions**, and is headed **Portal Administration**. Every section is listed because a superuser may open everything.

## Name the portal

1. Under **Identity**, choose **Portal Identity**. The form opens straight away, because a portal has one identity.
2. Under **Portal Identity**, enter:

   | Field | Value |
   |---|---|
   | Name | `Sediment Cores` |
   | Short Name | `Cores` |
   | Description | `Sediment cores from lakes and coastal seas, sampled down to the centimetre.` |

3. Choose **Save**.

From the next page on, you see the administration interface headed **Sediment Cores**. You can write the name and the description in each language your portal offers, and add the logos on the same form, as [Portal identity](../guides/portal-identity.md) describes.

## Name the publisher

Every citation and every metadata record the portal writes names a publisher, which comes from the site record. A new portal's site is still called `example.com`.

1. Go back to the home page of the administration interface, and under **Sites**, choose **Sites**.
2. Choose `example.com`.
3. Enter `cores.example.org` as the **Domain name** and `Sediment Cores` as the **Display name**.
4. Choose **Save**.

You now see `cores.example.org` in the list, with the display name **Sediment Cores**.

## See the result

Open the portal's home page, `https://cores.example.org/`. Its header shows **Sediment Cores**, and the home page's about section reads "Sediment cores from lakes and coastal seas, sampled down to the centimetre."

In [part 2](2-open-the-portal-to-sign-ups.md), you let people make accounts.
