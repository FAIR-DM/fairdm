# The FairDM base images. Neither contains FairDM or any portal code: a portal installs its own
# locked dependencies. Build from the repository root.
#
#   docker build -f docker/Dockerfile --target runtime     -t fairdm:runtime .
#   docker build -f docker/Dockerfile --target development -t fairdm:development .

FROM python:3.15-slim AS runtime

ARG VERSION=dev

LABEL org.opencontainers.image.title="FairDM" \
      org.opencontainers.image.description="Base image for portals built on FairDM" \
      org.opencontainers.image.source="https://github.com/FAIR-DM/fairdm" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.version="${VERSION}"

# GDAL, GEOS and PROJ come with libgdal36, the library without gdal-bin's tools and Python 3.
# Debian's ldconfig cache lets Django find them with no library path set. tini is the init
# process, so it reaps children and passes signals on to the entrypoint.
RUN apt-get update \
    && apt-get install --yes --no-install-recommends gnupg libgdal36 libpq5 postgresql-client-17 tini \
    && rm -rf /var/lib/apt/lists/*

# The user owns only what the portal writes: the collected static files, uploaded media and the
# backups. The code, the environment and the start steps belong to root and are read-only to it.
RUN groupadd --gid 1000 fairdm \
    && useradd --uid 1000 --gid fairdm --create-home fairdm \
    && mkdir -p /app/static /app/media /opt/venv /docker-entrypoint.d /var/lib/fairdm/backups \
    && chown -R fairdm:fairdm /app/static /app/media /var/lib/fairdm

COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /usr/local/bin/uv

# uv installs everything, so pip is never used. Removing it also removes the old copies of
# msgpack, urllib3 and setuptools bundled inside it, which have known vulnerabilities.
RUN python -m pip uninstall --yes --root-user-action=ignore pip

# The environment lives outside /app, so a source tree mounted at /app never hides it.
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8000 \
    DJANGO_ENV=production \
    BACKUP_DIR=/var/lib/fairdm/backups \
    DJANGO_SETTINGS_MODULE=config.settings

COPY --chmod=755 docker/entrypoint.sh /usr/local/bin/fairdm-entrypoint

WORKDIR /app
USER fairdm
EXPOSE 8000

# Meaningful for the web command only. A container that runs the worker or beat disables it, as the
# compose files do.
HEALTHCHECK --interval=30s --timeout=15s --start-period=300s --retries=3 \
    CMD ["python", "-c", "import os, urllib.request as r; r.urlopen(r.Request('http://localhost:' + os.environ.get('PORT', '8000') + '/', headers={'Host': os.environ.get('DJANGO_SITE_DOMAIN') or 'localhost', 'X-Forwarded-Proto': 'https'}), timeout=10)"]

ENTRYPOINT ["tini", "--", "fairdm-entrypoint"]
CMD ["web"]


FROM runtime AS development

USER root
RUN apt-get update \
    && apt-get install --yes --no-install-recommends build-essential libpq-dev git \
    && rm -rf /var/lib/apt/lists/*

# uv installs the portal's dependencies into the environment, which a volume mounted at /opt/venv
# starts from, so the user must own it here and nowhere else.
RUN chown fairdm:fairdm /app /opt/venv

ENV DJANGO_ENV=development

USER fairdm
