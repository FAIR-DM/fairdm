# 2. Open the portal to sign-ups

Your new portal accepts no sign-ups until you decide it should. You turn one switch to let people make accounts for themselves.

In this part you turn on the `allow_signup` switch, which is off on a new portal, and check the sign-up form from a visitor's side. You finish with the form open to anyone who visits.

## See it closed

Open a private window in your browser, so you visit as someone who is not signed in, and go to the sign-up page:

```text
https://cores.example.org/account-center/signup/
```

The page is headed **Sign Up Closed** and reads "We are sorry, but the sign up is currently closed." Leave the window open.

## Turn the switch on

1. In the administration interface, under **django-waffle**, choose **Switches**.
2. Choose `allow_signup`. Visiting the sign-up page created it, switched off.
3. Tick **Active**.
4. Choose **Save**.

You see `allow_signup` in the list with a tick under **Active**.

## See the result

Reload the sign-up page in the private window. It now shows a form asking for an email address and a password.

From now on your portal accepts sign-ups from anyone. If your portal serves a known group, you can take only the people you invite instead, as [Accounts and signup](../guides/accounts-and-signup.md#who-may-sign-up) describes.

In [part 3](3-give-your-team-their-roles.md), your colleague signs up and you give them a role.
