# 2. Open the portal to sign-ups

A new portal accepts no sign-ups until you decide it should, and you decide with one switch.

In this part you turn on the `allow_signup` switch and check the sign-up page as a visitor sees it. You finish with the sign-up form open to anyone who visits.

## See it closed

Open a private window in your browser, so you visit as someone who is not signed in, and go to the sign-up page:

```text
https://cores.example.org/account-center/signup/
```

The page is headed "Sign Up Closed" and reads "We are sorry, but the sign up is currently closed." Leave the window open.

## Turn the switch on

1. In the administration interface, under **django-waffle**, choose **Switches**.
2. Choose `allow_signup`. Visiting the sign-up page created it, switched off.
3. Tick **Active**.
4. Choose **Save**.

You see the message "The Switch “allow_signup” was changed successfully.", and the list shows `allow_signup` with a tick under **Active**.

## See the result

Reload the sign-up page in the private window. It is now headed "Create your account", with the fields **Email**, **First name**, **Last name**, **Password** and **Password (again)**, and a **Sign Up** button.

Your portal now accepts sign-ups from anyone. If it serves a known group, you can take only the people you invite instead, as [Accounts and signup](../guides/accounts-and-signup.md#who-may-sign-up) describes.

In [part 3](3-give-your-team-their-roles.md), your colleague signs up and you give them a role.
