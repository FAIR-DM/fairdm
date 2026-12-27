# 3. Give your team their roles

You keep the superuser account for setting your portal up, and give the people who look after it day to day a role instead. A role gives each person the rights their job needs and no more.

In this part your colleague signs up and you give them the Community Manager role, which looks after people. You give yourself, with an ordinary account, the Data Curator role, which looks after records. You finish with both of you on your portal's team page.

## Your colleague signs up

Ask your colleague to:

1. Open `https://cores.example.org/account-center/signup/`.
2. Enter their email address, first name, last name and a password twice, and choose **Sign Up**.
3. Enter the code the portal emails them.
4. On the first step of the profile set-up, check their name and choose **Continue**.
5. Choose **Finish later** on the steps after it.

They are signed in to the portal from then on.

## Your own account

The superuser is left out of your portal's lists of people, so you do your own day-to-day work from an ordinary account. Sign up in the private window from part 2 with your own email address, the same way.

## Give the roles

1. In the administration interface, under **Community**, choose **Users**. The list shows your colleague, your new account and the superuser, each with a **First name**, **Last name** and **Email address**.
2. Choose your colleague's first name.
3. In the **Permissions** section, type `Community` into **Groups** and choose **Community Manager**.
4. Choose **Save**. You see the message "The user “Kari Lund” was changed successfully.", with your colleague's name.
5. Choose your own account's first name, give it **Data Curator** in the same way, and choose **Save**.

Choosing **Community Manager** under **By groups** on the right shows your colleague alone.

## See the result

Open the portal's team page:

```text
https://cores.example.org/community/team/
```

The page is headed "Portal Team". It lists your account under **Data Curator** and your colleague under **Community Manager**.

Your colleague can now sign in to the administration interface. They find **Community** there, with **Affiliations**, **Organizations** and **Users**, and no other section. What each role holds is in [Portal roles](../guides/portal-roles.md).

In [part 4](4-publish-the-terms-of-use.md), you publish the terms everyone agrees to.
