# Set up the portal

A FairDM portal starts as a folder with four short files, and Docker runs it with everything it needs. At the end of this page your portal's home page opens in your browser. This tutorial writes each file by hand so you see what it does. To start a portal you mean to run, generate it from the portal template instead, as [How to create a portal from the portal template](../how-to/settings-and-deployment/create-a-portal-from-the-portal-template.md) shows.

`yourportal` is a placeholder for your portal's name. Keep it for this tutorial, so that every command works as written. Run every command from the `yourportal` folder you create in the first step.

## Describe the containers

1. Create the folder and open it.

   ```bash
   mkdir yourportal
   cd yourportal
   ```

2. Create a file named `compose.yaml` in the folder, with this content.

   ```yaml
   name: yourportal

   services:
     postgres:
       image: postgis/postgis:17-3.5
       environment:
         POSTGRES_PASSWORD: postgres
         POSTGRES_DB: yourportal
       volumes:
         - postgres:/var/lib/postgresql/data
       healthcheck:
         test: ["CMD-SHELL", "pg_isready -U postgres"]
         interval: 5s
         retries: 20

     django:
       image: ghcr.io/fair-dm/fairdm:1.1.0-dev
       depends_on:
         postgres:
           condition: service_healthy
       environment:
         POSTGRES_HOST: postgres
         POSTGRES_PASSWORD: postgres
         POSTGRES_DB: yourportal
         DJANGO_SITE_NAME: Rock Portal
       volumes:
         - ./:/app
         - venv:/opt/venv
       ports:
         - "8000:8000"
       command: python manage.py runserver 0.0.0.0:8000

   volumes:
     postgres:
     venv:
   ```

   The `postgres` service runs the portal's database, and the `django` service runs the portal on FairDM's [development image](../../framework/reference/settings-and-deployment/container-images.md). `DJANGO_SITE_NAME` is the [name your portal shows](../../framework/reference/settings-and-deployment/settings.md#django_site_name).

## Install FairDM

1. Create a file named `pyproject.toml`, with this content.

   ```toml
   [project]
   name = "yourportal"
   version = "0.1.0"
   requires-python = ">=3.13"
   dependencies = ["fairdm"]
   ```

2. Install FairDM.

   ```bash
   docker compose run --rm django uv sync
   ```

   The first run downloads the two images and starts the database, which takes a few minutes. The command ends with a list of the installed packages, and one line of it begins `+ fairdm==`. A new file, `uv.lock`, records the version of each package.

## Create the settings

1. Create the portal's settings files, in a folder named `config`.

   ```bash
   docker compose run --rm django django-admin startproject config .
   ```

   The folder now holds `manage.py` and a `config` folder.

2. Open `config/settings.py` and replace everything in it with these lines. One call to `fairdm.setup()` gives the portal [its whole configuration](../../framework/explanation/portal-settings.md).

   ```python
   """Settings for yourportal."""

   import fairdm

   fairdm.setup()
   ```

3. Open `config/urls.py` and replace everything in it with these lines, which give the portal FairDM's pages.

   ```python
   """URL configuration for yourportal."""

   from django.urls import include, path

   urlpatterns = [
       path("", include("fairdm.conf.urls")),
   ]
   ```

## Fill the database

1. Create the database tables.

   ```bash
   docker compose run --rm django python manage.py migrate
   ```

   The command prints a warning that `REDIS_URL` is not set, then a line ending in `OK` for each set of tables it creates. The warning comes before every command that runs the portal's code, and it does not stop the portal.

2. Load the [controlled vocabularies](../../about/standards.md) that FairDM's fields draw their terms from.

   ```bash
   docker compose run --rm django python manage.py sync_vocabularies
   ```

   The command first prints warnings that the vocabularies have not been loaded yet. Then, for each of the five vocabularies, it prints its address and the number of records it created.

3. Add the licences a dataset can carry.

   ```bash
   docker compose run --rm django python manage.py seed_licenses
   ```

   The command prints warnings that a vocabulary collection does not exist, and ends with `Created licence 'CC0 1.0'.` Those warnings come before every command from now on, and they do not stop the portal.

## Start the portal

1. Start the portal.

   ```bash
   docker compose up --detach django
   ```

   The last line of the output names `yourportal-django-1` and says `Started`.

2. Open <http://localhost:8000>. The portal takes up to a minute to start, so reload the page if it does not open at first.

The home page is headed **Welcome to Rock Portal**. Your portal is running, with no types and no records yet.
