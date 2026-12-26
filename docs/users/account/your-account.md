# Your account

Your account is the private side of you on a portal: how you sign in, where the portal writes to you and which identifiers it may publish with your name.

A portal keeps your account apart from your profile. The account holds what only you and the portal's staff should see, such as your email addresses and password. The [profile](profiles.md) is the public page that your credits hang from. Each portal has its own accounts, so you create one on every portal you use.

## Creating an account

You need an email address you can read, because the portal sends a code to it.

1. Select **Create account** on the [Home](../home.md) screen. The [Create your account](create-your-account.md) screen opens.
2. Type your address in **Email**.
3. Type a password in **Password** and again in **Password (again)**. The portal refuses a password that is too short, too common, all digits or too like your other details.
4. Type your given name in **First name** and your family name in **Last name**.
5. Select **Sign Up**.
6. Open the email the portal sent you, then type the code from it on the page that appears. Check your spam folder if it does not arrive.

Once the code is accepted you are signed in, and the portal takes you through [setting up your profile](profiles.md#setting-up-your-profile).

A portal that has closed sign up shows **Sign Up Closed** in place of the form. Its administrators create accounts for the people who need them.

### Signing up with ORCID

If you have an ORCID iD, you can skip the password. Select **ORCID** under the form and, on the page headed **Sign In Via ORCID**, select **Continue**. Sign in at ORCID and let the portal read your iD.

ORCID never shares your email address, so the portal then shows a page headed **Sign Up**. Check your **Display name**, type your email address and select **Sign Up**. The code goes to that address, as above. Your iD lands on your profile, and any profile already made for you under that iD [becomes yours](profiles.md#claiming-a-profile).

### Coming from an invitation

Someone who credited you on a record before you joined may have the portal email you an invitation. Its link opens a page that lists the records you are credited on, and it asks which answer fits:

- **This is me: set up my account** opens the sign up form with your address already confirmed. You choose a password and go straight on to your profile, with no code to enter.
- **This isn't me** tells the portal the message reached the wrong person.
- **Don't list me** asks a Community Manager to hide your name. You choose a reason and may add a note.

A portal that accepts accounts by invitation only still lets you set up your account this way.

## Signing in

Select **Sign in** on the [Home](../home.md) screen, type your email and password on the [Sign in](sign-in.md) screen, then select **Sign In**. Tick **Remember Me** to stay signed in on that browser. If you forget your password, select **Forgot your password?** and follow the email.

To sign in with ORCID instead, select **ORCID** under the form. This works once an ORCID iD is linked to your account, or when the iD matches a profile nobody has claimed yet.

A page that needs you signed in sends you to the sign in screen and brings you back afterwards. Without such a page, you arrive on the Home screen, where your **Dashboard** lists your projects and datasets.

## The Account Center

The [Account Center](account-center.md) collects everything about your account in one place. Open the menu at the foot of the sidebar, where your photo and name are, and choose **Account Center**. Each card on the screen opens one subject, and a sidebar lists the same subjects on every page of the Account Center.

Your public profile is not part of it. You [change that](profiles.md#editing-your-profile) on the Edit profile screen.

### Email addresses

Select the **Email** card. You can add an address, confirm it, choose the main one that the portal writes to, and remove one. By default an account holds up to four addresses.

Confirm an address that belongs to your organization. When the portal sees that it is at your organization's domain, it treats you as working there, and it can find records that credit you under that address.

### Password

Select the **Password** card to change your password. If you signed up with ORCID and have no password, the same card lets you set one.

### Other cards

**Connected accounts** lists the other accounts you sign in with and lets you connect or remove one. **Two-factor authentication** adds a second step to signing in. **Sessions** shows the browsers signed in to your account and lets you sign out the others. **Preferences** sets your timezone and language. A portal can add cards of its own. The **API tokens** card appears only when the portal lets you hold tokens, which let [your scripts act for you](../api/api-tokens.md).

## Linking your identity

The [Your identity](your-identity.md) screen shows who the portal thinks you are. Open it from **Your identity** in the sidebar, under **Identity**. It shows your ORCID iD, the ways you sign in, your email addresses and the other identifiers that go out with your name.

### Link your ORCID iD

An ORCID iD tells readers which records are yours, even when another researcher shares your name. It also lets the portal join any profile that holds your iD to your account on the spot.

1. On the **ORCID iD** card, select **Sign in to ORCID to link it**.
2. Sign in at ORCID and let the portal read your iD.

You return to the screen, where the card shows your iD and the date you linked it. You never type the iD. Signing in to ORCID is the proof that it is yours. If you have none, **No ORCID iD? Register for free** opens ORCID's own registration. A portal without an ORCID application says that ORCID cannot be linked, and the card offers no sign in.

To remove the link, select **Unlink** on the card, which opens the connected accounts page.

### Add other identifiers

You can also publish a ResearcherID and an ISNI beside your ORCID iD. Add one only if you already hold it.

1. On the **Other identifiers** card, select **Add an identifier** and choose its kind.
2. Type the value. A ResearcherID looks like `A-1234-2008`. An ISNI has sixteen digits and may end in X, with or without spaces.
3. Select **Save identifiers**.

A value in the wrong format, or one that another profile already holds, is marked beside its row. Nothing is saved until every row is right, and what you typed stays in place. Select **Remove this identifier** on a row to drop it.
