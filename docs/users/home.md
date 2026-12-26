# Home

The first page of a portal shows a visitor what the portal holds, and shows you your own work once you sign in.

What you see depends on whether you are signed in. A visitor sees a landing page that introduces the portal and leads into its public records. A signed-in person sees a dashboard with their own datasets, their projects and the places to start something new.

## Where to find it

Open the portal's address, or choose **Home** in the navigation menu. After you sign in, the portal brings you here. The footer of the landing page links to the same places as the navigation menu, so a visitor can reach every public list from it.

## The landing page

The landing page has no sidebar and no navigation bar, so the welcome section is the first thing on screen. Each section below it appears only when the portal has something to put in it, except the API section and the closing section, which always appear.

### Welcome

The welcome section fills the first screen. It shows:

- a short line above the heading, **Research data portal** unless the portal words it differently
- the heading, **Welcome to** followed by the portal's name unless the portal words it differently
- a sentence under the heading that says what the portal is for
- the portal's logo above the heading, when the portal has no background picture
- the **Browse datasets** and **Explore projects** buttons
- a line under the buttons with **New here?**, the **Create account** link and the **Sign in** link

The **New here?** line and **Create account** appear only when the portal lets people register. The link can still lead to a notice that registering is closed, because an administrator can close sign up in other ways. A portal's developers set the words and the picture in the [home page settings](../portal-developers/reference/home-page.md).

### Figures

A band with one count for each kind of record the portal holds: **Datasets**, **Samples**, **Measurements**, **People** and **Organizations**. A kind with a count of zero is left out, and when every count is zero the band does not appear. The dataset, sample and measurement counts include only what a visitor can open.

### Built by researchers

A section headed **Built by researchers, for researchers**, under a line that reads **About** and the portal's name. It shows the portal's description when it has one, the portal's keywords as badges, a line **Run by** with the name of the organization that runs the portal, and four points headed **Findable.**, **Accessible.**, **Interoperable.** and **Reusable.** The organization's name links to its website when it has one.

### Latest datasets

A section headed **Latest datasets**, under the line **Recently updated**. It shows up to three public datasets as cards, the most recently changed first, with a **Browse datasets** button below them. With no public dataset the section does not appear.

### Samples and measurements

A section headed **Samples and measurements**, with a **Samples** list and a **Measurements** list. Each row names a kind of sample or measurement the portal holds, gives a short description and shows how many records of that kind a visitor can open. A dash stands in for none. A row with a count links to the table of that kind, described in the [lists and search guide](lists-and-search.md). The five kinds with the most records are listed, and a last row reads **and** a number **more kinds** when there are others. A portal with no registered kind of sample or measurement leaves the section out.

### Community

A section headed **Developed and maintained by your research community**. It shows a **Meet the people** button for the [people list](community/people-list.md), an **Organizations** button for the [organizations list](community/organizations-list.md), a row of up to eight faces of the people credited on the most records with a count and a link to the full list, and up to six organizations credited on the most records, each linked to its page. When nobody is credited yet the section does not appear.

### New projects

A section headed **New projects**, under the line **Recently added**. It shows up to three public projects as cards, the most recently added first, with an **Explore projects** button below them. With no public project the section does not appear.

### Browse public data

A section headed **Browse public data via the API**. It shows an example request and an **API docs** button that opens the [API documentation](api/api-documentation.md).

### Closing section

When the portal lets people register, the closing section is headed **Add your data to** and the portal's name, and has the **Create account** and **Sign in** buttons. When it does not, it is headed **Sign in to contribute**, says that administrators create the accounts, and has a **Sign in** button.

### Footer

Three groups of links, then the copyright line with the name of the organization that runs the portal and a **Powered by FairDM** link:

- **Explore** holds **Projects**, **Datasets**, **People** and **Organizations**.
- **Resources** holds **API docs** and **User guide**.
- **Account** holds **Sign in**, and **Create account** when the portal lets people register.

## The dashboard

A signed-in person lands on a page titled **Dashboard** in the browser's title bar. It shows what you hold, what you may do with it, and where to start something new. On a wide screen the work sits in a main column and the community and tools in a column beside it. On a narrow screen the columns stack, with the work first.

### Greeting

The heading greets you by your first name, or by your full name when you have no first name, or by your email address when you have neither. It reads **Welcome,** and the name for a person who holds no dataset or project yet, and **Welcome back,** and the name for a person who holds at least one. The **Your public profile** button beside the heading opens your own profile as other people see it.

### Finish onboarding

A panel that appears only while something is left to do on your profile. It shows a progress bar that reads, for example, **2 of 4 done**, and one link for each step still open, each with a line saying why the step matters. It sits first in the side column on a wide screen and first on the page on a narrow one. Once you have claimed a profile that is waiting for a Community Manager, a second panel headed **Your profile is in review** says so and says you will get an email when it has been checked. Setting up a profile is taught in the [profiles guide](account/profiles.md).

### Start something new

Three choices side by side:

- **New project** opens the page that creates a project.
- **New dataset** opens the page that creates a dataset.
- **Import a file** opens a window headed **Import into which dataset?**. It lists the datasets you may edit, the most recently changed first, with their project when they have one. Type in **Find a dataset or project** to narrow the list, and choose a dataset to open its import page. When you may edit no dataset, the choice says that files are imported into a dataset and leads to the page that creates one. If nothing matches what you typed, the window reads **No dataset or project has that name.**

### Your datasets

A panel headed **Your datasets**, with a count of everything you hold. It lists the five datasets that changed most recently, whoever changed them, and has no link to the rest. Each row links to the dataset and shows:

- its state, **Published** for a dataset that is public and published, **Public** for one that is public but not published, and **Private** otherwise
- what you may do with it, **You manage it**, **You can edit it** or **You can view it**
- when it last changed
- how many samples and measurements it holds

A dataset you hold through a project is listed too. When you hold none, the panel explains what a dataset is and offers **Create a dataset**. When you hold some, a **New dataset** button sits at the head of the panel.

### Your projects

A panel headed **Your projects**, built like the datasets panel. A row shows **Public** or **Private**, your level, when the project last changed and how many datasets it holds. With none, the panel explains what a project is and offers **Start a project**. With some, a **New project** button sits at the head of the panel.

### Your organizations

A panel headed **Your organizations**. It lists the organizations you currently belong to, your primary one first, each with your role in it and a **Primary** mark where it applies. A membership that is pending or has ended is not listed. With none, the panel says that naming your organization puts it on your credit, and offers **Find your organization**.

### Tools

A panel headed **Tools** with up to four links: **API tokens** for scripts that read or add data, **API documentation** for every endpoint, **Account settings** for sign-in, email and security, and **Control room** for a superuser only. A link appears only when the portal provides that page.

## What you can do here

- [Create an account](account/your-account.md#creating-an-account) or [sign in](account/your-account.md#signing-in).
- [Create a project](projects/projects.md#create-a-project).
- [Create a dataset](datasets/datasets.md#create-a-dataset).
- [Import samples or measurements](datasets/importing-records.md) into a dataset you may edit.
- [Get an API token](api/api-tokens.md#get-a-token) or read the [API's documentation](api/api-documentation.md).
- Follow the [tutorial](tutorial/index.md) from the dashboard to your first public dataset.
