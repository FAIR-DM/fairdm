# Technology and maintenance

What FairDM is built on, how a portal is run and kept safe, and who maintains the framework.
This page may grow into a section of its own.

## Built on established tools

- Python and Django, PostgreSQL with PostGIS, Redis and Celery.
- Why widely used, long-lived open-source tools: support, security fixes, people who know them.

## How a portal is put together

- The framework, the portal built on it, and the addons the portal installs.
- What a portal's own code contains.

## The interface

- Pages rendered on the server, styled with Tailwind CSS and daisyUI.
- No frontend work needed for a working portal.

## Running a portal

- Container images and the stack FairDM ships for production.
- Settings that refuse to start a production portal with an unsafe configuration.
- Error tracking and a control room for the portal's services.

## Keeping a community's data safe

### Backups

- The database and uploaded files are backed up on a schedule, weekly by default.
- A set number of backups is kept, and older ones are removed.

### Where backups are stored

- On the server's disk or in S3-compatible object storage.
- A bucket of their own, separate from the portal's files, and copies kept off the server.

### Encryption

- A production portal encrypts every backup and refuses to start without a key.
- The portal holds only the public key, so a stolen backup can't be read, and the private key
  is kept apart from the server.

### Restoring

- Restoring a portal from a backup, and testing that it works.

### Security

- Secure defaults, security releases of the tools FairDM is built on, and keeping a portal up to
  date.

## How FairDM is developed

- Open source under the MIT licence.
- Tests and continuous integration on every change. Releases on PyPI.
- Decisions recorded as architecture decision records.
- The companion packages FairDM is built from.

## Status and direction

- The current version and the path to 1.0.
- Links to the goals and the [roadmap](../ROADMAP.md).

## Who maintains FairDM

- Developed and maintained at the GFZ Helmholtz Centre for Geosciences in Potsdam.
- The maintainers.
- Funding.

## Getting involved

- Reporting issues, contributing code and documentation. See
  [Contributing](../contributing/index.md).
