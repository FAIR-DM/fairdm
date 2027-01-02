### Changed

- The container image's `worker` and `beat` commands run FairDM's Celery app, `fairdm.conf.celery`, unless `CELERY_APP` names another. The default was the portal's `config` package, which worked only where it exposed FairDM's app.

### Fixed

- A production portal refuses to start while it is still called "FairDM Demo", the name FairDM gives when `DJANGO_SITE_NAME` is not set (`fairdm.E007`). Every email was sent in that name.
- The README's Quick Start points to the tutorial for building a portal, and its example, feature list and development commands describe FairDM as it is.
