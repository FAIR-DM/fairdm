# The portal's production image, built on FairDM's base images. Build from the portal's root:
#
#   docker build -t my-portal .
#
# FAIRDM_IMAGE_VERSION is the version of the base images, which is not FairDM's version. Its
# default is the version the portal's FairDM declares in [tool.fairdm.platform], and
# `copier update` moves it with FairDM.
ARG FAIRDM_IMAGE=ghcr.io/fair-dm/fairdm
ARG FAIRDM_IMAGE_VERSION=1.1.0

# Install the locked dependencies on the development image, which has git and a compiler.
FROM ${FAIRDM_IMAGE}:${FAIRDM_IMAGE_VERSION}-dev AS build
COPY --chown=fairdm:fairdm pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-install-project
COPY --chown=fairdm:fairdm . .
RUN uv sync --locked --no-dev --no-editable

# Run on the runtime image, which has neither. The code and the environment stay owned by root,
# so a flaw in the portal cannot rewrite them.
FROM ${FAIRDM_IMAGE}:${FAIRDM_IMAGE_VERSION}
COPY --from=build /opt/venv /opt/venv
COPY . /app
COPY --chmod=755 docker-entrypoint.d/ /docker-entrypoint.d/
