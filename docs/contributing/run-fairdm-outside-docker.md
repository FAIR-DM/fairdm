# Run FairDM outside Docker

You can run the development server and the tests with Python on your own machine, against the databases Docker starts. Do this when your editor or debugger needs the code to run outside a container.

## Before you start

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and the GDAL, GEOS and PROJ libraries that GeoDjango loads: `sudo apt install gdal-bin` on Debian and Ubuntu, `brew install gdal` on macOS. On Windows, use the [Docker setup](set-up-a-development-checkout.md) instead. If Django cannot find the libraries, set `GDAL_LIBRARY_PATH` and `GEOS_LIBRARY_PATH` to their full paths.

## Steps

1. Install the dependencies, including the development tools and the documentation build:

   ```bash
   uv sync --group docs
   ```

2. Start PostGIS and Redis only:

   ```bash
   docker compose up -d postgres redis
   ```

   `stack.development.env` already points a development portal at them, on `localhost:5432` and `localhost:6379`, which the compose file publishes on this machine only. To use a PostGIS server of your own, set `DATABASE_URL` or the `POSTGRES_*` variables, which take precedence over the file.

3. Name the development environment, so `manage.py` applies the development settings and reads `stack.development.env`. `manage.py` does not choose an environment, and without this it runs as production:

   ```bash
   export DJANGO_ENV=development
   ```

4. Apply the migrations and start the development server:

   ```bash
   uv run python manage.py migrate
   uv run python manage.py runserver
   ```

5. Run the tests and the checks the same way:

   ```bash
   uv run pytest
   uv run pre-commit run --all-files
   ```

## The result

The demo portal runs at <http://localhost:8000> from your own Python, and the tests run against the same databases as in Docker. `DJANGO_ENV=development` makes the development settings apply. The tests set it themselves.
