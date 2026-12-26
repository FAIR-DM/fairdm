# Rebuild the stylesheet

Every FairDM page loads `fairdm/static/css/fairdm-tailwind.css`, a Tailwind and daisyUI build of FairDM's templates and of the stylesheets that django-mvp, django-mvp-forms, django-mvp-tables and django-literature name for a project's build. The file is committed and ships in the wheel, so a portal built on FairDM needs no build tooling. It takes the place of django-mvp's prebuilt stylesheet, which has no rules for tables or for django-literature's pages.

Rebuild it when a change writes a Tailwind or daisyUI class that the stylesheet doesn't have yet, and when an update to one of those packages changes its stylesheet. FairDM's own rules, the ones that are not Tailwind utilities, go in `fairdm/static/css/fairdm.css`, which needs no build.

## Before you start

You need Node.js 22 or later and a checkout that [runs outside Docker](run-fairdm-outside-docker.md), because the build reads the installed packages from the project's environment.

## Steps

1. Install the pinned Tailwind and daisyUI toolchain from `package-lock.json`:

   ```bash
   npm ci
   ```

2. Build the stylesheet:

   ```bash
   DJANGO_ENV=development uv run python manage.py mvp_tailwind build --minify
   ```

   The command writes `tailwind/_apps.css`, which imports each installed app's stylesheet from its path on your machine and is not committed. It then builds `tailwind/fairdm.css` into `fairdm/static/css/fairdm-tailwind.css`.

3. Commit `fairdm/static/css/fairdm-tailwind.css` with the change that needed it.

Two builds from the same sources can differ byte for byte, so a diff of the stylesheet that changes nothing else is expected, and CI doesn't compare your file with a fresh build.
