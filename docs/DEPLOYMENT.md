# Vultr deployment

PropManager runs as a single Docker Compose stack on the Vultr Ubuntu instance:

- **Caddy** terminates public HTTPS and renews certificates.
- **Nginx** serves the built Vite app and proxies `/api/*` to Flask on the private container network. Browser requests remain same-origin, so session and CSRF cookies work without CORS.
- **Flask/Gunicorn** serves the API.
- **PostgreSQL** stores application data on the instance or attached block volume.

The stack is defined in `compose.vultr.yaml` and `deploy/vultr/`. Only Caddy publishes ports. Flask (8000) and PostgreSQL (5432) are not exposed to the internet. The Vultr instance UUID and a Vultr API key are not application settings and are not needed to run this stack.

## 1. Prepare the Vultr server

1. Add an SSH public key to Vultr, then connect with `ssh root@108.61.251.176`. Keep the generated root password private; do not paste it into chat or commit it.
2. Point a DNS `A` record for a domain you control to `108.61.251.176`. Caddy's `SITE_ADDRESS` must be that hostname. A raw IP address gets a local CA certificate that browsers on other devices won't trust; a public hostname is needed for browser-trusted HTTPS and secure login cookies. [Caddy's certificate requirements](https://caddyserver.com/docs/automatic-https#hostname-requirements).
3. In both the Vultr firewall and Ubuntu firewall, allow SSH (22) from your own IP and HTTP/HTTPS (80/443) publicly. Do not open 5432 or 8000. See [Vultr firewall documentation](https://docs.vultr.com/products/compute/instances/cloud-compute/networking/enable-firewall).
4. Install Docker Engine and its Compose plugin using [Docker's Ubuntu guide](https://docs.docker.com/engine/install/ubuntu/). The instance notes conflict (`Ubuntu 26.10` and `Ubuntu 26.1`); confirm the actual release with `cat /etc/os-release` and use that codename in the Docker apt repository setup.
5. If using the 1 TB block volume, attach and mount it before the first database start. Confirm the device identifier and that it has no needed data before formatting anything. The default `DATA_DIR` stores Postgres on the OS disk; set it to the mounted volume path if you want the database on block storage.
6. Clone this repository onto the instance, for example at `/opt/v2-Propmanager-main`.

## 2. Configure and start

From the repository root on the server:

```sh
cp deploy/vultr/.env.example deploy/vultr/.env
openssl rand -hex 32
```

Edit `deploy/vultr/.env`:

- Set `SITE_ADDRESS` to your DNS hostname, not the raw IP.
- Replace `POSTGRES_PASSWORD` with the output from `openssl rand -hex 32`.
- If the block volume is mounted, set `DATA_DIR` to its persistent mount point.
- Leave AI keys empty to use the built-in deterministic fallback, or set one server-side provider key.

Keep this file private; `.gitignore` excludes it. Then start the services:

```sh
docker compose --env-file deploy/vultr/.env -f compose.vultr.yaml up -d --build
docker compose --env-file deploy/vultr/.env -f compose.vultr.yaml ps
docker compose --env-file deploy/vultr/.env -f compose.vultr.yaml logs -f api caddy
```

With DNS pointing to Vultr and ports 80/443 open, Caddy obtains a browser-trusted HTTPS certificate. Verify:

```sh
curl https://YOUR_DOMAIN/api/health/ready
```

Expected: `{"status":"ready"}`. The app creates the schema on startup. Register owner/renter accounts through the site. Create the broker account from the server:

```sh
docker compose --env-file deploy/vultr/.env -f compose.vultr.yaml exec api flask --app backend.app create-broker
```

Avoid `seed-demo` on a live database; it creates accounts with public demo credentials.

## 3. Move existing Neon data (optional)

Deploying the stack does not copy Neon records. If you want to retain them, migrate before starting the API or allowing users to sign in. Keep Neon unchanged until the Vultr copy has been verified.

Start only the empty target database on Vultr:

```sh
docker compose --env-file deploy/vultr/.env -f compose.vultr.yaml up -d db
```

On a machine where `NEON_DATABASE_URL` is set, export the source database and securely copy the dump to the Vultr server:

```sh
pg_dump "$NEON_DATABASE_URL" --no-owner --no-acl --format=plain > propmanager-neon.sql
scp propmanager-neon.sql root@108.61.251.176:/opt/propmanager-neon.sql
```

On Vultr, from the repository root, import into the empty target before starting the full stack:

```sh
docker compose --env-file deploy/vultr/.env -f compose.vultr.yaml exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < /opt/propmanager-neon.sql
docker compose --env-file deploy/vultr/.env -f compose.vultr.yaml up -d --build
```

Compare row counts and verify sign-in, listings, applications, requests and ticket updates. Do not paste the Neon URL into chat or commit it. Securely remove the temporary dump after validation.

## 4. Backups and updates

Run the included PostgreSQL backup script before updates:

```sh
bash deploy/vultr/backup-db.sh
```

It retains timestamped dumps for 30 days under `$DATA_DIR/backups`. Copy backups off-instance and encrypt them; a backup on the same server is not sufficient. Example daily root cron entry (adjust the repo path):

```cron
0 2 * * * cd /opt/v2-Propmanager-main && bash deploy/vultr/backup-db.sh >> /var/log/propmanager-backup.log 2>&1
```

Update the code and rebuild the containers:

```sh
git pull --ff-only
docker compose --env-file deploy/vultr/.env -f compose.vultr.yaml up -d --build
```

Use `pg_dump`/`pg_restore` for hosted Postgres. The Flask `backup` and `restore` commands are SQLite-only.

## Configuration notes

- `DATABASE_URL` is generated by Compose for the private Postgres network with `sslmode=disable`. External Postgres URLs still default to `sslmode=require` in the application.
- Public browser traffic uses Caddy HTTPS, and `COOKIE_SECURE=true` stays enabled. Do not use the app for real sign-ins over plain HTTP.
- `/api/*` stays same-origin through Nginx, so the frontend needs no Vercel rewrite or separate API host.
- Ticket photos are URL references in this MVP; uploaded binary files are not stored.
