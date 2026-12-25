#!/usr/bin/env bash
# Generates a portal from the portal template in this checkout, builds its production image with
# the template's Dockerfile, starts the template's production stack with the bundled SeaweedFS as
# its bucket, and checks the stack serves the portal and stores files and backups in the bucket.
#
#   docker/portal-template-test.sh [RUNTIME_IMAGE DEVELOPMENT_IMAGE]
#
# The portal is built on the two base images given, by default the published images of the version
# [tool.fairdm.platform] declares, and runs the FairDM of this checkout, built as a wheel, rather
# than the release its pin names.
#
#   HTTP_PORT, HTTPS_PORT  where the stack's proxy listens on this machine (default: 80 and 443)
#   KEEP_STACK=1           leave the stack running and print how to stop it
#   DOCKER                 the docker command (default: docker)
#
# Both images are built with the Docker engine's own builder, which sees the images in the engine's
# store; a builder set up by Buildx does not. Needs uv, git and curl. Each check prints one line.
# The script stops at the first failure.

set -euo pipefail

repository=$(cd "$(dirname "$0")/.." && pwd)
docker=${DOCKER:-docker}
http_port=${HTTP_PORT:-80}
https_port=${HTTPS_PORT:-443}
platform_image=$(python3 -c "import sys, tomllib; print(tomllib.load(open(sys.argv[1], 'rb'))['tool']['fairdm']['platform']['image'])" "$repository/pyproject.toml")
# The Copier that FairDM's own tests run, from uv.lock.
copier_version=$(python3 -c "
import sys, tomllib
print(next(p['version'] for p in tomllib.load(open(sys.argv[1], 'rb'))['package'] if p['name'] == 'copier'))
" "$repository/uv.lock")
runtime_image=${1:-ghcr.io/fair-dm/fairdm:$platform_image}
development_image=${2:-ghcr.io/fair-dm/fairdm:$platform_image-dev}

work=$(mktemp -d)
portal=$work/portal
project=fairdm-template-$$
ci_image=fairdm-template-ci-$$
domain=portal.localhost

pass() { echo "ok   $1"; }

compose() { (cd "$portal" && "$docker" compose --project-name "$project" "$@"); }

fail() {
    echo "FAIL $1" >&2
    if [ -n "${2:-}" ]; then
        echo "---- last log lines of $2" >&2
        compose logs --tail 40 "$2" >&2 2>&1 || true
    fi
    exit 1
}

cleanup() {
    if [ "${KEEP_STACK:-}" = "1" ] && [ -d "$portal" ]; then
        echo "the stack is still running; stop it with:"
        echo "  cd $portal && $docker compose --project-name $project down --volumes"
        return
    fi
    [ -d "$portal" ] && compose down --volumes --remove-orphans >/dev/null 2>&1 || true
    "$docker" rm --force "$ci_image-lock" >/dev/null 2>&1 || true
    "$docker" image rm --force "$ci_image:base" "$ci_image:base-dev" "$ci_image:portal" \
        >/dev/null 2>&1 || true
    rm -rf "$work"
}
trap cleanup EXIT

# --- Generate and build ---------------------------------------------------------------------

# This checkout is usually not a release, and its nearest tag may be an image release
# (image-v<version>), so the template is given the last FairDM release to pin. The pin is replaced
# with this checkout's wheel below.
last_release=$(git -C "$repository" describe --tags --abbrev=0 --match 'v[0-9]*' 2>/dev/null) \
    || fail "no FairDM release tag in $repository; check it out with its tags"
uvx --quiet --from "copier==$copier_version" copier copy --quiet --trust --skip-tasks --defaults \
    --vcs-ref HEAD \
    --data fairdm_version="${last_release#v}" \
    --data portal_name="Template Check" \
    --data package_name=template_check \
    --data domain="$domain" \
    --data github_owner=example-group \
    "$repository" "$portal" >/dev/null \
    || fail "the template did not generate a portal"
pass "the template generated a portal"

# The portal installs this checkout's FairDM: a wheel, in a copy of the development image that
# holds it at /wheels, which the template's Dockerfile builds on as it would on the published one.
uv build --quiet --wheel --out-dir "$work/wheels" "$repository" >/dev/null \
    || fail "FairDM did not build as a wheel"
wheel=$(basename "$work"/wheels/fairdm-*.whl)
printf 'FROM %s\nCOPY wheels/ /wheels/\n' "$development_image" \
    | "$docker" buildx build --builder default --load --quiet --tag "$ci_image:base-dev" --file - "$work" >/dev/null \
    || fail "the development image did not take the wheel"
"$docker" tag "$runtime_image" "$ci_image:base"

sed -i 's/"fairdm==[^"]*"/"fairdm"/' "$portal/pyproject.toml"
printf 'fairdm = { path = "/wheels/%s" }\n' "$wheel" >>"$portal/pyproject.toml"
grep -q '^\[tool.uv.sources\]' "$portal/pyproject.toml" || fail "no [tool.uv.sources] table to add the wheel to"
python3 - "$portal/pyproject.toml" <<'PY'
import sys
path = sys.argv[1]
lines = open(path).read().splitlines(keepends=True)
wheel_line = lines.pop()
index = next(i for i, line in enumerate(lines) if line.strip() == "[tool.uv.sources]")
lines.insert(index + 1, wheel_line)
open(path, "w").write("".join(lines))
PY

# Locked inside the image, where the wheel's path exists. Copied rather than mounted, because
# Docker Desktop cannot mount a path from the WSL filesystem.
"$docker" create --name "$ci_image-lock" --user root --workdir /portal "$ci_image:base-dev" \
    uv lock --quiet >/dev/null
"$docker" cp "$portal/." "$ci_image-lock:/portal" >/dev/null
"$docker" start --attach "$ci_image-lock" >/dev/null || fail "the portal's dependencies did not lock"
"$docker" cp "$ci_image-lock:/portal/uv.lock" "$portal/uv.lock" >/dev/null
pass "the portal locked its dependencies with this checkout's FairDM"

"$docker" buildx build --builder default --load --quiet \
    --build-arg FAIRDM_IMAGE="$ci_image" --build-arg FAIRDM_IMAGE_VERSION=base \
    --tag "$ci_image:portal" "$portal" >/dev/null \
    || fail "the portal's production image did not build"
pass "the portal's production image built from the template's Dockerfile"

# --- Start the production stack -------------------------------------------------------------

random() { head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n'; }
# On one line with \n for each line break, the backslashes doubled for sed.
backup_key=$(awk 'BEGIN { ORS = "\\\\n" } { print }' "$repository/tests/backup-public-key.asc")

# Everything comes from the generated .env.example, with the values a server would fill in.
sed \
    -e "s|^COMPOSE_FILE=.*|COMPOSE_FILE=compose.production.yaml:compose.ports.yaml|" \
    -e "s|^COMPOSE_PROFILES=.*|COMPOSE_PROFILES=seaweedfs|" \
    -e "s|^PORTAL_IMAGE=.*|PORTAL_IMAGE=$ci_image|" \
    -e "s|^PORTAL_IMAGE_TAG=.*|PORTAL_IMAGE_TAG=portal|" \
    -e "s|^DJANGO_SECRET_KEY=.*|DJANGO_SECRET_KEY=$(random)$(random)|" \
    -e "s|^POSTGRES_PASSWORD=.*|POSTGRES_PASSWORD=$(random)|" \
    -e "s|^S3_ACCESS_KEY_ID=.*|S3_ACCESS_KEY_ID=$(random)|" \
    -e "s|^S3_SECRET_ACCESS_KEY=.*|S3_SECRET_ACCESS_KEY=$(random)|" \
    -e "s|^S3_ENDPOINT_URL=.*|S3_ENDPOINT_URL=http://seaweedfs:8333|" \
    -e "s|^S3_DOMAIN=.*|S3_DOMAIN=files.$domain|" \
    -e "s|^BACKUP_PUBLIC_KEY=.*|BACKUP_PUBLIC_KEY=$backup_key|" \
    -e "s|^EMAIL_HOST=.*|EMAIL_HOST=smtp.example.com|" \
    -e "s|^EMAIL_HOST_USER=.*|EMAIL_HOST_USER=|" \
    -e "s|^EMAIL_HOST_PASSWORD=.*|EMAIL_HOST_PASSWORD=|" \
    "$portal/.env.example" >"$portal/.env"
if grep -q '<' "$portal/.env"; then
    fail "a value in .env.example is still a placeholder: $(grep '<' "$portal/.env" | cut -d= -f1 | tr '\n' ' ')"
fi
# Only the ports the proxy listens on differ from the stack as shipped.
cat >"$portal/compose.ports.yaml" <<YAML
services:
  traefik:
    ports: !override
      - "$http_port:80"
      - "$https_port:443"
YAML

if ! compose up --detach --quiet-pull >"$portal/compose-up.log" 2>&1; then
    echo "---- output of compose up" >&2
    tail -n 40 "$portal/compose-up.log" >&2
    compose ps --all >&2 || true
    fail "the production stack did not start" django
fi
pass "the production stack started: $(compose ps --services | sort | tr '\n' ' ')"

waited=0
until [ "$("$docker" inspect --format '{{.State.Health.Status}}' "$(compose ps --quiet django)")" = "healthy" ]; do
    [ "$(compose ps --quiet --status running django)" ] || fail "the django container exited" django
    waited=$((waited + 5))
    [ "$waited" -lt 360 ] || fail "django was not healthy within 360 seconds" django
    sleep 5
done
pass "django migrated, collected static files and passed its health check"

# --- Check it ---------------------------------------------------------------------------------

url() { echo "--resolve $domain:$1:127.0.0.1 $2://$domain:$1/"; }

waited=0
until [ "$(curl --noproxy "*" --silent --insecure --output /dev/null --write-out '%{http_code}' $(url "$https_port" https))" = "200" ]; do
    waited=$((waited + 2))
    [ "$waited" -lt 60 ] || fail "the proxy did not answer 200 on https://$domain within 60 seconds" traefik
    sleep 2
done
pass "the proxy routes https://$domain to the portal, which answers 200"

redirect=$(curl --noproxy "*" --silent --output /dev/null --write-out '%{http_code} %{redirect_url}' $(url "$http_port" http))
case "$redirect" in
    30[178]" https://$domain"*) ;;
    *) fail "plain HTTP was not redirected to HTTPS: $redirect" traefik ;;
esac
pass "plain HTTP is redirected to HTTPS"

# wait_for_log SERVICE TEXT: wait until the service's log holds the text.
wait_for_log() {
    local waited=0
    until compose logs "$1" 2>&1 | grep -q "$2"; do
        waited=$((waited + 2))
        [ "$waited" -lt 120 ] || fail "$1 did not log '$2' within 120 seconds" "$1"
        sleep 2
    done
}
wait_for_log worker " ready\."
wait_for_log beat "beat: Starting"
[ "$(compose ps --quiet --status running beat | wc -l)" = "1" ] || fail "not exactly one beat is running" beat
pass "one worker and exactly one beat are running"

compose exec -T django python manage.py check --deploy >/dev/null 2>&1 \
    || fail "check --deploy reported a problem: $(compose exec -T django python manage.py check --deploy 2>&1 | tail -5)"
pass "check --deploy finds no error"

compose exec -T django python manage.py shell -c "
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
name = default_storage.save('template-check/upload.txt', ContentFile(b'stored in the bucket'))
assert default_storage.open(name).read() == b'stored in the bucket'
" >/dev/null 2>&1 || fail "an uploaded file was not stored in the bucket" django
pass "an uploaded file is stored in the SeaweedFS bucket"

# A server's portal reaches the bucket at S3_DOMAIN, which inside the stack is Traefik's name.
compose exec -T django python -c "
import socket
assert socket.gethostbyname('files.$domain') == socket.gethostbyname('traefik')
" >/dev/null 2>&1 || fail "inside the stack files.$domain does not resolve to Traefik" django
pass "inside the stack files.$domain resolves to Traefik"

# What a visitor's browser does: follow a signed link to the file at S3_DOMAIN, through Traefik.
# The CI portal stores through the internal address because Traefik has no real certificate here,
# so the link is signed for the public address separately, as the portal on a server signs it.
signed=$(compose exec -T django python -c "
import os, boto3
client = boto3.client('s3', endpoint_url='https://files.$domain', region_name='us-east-1',
    aws_access_key_id=os.environ['S3_ACCESS_KEY_ID'], aws_secret_access_key=os.environ['S3_SECRET_ACCESS_KEY'])
print(client.generate_presigned_url('get_object', Params={'Bucket': os.environ['S3_BUCKET_NAME'], 'Key': 'template-check/upload.txt'}))
" 2>/dev/null | tail -1)
case "$signed" in https://files.$domain/*) ;; *) fail "no signed link to the file: $signed" django ;; esac
body=$(curl --noproxy "*" --silent --insecure --header "Host: files.$domain" \
    --resolve "files.$domain:$https_port:127.0.0.1" "${signed/files.$domain/files.$domain:$https_port}")
[ "$body" = "stored in the bucket" ] || fail "the signed link through Traefik did not return the file: $body" seaweedfs
plain=$(curl --noproxy "*" --silent --insecure --output /dev/null --write-out '%{http_code}' \
    --resolve "files.$domain:$https_port:127.0.0.1" "https://files.$domain:$https_port/$(printf '%s' "${signed#https://files.$domain/}" | cut -d'?' -f1)")
[ "$plain" = "403" ] || fail "the file was served without a signature: $plain" seaweedfs
pass "a signed link at files.$domain returns the file through Traefik, and an unsigned one is refused"

compose exec -T django python manage.py backup --database-only >/dev/null 2>&1 \
    || fail "the database backup failed" django
listing=$(compose exec -T django python manage.py listbackups 2>&1)
printf '%s\n' "$listing" | grep -q "\.gpg" || fail "the backup is not in the bucket, encrypted: $listing"
pass "a database backup is written to the bucket, encrypted"

# The bundled SeaweedFS refuses to start with no keys, rather than serve an open bucket.
if compose run --rm --no-deps -e AWS_ACCESS_KEY_ID= seaweedfs >/dev/null 2>&1; then
    fail "SeaweedFS started with no access key"
fi
pass "SeaweedFS refuses to start without its keys"

echo "all checks passed"
