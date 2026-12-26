# Khondi Azure launch draft

Local files only. The owner authorized writing Bicep, with no deployment. This draft uses West US 3 (Phoenix) and $35/$50/$75 alerts from the launch estimate, replacing the original West US 2 and $100 assumptions. Review these changes against ADR-0001 before any cloud action. Use a new dedicated resource group with USD billing. Never run these templates in complete mode.

## Local checks

From this folder, with standalone Bicep installed, run in PowerShell:

```powershell
Get-ChildItem *.bicep | ForEach-Object {
  bicep build $_.FullName --stdout > $null
  if ($LASTEXITCODE) { throw $_.Name }
}
```

Use only synthetic values for a local build-params check. The compiled parameter output contains plaintext inputs. Never save it, print it, or commit it. The password parameter in the ARM template is secure.

## Database roles (before the migration job)

The Bicep creates the `khondi` database but no database roles. Create them before the migration job runs, or the application will not get the access it needs. They mirror `infra/postgres/init/10-app-role.sh`.

- The application role must be named `khondi_app`. Migrations 0002 and 0003 grant table access only to that name and skip the grant without an error if the role is missing.
- The migration role owns the tables. The code does not fix its name; these steps use `khondi_migrate`.

In `psql`, connect to the `khondi` database as the server administrator. Create the roles:

```sql
CREATE ROLE khondi_migrate LOGIN;
CREATE ROLE khondi_app LOGIN;
```

Set the passwords next. `\password` prompts for each one, so none is written to a file or shell history. Run each command on its own and answer both prompts before pasting anything else, or the prompt consumes the pasted lines:

```sql
\password khondi_migrate
```

```sql
\password khondi_app
```

Then grant access:

```sql
GRANT CONNECT ON DATABASE khondi TO khondi_migrate, khondi_app;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO khondi_migrate;
GRANT USAGE ON SCHEMA public TO khondi_app;
```

Then reconnect as the migration role. This also prompts for a password, so run it on its own:

```sql
\connect khondi khondi_migrate
```

Continue only after `psql` reports that you are connected as user `khondi_migrate`. A failed `\connect` leaves you connected as the administrator, and the next block would then apply to the wrong role.

Set the default privileges for the tables and sequences the migration role will create:

```sql
ALTER DEFAULT PRIVILEGES IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO khondi_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO khondi_app;
```

Store the `khondi_migrate` connection string as `migrations-database-url` and the `khondi_app` one as `database-url`. End both with `?sslmode=require`. Use exactly `require`: it is the only value for which every database connection verifies the server certificate.

### After each migration, before serving

The default privileges also cover Alembic's history table, so remove the application's access to it. Connected to `khondi` as `khondi_migrate`:

```sql
REVOKE ALL ON TABLE public.alembic_version FROM khondi_app;
SELECT has_schema_privilege('khondi_app', 'public', 'CREATE'),
       has_table_privilege('khondi_app', 'public.alembic_version', 'SELECT, INSERT, UPDATE, DELETE');
```

Both results must be `f`. New tables and sequences get the default grants automatically, so check each migration for any that the application should not access.

## Future sequence requiring separate owner approval

1. Review a resource group what-if, subscription, permissions and costs. Foundation inputs in single.bicepparam read KHONDI_SUFFIX (4–10 lowercase letters or digits), KHONDI_PG_ADMIN_PASSWORD, KHONDI_BUDGET_START (first of initial month at midnight UTC) and KHONDI_ALERT_EMAIL. Keep the start date stable. The main template provisions ACR Basic, a consumption environment, Key Vault, PostgreSQL 16 B1ms with 32 GB and seven-day local backups, workspace, Application Insights and actual-cost alerts. Budget alerts do not stop spending. Expect roughly $40/month at light load, before AI, registrar renewal and tax. Application Insights still needs telemetry integration.
2. PostgreSQL starts with no allowed callers. Review current outbound IPs before adding individual entries to allowedIps. Do not allow all Azure services. Outbound addresses can change. Review stale rules explicitly because incremental updates will not delete them. Establish TLS-verified access and create the two roles in [Database roles](#database-roles-before-the-migration-job). Never give the apps admin credentials.
3. Publish immutable khondi-api and khondi-web images to the registry. Pass the bare 64-character digest hex strings to workloads.bicep, plus registry, vault and environmentName from the foundation outputs and the same location. Prepopulate the vault through a protected channel. Keys are migrations-database-url for the job, database-url, clerk-jwt-key, account-log-hash-key and openai-api-key for the API, and clerk-publishable-key and clerk-secret-key for the web app. Each identity has registry pull and read access to only its named secrets. Allow time for RBAC propagation.
4. The migration stage defines a manual job. It never starts it. Separately authorize a backup, migration execution and schema verification, then complete [the post-migration step](#after-each-migration-before-serving) before choosing serve. Use an API image with optional Redis support. With diagnostics off and REDIS_URL absent or empty, readiness checks PostgreSQL alone. A configured Redis endpoint must pass readiness. Queue diagnostics and the worker still require Redis. The local Compose stack retains both services. No Redis or worker is provisioned here. Both apps accept dev as their only hosted environment value. Complete a production settings review, verify Clerk domains and current AI prices and explicitly approve live usage before serving. The $20 AI setting is independent of Azure alerts.
5. Serve starts one warm replica per service and uses internal HTTPS for the API. Verify readiness and sign-in. Keep domainStage at default until DNS is ready. Use the ingressIp, hostname and verification outputs at the existing DNS provider. The optional dns.bicep manages apex A, www CNAME and asuid/asuid.www TXT in an existing Azure DNS zone. Review and back up all four record sets before use because it replaces their contents. No registrar transfer or nameserver change is included.
6. After propagation choose verify to register both names, then request free managed certificates with certificates.bicep using the same environmentName, domain and location. Keep DigiCert validation reachable and check CAA. After issuance choose tls in workloads and retain it for subsequent updates. Verify both HTTPS names, renewal eligibility and HTTP redirects. Both hosts serve the app. A canonical www redirect would require a separate app change.
7. Verify logs contain no sensitive values, test recovery and measure the five-card latency. For rollback restore the last working image digests and domain settings, then prior DNS records if needed. Check schema compatibility first. Restore databases to a separate server for verification. Resource removal, DNS edits and data restoration require their own approval.
