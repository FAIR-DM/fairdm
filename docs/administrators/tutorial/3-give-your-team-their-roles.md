# 3. Give your team their roles

You keep the superuser account for setting the portal up, and give the people who look after it day to day a role instead. A role gives each person exactly the rights their job needs.

In this part your colleague signs up, and you give them the Community Manager role, which looks after people, and yourself, as a person rather than the superuser, the Data Curator role, which looks after records. You finish with both of you on your portal's team page.

## Your colleague signs up

Ask your colleague to:

1. Open `https://cores.example.org/account-center/signup/`.
2. Enter their email address and a password twice, and send the form.
3. Enter the code the portal emails them.
4. Go through the steps that set up their profile, entering at least their name.

They are signed in to the portal from then on.

## Your own account

The superuser cannot be credited on records or listed on the team page, so do your own day-to-day work from an ordinary account. Sign up in the private window from part 2 with your own email address, the same way.

## Give the roles

1. In the administration interface, under **Community**, choose **Users**. The list shows your colleague, your new account and the superuser.
2. Choose your colleague's name.
3. In the **Permissions** section, type `Community` into **Groups** and choose **Community Manager**.
4. Choose **Save**.
5. Choose your own new account's name, give it **Data Curator** in the same way, and choose **Save**.

You see both people on the **Users** list. Choosing **Community Manager** under **By groups** on the right shows your colleague alone.

## See the result

Open the portal's team page:

```text
https://cores.example.org/community/team/
```

The page is headed **Portal Team**. It lists your account under **Data Curator** and your colleague under **Community Manager**.

Your colleague can now sign in to the administration interface and finds **Community** there, with **Users**, **Organizations** and **Affiliations**, and nothing else. What each role holds, and why, is in [Portal roles](../guides/portal-roles.md).

In [part 4](4-publish-the-terms-of-use.md), you publish the terms everyone agrees to.
