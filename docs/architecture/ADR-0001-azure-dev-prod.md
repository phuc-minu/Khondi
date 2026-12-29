# ADR-0001: Khondi single low-cost Azure environment

- Status: Proposed — Product Owner approval required
- Date: 2026-11-24
- Updated: 2026-12-26 to match the Bicep in `infra/azure` (#132), including the private database network ([T0036](../tasks/T0036-private-database/01-spec.md))
- Scope: One low-cost Azure environment for the Python API, Next.js web app, PostgreSQL, migrations, secrets, and observability
- Repository: phuc-minu/Khondi

## Context

Khondi is an AI-powered vacation-planning SaaS with a Python backend, Next.js/React frontend, PostgreSQL, optional Redis/Arq background jobs, and OpenTelemetry. The repository already defines a local-to-Azure parity target in `docs/infra/azure-parity.md`: Azure Container Apps for web/API/worker, Azure Database for PostgreSQL Flexible Server, a migration job, Key Vault references, and Azure Monitor in place of the local LGTM stack.

The repository is public and its workflow requires a planning/ADR gate before infrastructure implementation, a separate PR review gate, and explicit approval before any Azure provisioning or production deployment.

## Decision

Use one Azure Container Apps Consumption environment for the web, API, and migration job, with Azure Container Registry for immutable images. Do not deploy Redis or the background worker initially. The API handles supported work synchronously. Preserve the existing queue/worker interfaces so Redis and Arq can be added later without changing the hosting boundary. Use Azure Database for PostgreSQL Flexible Server as the system of record.

Use one resource group and one Container Apps environment, in a new dedicated resource group chosen at deployment; the environment is named `khondi-single` by default. This is a single shared environment for demo, development, and early production use. It must contain synthetic or low-risk data until a second environment is explicitly funded. PostgreSQL runs continuously; the web and API apps each keep one always-warm replica, with a maximum of one.

Use a single primary region, subject to confirming PostgreSQL Flexible Server, Container Apps, and GitHub OIDC availability. The region is West US 3 (Phoenix); do not provision until the region and data-residency decision are approved.

Use Bicep rather than Terraform because the target is Azure-native, the repository is small, and Bicep supports subscription/resource-group deployment without adding a provider state backend. IaC must be generated only after Gate 1 approval.

## Target topology

- Azure Container Registry: one registry per subscription or environment policy, workloads pin images by digest.
- One Container Apps environment for all initial workloads.
- Public web Container App with HTTPS ingress.
- Internal API Container App; web calls API through an internal service URL where feasible.
- Container Apps Job for migrations, run as a gated release step before API revision activation.
- A virtual network with one subnet for the Container Apps environment (a workload profiles environment using the Consumption profile) and one for PostgreSQL.
- PostgreSQL Flexible Server with private access only, resolved through a private DNS zone; public network access is disabled. Application role separate from migration/schema-owner role.
- Manual Container Apps jobs create the database roles and check the application's privileges after each migration, each with its own identity that no app shares.
- One Key Vault; Container Apps managed identity reads secrets. GitHub Actions never receives database passwords.
- One Log Analytics workspace and Application Insights/Azure Monitor; use short retention and aggressive redaction/sampling.
- Optional Front Door/WAF only when traffic, custom-domain, or threat requirements justify its fixed cost; initial deployment can use Container Apps ingress plus DNS/TLS.
- Future extension: add a worker Container App, Container Apps Job, and TLS-enabled Redis/managed Redis when asynchronous workloads require them.

## Security and safeguards

- GitHub Actions authenticates to Azure using OIDC/workload identity federation, scoped only to the single resource group.
- PR workflow: lint, type checks, pytest/Vitest, integration/stack checks, Playwright when applicable, dependency and secret scans, Docker builds, Bicep lint/build, and IaC security scan.
- Deployment is manual or protected by one GitHub environment reviewer; there is no unattended production deployment.
- No Azure credentials, personal tokens, database passwords, or connection strings in Git, artifacts, logs, or PR text. `KHONDI_GITHUB_TOKEN` remains outside containers and documentation.
- Immutable image references by digest; revisions support traffic splitting and rollback.
- Actual-cost budget alerts at $75, $90, and $100 per month; alerts do not stop spending. Tags include `app=khondi`, `environment`, `owner`, `managedBy=bicep`, `budgetTarget=75-usd`.
- PostgreSQL backups and point-in-time restore are enabled. Restore drills are required before PROD approval.
- Deployed readiness probes use `/readyz` for the API and `/api/healthz` for the web app. Migrations run before traffic promotion and are backward-compatible.
- Diagnostics routes remain disabled outside controlled DEV because the repository documents that they are unauthenticated.

## Alternatives considered

1. Azure App Service: simpler for web/API, but less aligned with the existing container parity and worker/job model.
2. AKS: rejected for now; it adds cluster operations, networking, and cost without a demonstrated need.
3. Azure Static Web Apps plus a separate API: possible later, but it diverges from the current Next.js standalone container contract.
4. Keep Redis/Arq out of the initial deployment: synchronous API execution is simpler and cheaper. Reintroduce Redis plus a worker when request latency, retries, or job duration require asynchronous processing.
5. Terraform: viable, but adds state-backend and provider lifecycle management that Bicep avoids for this Azure-first repository.

## Cost decision

Costs are estimates, not a quote, and depend on region, SKU, traffic, log volume, backup retention, egress, and discounts.

- Approved target: stay below $100/month for the initial low-traffic workload.
- Cost controls: smallest suitable PostgreSQL Flexible Server, one small always-warm Container Apps replica each for web and API, low log retention/ingestion, no WAF/Front Door, no HA, no geo-redundant DR, and no Redis cost initially; add it only after a reviewed workload and cost update.
- Planning estimate: roughly $66/month at light load, about $26 of it for the private network (load balancer, two public IP addresses and private DNS zone), with the database running continuously, before AI, domain renewal, and tax. Adding managed Redis requires a reviewed cost update before enablement.
- External provider, routing, LLM/API, domain, and egress charges are excluded and require separate budget monitoring.
- PostgreSQL is the dominant predictable cost. Microsoft pricing pages show Flexible Server compute is hourly and storage/backup are separately metered. Validate exact region/SKU in the Azure Pricing Calculator before approval.

## Consequences

Positive:
- Strong parity with the repository's local Compose contracts.
- Small operational footprint without Kubernetes.
- Simple operations and a controlled cost ceiling.
- Secrets and deployment identity are separated from GitHub and source code.

Tradeoffs:
- Private database access costs about $26 a month, rules out connecting from a laptop, and cannot be switched to public access later. It needs validation in the selected region.
- Synchronous execution limits long-running jobs and request concurrency; the future Redis/worker extension must preserve idempotency and retry safeguards.
- The Bicep modules and foundation parameter file exist in `infra/azure`; they have not been validated against Azure.
- A single-region initial design is not a full disaster-recovery solution.

## Approval required

Approve or revise:
1. One Azure Container Apps environment + PostgreSQL Flexible Server as the baseline.
2. Bicep as IaC.
3. A monthly budget target below $100, with alerts at $75, $90, and $100.
4. Redis/Arq omitted initially, with the existing interfaces retained for a later addition.
5. West US 3 as the initial region, with one always-warm replica per app.
6. The implementation may begin only after this ADR and the accompanying plan are explicitly approved.
