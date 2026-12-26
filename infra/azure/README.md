# Khondi Azure launch draft

Local files only. The owner authorized writing Bicep, with no deployment. This draft uses West US 3 (Phoenix) and $75/$90/$100 alerts, replacing the original West US 2 and single $100 alert assumptions. Review these changes against ADR-0001 before any cloud action. Use a new dedicated resource group with USD billing. Never run these templates in complete mode.

## Local checks

From this folder, with standalone Bicep installed, run in PowerShell:

```powershell
Get-ChildItem *.bicep | ForEach-Object {
  bicep build $_.FullName --stdout > $null
  if ($LASTEXITCODE) { throw $_.Name }
}
```

Use only synthetic values for a local build-params check. The compiled parameter output contains plaintext inputs. Never save it, print it, or commit it. The password parameter in the ARM template is secure.

## Private database network

PostgreSQL has no public address. `main.bicep` puts it in its own delegated subnet of a virtual network, resolves its name through a private DNS zone, and runs the Container Apps environment in a second subnet of the same network. The web app stays public and the API internal. A laptop cannot connect to the database, so role setup runs as a job inside the network.

A database cannot move between public and private access, and an environment cannot change its network, after creation. The network adds about $26 a month at West US 3 list prices: a standard load balancer $18.25, two public IP addresses $7.30 and the private DNS zone $0.50.

## Database roles (before the migration job)

`workloads.bicep` defines two manual jobs that run [database-setup.sh](database-setup.sh), each with its own identity that no app uses. Only the `db-setup` identity can read the administrator password; the `db-verify` identity can read only the migration password.

| Job | When to run | What it does |
| --- | --- | --- |
| `<environmentName>-db-setup` | Before the first migration; safe to repeat | Creates `khondi_migrate` and `khondi_app`, sets their passwords and grants |
| `<environmentName>-db-verify` | After each migration, before serving | Removes `khondi_app` access to `alembic_version`, then fails if `khondi_app` can still use it or can create objects, temporary tables included |

The application role must be named `khondi_app`. Migrations 0002 and 0003 grant table access only to that name and skip the grant without an error if the role is missing. New tables and sequences get the default grants automatically, so check each migration for any that the application should not access.

Store these secrets through a protected channel. Do not put `$$` in any of these passwords: Container Apps rewrites it, so a job would receive a different value.

- `postgres-admin-password`: the same value as `KHONDI_PG_ADMIN_PASSWORD`.
- `khondi-migrate-password` and `khondi-app-password`: one line each. Running `db-setup` again resets the role passwords to these values.
- `migrations-database-url` (`khondi_migrate`) and `database-url` (`khondi_app`): connection strings holding the same two passwords, percent-encoded where needed. End both with `?sslmode=require`. Use exactly `require`: it is the only value for which every database connection verifies the server certificate.

Import the job's client image once and note its digest for `postgresSha256`:

```powershell
az acr import --name <registry> --source docker.io/library/postgres:16-alpine --image postgres:16-alpine
az acr repository show --name <registry> --image postgres:16-alpine --query digest -o tsv
```

The second command prints `sha256:<digest>`. Pass only the 64 characters after `sha256:`.

Start a job, then check that its execution reports `Succeeded`:

```powershell
az containerapp job start --name <environmentName>-db-setup --resource-group <resource-group>
az containerapp job execution list --name <environmentName>-db-setup --resource-group <resource-group> --query "[].{name:name, status:properties.status}" -o table
```

Use `<environmentName>-db-verify` for the check.

The Alpine image is used because it carries the public root certificates the jobs need to verify the server (`sslmode=verify-full`).

The roles and grants are tested locally by `scripts/tests/test_database_setup.py`. Check these during the first approved rollout, because they cannot be tested without Azure:

- The server's name resolves to a private address from inside the environment.
- Both jobs connect with certificate verification.
- The Azure administrator can create the roles and make the grants. `db-setup` fails if a schema grant or the removal of temporary tables did not take effect.

## Future sequence requiring separate owner approval

1. Review a resource group what-if, subscription, permissions and costs. Foundation inputs in single.bicepparam read KHONDI_SUFFIX (4–10 lowercase letters or digits), KHONDI_PG_ADMIN_PASSWORD, KHONDI_BUDGET_START (first of initial month at midnight UTC) and KHONDI_ALERT_EMAIL. Keep the start date stable. The main template provisions ACR Basic, a virtual network with a private DNS zone, a Container Apps environment with the Consumption profile, Key Vault, PostgreSQL 16 B1ms with 32 GB and seven-day local backups, workspace, Application Insights and actual-cost alerts. Budget alerts do not stop spending. Expect roughly $66/month at light load, before AI, registrar renewal and tax. Application Insights still needs telemetry integration.
2. Confirm that PostgreSQL public network access is disabled. Never give the apps admin credentials.
3. Publish immutable khondi-api and khondi-web images to the registry. Import the client image as described above. Pass the bare 64-character digest hex strings to workloads.bicep (apiSha256, webSha256 and postgresSha256), plus registry, vault, environmentName, databaseHost and databaseAdmin from the foundation outputs and the same location. Prepopulate the vault through a protected channel. Keys are postgres-admin-password, khondi-migrate-password and khondi-app-password for db-setup, khondi-migrate-password for db-verify, migrations-database-url for the migration job, database-url, clerk-jwt-key, account-log-hash-key and openai-api-key for the API, and clerk-publishable-key and clerk-secret-key for the web app. Each identity has registry pull and read access to only its named secrets. Allow time for RBAC propagation.
4. The migration stage defines the database and migration jobs. It never starts them. Separately authorize each run. Run db-setup, take a backup, run the migration, verify the schema, then run db-verify and confirm it succeeded before choosing serve. Use an API image with optional Redis support. With diagnostics off and REDIS_URL absent or empty, readiness checks PostgreSQL alone. A configured Redis endpoint must pass readiness. Queue diagnostics and the worker still require Redis. The local Compose stack retains both services. No Redis or worker is provisioned here. Both apps accept dev as their only hosted environment value. Complete a production settings review, verify Clerk domains and current AI prices and explicitly approve live usage before serving. The $20 AI setting is independent of Azure alerts.
5. Serve starts one warm replica per service and uses internal HTTPS for the API. Verify readiness and sign-in. Keep domainStage at default until DNS is ready. Use the ingressIp, hostname and verification outputs at the existing DNS provider. The optional dns.bicep manages apex A, www CNAME and asuid/asuid.www TXT in an existing Azure DNS zone. Review and back up all four record sets before use because it replaces their contents. No registrar transfer or nameserver change is included.
6. After propagation choose verify to register both names, then request free managed certificates with certificates.bicep using the same environmentName, domain and location. Keep DigiCert validation reachable and check CAA. After issuance choose tls in workloads and retain it for subsequent updates. Verify both HTTPS names, renewal eligibility and HTTP redirects. Both hosts serve the app. A canonical www redirect would require a separate app change.
7. Verify logs contain no sensitive values, test recovery and measure the five-card latency. For rollback restore the last working image digests and domain settings, then prior DNS records if needed. Check schema compatibility first. Restore databases to a separate server for verification. Resource removal, DNS edits and data restoration require their own approval.
