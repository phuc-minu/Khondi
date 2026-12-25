# T0036 · Private database network · Spec

| Field | Value |
| --- | --- |
| Task | T0036-private-database |
| Step | 1 · Spec (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (DevOps implementation) |
| Date (UTC) | 2026-12-25 |
| Spec version | v1 |
| Product review | Not needed: no user-visible change |
| Related | #132 R4; amends ADR-0001 and [T0034](../T0034-azure-launch/) |

## Goal
The database has no public address.

## Owner decision
Phil, in chat on 2026-12-25: "db should never be exposed to public, make it private."

## Context
`infra/azure/main.bicep` gives PostgreSQL a public endpoint with an IP allowlist (`allowedIps`). Container Apps outbound addresses can change, so the allowlist can also cut the app off. Nothing is deployed yet. Both network settings below are fixed when a resource is created, so this must land before the first deployment.

## Scope
**In scope**
1. A virtual network in `main.bicep` with two subnets:
   - `/27` delegated to `Microsoft.App/environments`, for the Container Apps environment.
   - `/28` delegated to `Microsoft.DBforPostgreSQL/flexibleServers`, for the database.
2. PostgreSQL uses private access (virtual network integration) with a private DNS zone ending in `.postgres.database.azure.com`, linked to the network. Public network access is disabled. The firewall rules and `allowedIps` are removed.
3. The Container Apps environment becomes a workload profiles environment with the Consumption profile, in its subnet. The web app stays publicly reachable and the API stays internal.
4. **Database role setup** moves from typed `psql` commands to a manual Container Apps job inside the network, because a laptop can no longer reach the database. It:
   - runs a PostgreSQL 16 client image imported into the registry and pinned by digest;
   - reads the administrator and role passwords from Key Vault through its own identity, which no app shares;
   - creates `khondi_migrate` and `khondi_app` with the grants now in `infra/azure/README.md`, and is safe to run again;
   - has a second mode, run after each migration, that revokes `khondi_app` access to `alembic_version` and fails if either privilege check is true;
   - never prints a password.
5. Update `infra/azure/README.md` and ADR-0001 to match, including the cost below.

**Out of scope:** private networking for Key Vault, the registry or monitoring; a NAT gateway, firewall, VPN, bastion or jump host; CI Bicep checks (#132 R3); `REPORT_SIGNING_KEY` (#132 R5); application code.

## Design choice
Virtual network integration rather than a private endpoint. Both remove public access. Integration has no hourly endpoint charge (about $7.30 a month saved), and Azure documents a one-way move to private endpoints if that is needed later.

## Cost
Using your own network makes Azure add a load balancer and two public IP addresses for the web app's environment. West US 3 list prices from the Azure Retail Prices API on 2026-12-25, at 730 hours:

| Item | Monthly |
| --- | ---: |
| Standard load balancer ($0.025/hour) | $18.25 |
| Two standard public IPs ($0.005/hour each) | $7.30 |
| Private DNS zone | $0.50 |
| **Added** | **$26.05** |

The Azure estimate goes from about $40 to about **$66** a month, and from $60 to $86 with the $20 AI cap. It excludes data processing, tax and domain renewal. It stays under ADR-0001's $100 Azure target.

**Budget alerts** move from $35/$50/$75 to **$75/$90/$100**, so normal use does not trigger them.

## Acceptance criteria
1. The compiled template sets PostgreSQL public network access to `Disabled` and contains no firewall rule or `allowedIps`.
2. The database and the Container Apps environment are in the two delegated subnets, and the private DNS zone is linked to the network.
3. The web app keeps external ingress and the API internal ingress.
4. The role setup job, run twice against a local PostgreSQL 16, succeeds both times. Afterwards `khondi_app` can use the application tables, cannot create objects and cannot read `alembic_version`.
5. The job's identity can read only its own secrets, and no app identity can read the administrator password.
6. Budget alerts are $75, $90 and $100.
7. All Bicep files and the parameter file compile, with real output in the handoff.
8. README and ADR-0001 describe the private network, the job and the new cost.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1–3, 6, 7 | local Bicep build and inspection of the output | Template settings |
| 4 | script against a disposable PostgreSQL 16 | Roles and privileges |
| 5 | inspection of role assignments | Secret separation |
| 8 | review | Documents match the template |

Not testable without deploying: DNS resolution, TLS to the private server and the job's run in Azure. The README lists them as checks for the first approved rollout.

## Dependencies
Build after PR #144 merges, because both change `infra/azure/README.md`.

## Size
About 250 lines. One PR.

## Approval request
Phil, merging this PR approves **T0036 spec v1**, including the added $26 a month and the new alert amounts. It does not authorize provisioning, deployment or creating any secret.
