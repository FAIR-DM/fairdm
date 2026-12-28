# 1. Sign in and name the portal

A new portal still carries the name it was generated with, so the first thing you do is give it the name your community knows.

In this part you sign in to the administration interface, save your portal's name and description, and set the site record that every citation names as its publisher. You finish with your portal's name on its home page.

## Sign in

1. Open the administration interface at the portal's address followed by `/admin/`:

   ```text
   https://cores.example.org/admin/
   ```

2. Enter the superuser's email address and password, and choose **Log in**.

You land on a page headed "Portal Administration", with a section for each part of your portal. You see every section because a superuser may open everything.

## Name the portal

1. Under **Identity**, choose **Portal Identity**. The form opens straight away, because a portal has one identity.
2. Under **Portal Identity**, enter:

   | Field | Value |
   |---|---|
   | Name | `Sediment Cores` |
   | Short Name | `Cores` |
   | Description | `Sediment cores from lakes and coastal seas, sampled down to the centimetre.` |

3. Choose **Save**.

You return to the home page of the administration interface with the message "The Portal Identity “Portal Identity” was changed successfully.", and every page is now headed "Sediment Cores". You can write the name and the description in each language your portal offers, and add the logos on the same form, as [Portal identity](../guides/portal-identity.md) describes.

## Name the publisher

Every citation and every metadata record your portal writes names a publisher, which comes from the site record. On a new portal the site is still called `example.com`.

1. Go back to the home page of the administration interface, and under **Sites**, choose **Sites**.
2. Choose `example.com`.
3. Enter `cores.example.org` as the **Domain name** and `Sediment Cores` as the **Display name**.
4. Choose **Save**.

You see the message "The site “cores.example.org” was changed successfully.", and the list shows `cores.example.org` with the display name **Sediment Cores**.

## See the result

Open your portal's home page, `https://cores.example.org/`, in a private window so you see it as a visitor does. It reads "Welcome to Sediment Cores", and its about section reads "Sediment cores from lakes and coastal seas, sampled down to the centimetre."

In [part 2](2-open-the-portal-to-sign-ups.md), you let people make accounts.
