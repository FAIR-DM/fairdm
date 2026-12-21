# Set up a development checkout

A checkout of FairDM runs as a demo portal in Docker, with your edits reloading as you save. In a few minutes you have the portal, its data and its tests running on your machine.

## Before you start

You need:

- [Git](https://git-scm.com/) and a GitHub account.
- [Docker](https://docs.docker.com/get-started/get-docker/) with Compose. The development image holds Python, the GeoDjango libraries and every tool FairDM uses, so you install nothing else.
- Port 8000 free on your machine.

## 1. Clone your fork

1. Fork [FAIR-DM/fairdm](https://github.com/FAIR-DM/fairdm) on GitHub.
2. Clone your fork and add the main repository as `upstream`. `YOUR-USERNAME` is your GitHub user name.

   ```bash
   git clone https://github.com/YOUR-USERNAME/fairdm.git
   cd fairdm
   git remote add upstream https://github.com/FAIR-DM/fairdm.git
   ```

You have a `fairdm` folder with the framework's code, the `demo` application and the tests.

## 2. Start the portal

```bash
docker compose up
```

Compose builds the development image and starts PostGIS, Redis, a Celery worker and the development server, with your checkout mounted at `/app`. The first start installs the locked dependencies, which takes a few minutes. On Linux the container runs as user id 1000. If yours differs, add `user: "<your id>:<your group id>"` to the `django` and `celeryworker` services in a `docker-compose.override.yml`.

Open <http://localhost:8000>. You see the demo portal's home page.

## 3. Add some data

In a second terminal, fill the demo portal with projects, datasets, samples and measurements:

```bash
docker compose exec django python manage.py seed_overviews
```

Sign in at <http://localhost:8000/account-center/login/> as `super.user@example.com` with the password `password`. The projects, datasets, samples and measurements the command made are in the menu.

## 4. Run the tests

```bash
docker compose run --rm --no-deps django sh -c "uv sync --locked && pytest"
```

The suite runs in the same image as the `Test suite` workflow on GitHub, and ends with every test passing.

## 5. Make an edit

Open `demo/templates/fairdm/landing.html`. Change the heading's `title="The records here are examples"` to `title="My first change"` and save. The development server picks up the change, and the home page shows the new heading when you reload it at <http://localhost:8000>.

Change the heading back before you start on real work.

## Next steps

- [Make a change and open a pull request](make-a-change.md) takes a change from a branch to review.
- [Running the tests](testing/index.md) covers running part of the suite and its coverage.
- The [Framework](../framework/index.md) section describes how FairDM works.
