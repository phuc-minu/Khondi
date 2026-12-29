# T0036 · Private database network · Implementation handoff

| Field | Value |
| --- | --- |
| Task | T0036-private-database |
| Step | 3 · Implementation handoff |
| Author | Claude |
| For | Claude review and QA, Codex cross-check |
| Date (UTC) | 2026-12-26 |
| Branch | `claude/T0036-private-database` |
| Commit reviewed | the commit that adds this file |
| PR | not opened yet |
| State | `needs-claude-review` |

## What changed
- `infra/azure/main.bicep`: virtual network with two delegated subnets, private DNS zone and link, PostgreSQL public access disabled, firewall rules and `allowedIps` removed, environment joined to the network with the Consumption profile, alerts $75/$90/$100, new `databaseAdmin` output.
- `infra/azure/database-setup.sh`: role setup (`roles`) and the post-migration check (`verify`).
- `infra/azure/workloads.bicep`: the database identity and two manual jobs; new parameters `databaseHost`, `databaseAdmin`, `postgresSha256`.
- `scripts/tests/test_database_setup.py`: runs the script on a disposable PostgreSQL 16.
- `infra/azure/README.md`, ADR-0001: private network, jobs, secrets and cost.

## Acceptance criteria
| # | Criterion | Done? | Where |
| --- | --- | --- | --- |
| 1 | Public access disabled, no firewall rule or `allowedIps` | yes | compiled `main.bicep` |
| 2 | Delegated subnets and linked DNS zone | yes | `main.bicep` |
| 3 | Web external, API internal | yes | unchanged in `workloads.bicep` |
| 4 | Job repeatable; app privileges | yes | test, and the run below against the real migrations |
| 5 | Secret separation | yes, by inspection | `databaseIdentity` |
| 6 | Alerts $75/$90/$100 | yes | `main.bicep` |
| 7 | Bicep and parameter file compile | yes | below |
| 8 | README and ADR | yes | both files |

## Commands run and real output
Bicep CLI 0.46.1:

```text
bicep build infra/azure/certificates.bicep: exit 0
bicep build infra/azure/dns.bicep: exit 0
bicep build infra/azure/identity.bicep: exit 0
bicep build infra/azure/main.bicep: exit 0
bicep build infra/azure/workloads.bicep: exit 0
bicep build-params infra/azure/single.bicepparam (synthetic values): exit 0
```

Repository tooling checks (ruff 0.16.9, mypy 2.3.1, pytest 9.1.1):

```text
All checks passed!
5 files already formatted
Success: no issues found in 5 source files
.........................................................                [100%]
57 passed in 43.57s
```

One-off local run on PostgreSQL 16 (non-superuser administrator): `roles` twice, then `python -m khondi_api.migrate` from this branch's backend image, then `verify`:

```text
database roles are ready
database roles are ready
application privileges are correct
```

`\dp` afterwards showed `khondi_app=arwd` on the five application tables and no grant on `alembic_version`.

With `sslmode=verify-full` against a server without TLS:

```text
psql: error: connection to server at "db" (172.20.0.2), port 5432 failed: server does not support SSL, but SSL was required
```

Not run: any Azure command, the image import, and a successful verified TLS connection (needs the Azure server).

## Quality rules self-check
- Q2: about 500 changed lines, over the 400 target and the spec's estimate of 250. The test and the README account for much of it; splitting the script from the network change would leave a database nobody can set up.

## New dependencies
`postgres:16-alpine` as the Azure job's client image (PostgreSQL License), pinned by digest at deployment. Debian `postgres:16` was rejected: it has no public root certificates, so it cannot verify the server.

## Deviations from the spec
The spec says "a manual Container Apps job" with a second mode. This uses two job definitions, one per mode, sharing one script and identity, so running the check needs no template override.

## Risks and known limits
- The role grants on Azure's administrator account are untested.
- The migrate and app passwords exist twice in Key Vault (alone and inside the connection strings); the operator must keep them equal.
- The new test needs Docker and pulls `postgres:16-alpine`.
