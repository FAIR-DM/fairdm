# 7. Deploy it

A portal goes onto a server as the image its own repository publishes, behind a proxy that gets its certificate, and one environment file holds everything that differs from your machine.

This part puts the sediment portal on a server for the first time. It builds on the portal you finished in [part 6](6-make-the-home-page-your-own.md), and it ends with the portal answering at its domain over HTTPS and `manage.py check --deploy` reporting no errors.

## What you need

- A server with Docker and Compose 2.24 or later, and ports 80 and 443 open to the internet.
- Two DNS records that point at the server's address, one for the domain you gave in part 1 and one for `files.` in front of it. This page writes `cores.example.org` and `files.cores.example.org`, so use your own domain in their place.
- A mail account the portal sends from, with its server address, user name and password.
- `gpg` on your own computer, to make the key that encrypts the portal's backups.
- A GitHub account. Your portal's repository builds the image that the server runs.

## Publish the image

1. On GitHub, create an empty repository named `sediment-portal` under the owner you gave in part 1.
2. Push the portal to it. `<owner>` is the owner you gave in part 1.

   ```bash
   git branch -M main
   git remote add origin git@github.com:<owner>/sediment-portal.git
   git push --set-upstream origin main
   ```

3. Open the repository's **Actions** tab and wait for the workflow named **Image** to finish. It builds the production image from the portal's `Dockerfile` and publishes it as `ghcr.io/<owner>/sediments:main`, which is the image the server runs.

## Make a backup key

A production portal encrypts every backup to a public key, and refuses to start without one. Run these commands on your own computer, never on the server. Give the key a passphrase when `gpg` asks.

```bash
gpg --quick-generate-key "Sediment portal backups <backups@cores.example.org>" rsa4096 encr never
gpg --armor --export backups@cores.example.org | awk '{printf "%s\\n", $0}'
```

The second command prints the public key on one line, with `\n` for each line break. Keep that output for the next step, and keep the private key in a password manager or on an offline medium, apart from the backups, because [nothing can decrypt a backup without it](../how-to/back-up-a-portal.md#encrypt-the-backups).

## Prepare the server

1. Make a folder for the portal on the server.

   ```bash
   mkdir /srv/sediment-portal
   ```

2. From your portal's folder on your own computer, copy the production stack and its settings into it.

   ```bash
   scp compose.production.yaml .env.example <user>@cores.example.org:/srv/sediment-portal/
   ```

3. On the server, copy `.env.example` to `.env` and open it in an editor.

   ```bash
   cd /srv/sediment-portal
   cp .env.example .env
   ```

   Copier filled in the domain, the image and the bucket's name from your answers. Replace each value in angle brackets, and set the lines below. `openssl rand -hex 32` makes each secret key, password and access key.

   ```text
   COMPOSE_PROFILES=seaweedfs
   DJANGO_SECRET_KEY=<the output of openssl rand -hex 32>
   POSTGRES_PASSWORD=<the output of openssl rand -hex 32>
   S3_ENDPOINT_URL=https://files.cores.example.org
   S3_DOMAIN=files.cores.example.org
   S3_ACCESS_KEY_ID=<the output of openssl rand -hex 32>
   S3_SECRET_ACCESS_KEY=<the output of openssl rand -hex 32>
   BACKUP_PUBLIC_KEY=<the line the second gpg command printed>
   EMAIL_HOST=<your mail server>
   EMAIL_HOST_USER=<your mail account's user name>
   EMAIL_HOST_PASSWORD=<your mail account's password>
   ```

   `COMPOSE_PROFILES=seaweedfs` starts a store for the portal's uploaded files and backups beside it, which the `S3_` lines point the portal at. The [deployment guide](../guides/deployment.md#putting-it-on-a-server) explains every value, and [moving files and backups to S3](../how-to/move-a-portals-files-and-backups-to-s3.md) shows how a portal changes to a bucket of its own later.

## Start the portal

1. Sign the server in to the registry that holds the image, with a [personal access token](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry#authenticating-with-a-personal-access-token-classic) that can read packages.

   ```bash
   docker login ghcr.io --username <your GitHub user>
   ```

2. Start the stack, and then list its containers until `django` is healthy. The first start migrates the database, which can take a few minutes.

   ```bash
   docker compose up --detach
   docker compose ps
   ```

   The line for `django` ends with `(healthy)`.

3. Set the portal up. Each command runs once for a new database.

   ```bash
   docker compose exec django python manage.py sync_vocabularies
   docker compose exec django python manage.py seed_licenses
   docker compose exec django python manage.py createsuperuser
   docker compose exec django python manage.py check --deploy
   ```

   `sync_vocabularies` loads the controlled vocabularies and `seed_licenses` adds the licences a dataset can carry. `createsuperuser` asks for an email address and a password twice, and ends with `Superuser created successfully.`

   `check --deploy` prints warnings, among them the ones about vocabulary collections that you saw in part 1, and no error. Its exit code is `0`.

## See it online

Open <https://cores.example.org>. The browser shows the portal's home page, headed **Welcome to Sediment Cores**, over a certificate that Let's Encrypt issued. Open <http://cores.example.org>, and the browser moves to the same page over HTTPS.

```{image} images/7-production-home.png
:alt: The top of the portal's home page on its own domain, headed Welcome to Sediment Cores.
:width: 100%
```

If the certificate is missing, `docker compose logs traefik` says why. The usual reason is a DNS record that does not point at the server yet.

## What you have built

You have a portal on its own domain, with the sediment types of parts 2 and 3, the forms, tables and filters of part 5 and the home page of part 6, running from an image that your repository builds. It holds no records yet. Sign in at `https://cores.example.org/admin/` as the administrator you created, and add your community's first project as you did in [part 4](4-add-your-records.md).

A portal runs for years after its first deployment. The [deployment guide](../guides/deployment.md#new-versions) shows how to put a new version on the server, and [updating a portal to a newer FairDM](../how-to/update-a-portal-to-a-newer-fairdm.md) covers a new release of FairDM. [Backing up a portal](../how-to/back-up-a-portal.md) sets the schedule of the backups it writes, and [restoring a portal from a backup](../how-to/restore-a-portal-from-a-backup.md) brings one back.
