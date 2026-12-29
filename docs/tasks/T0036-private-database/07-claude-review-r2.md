# T0036 · Private database network · Claude review and QA, round 2

| Field | Value |
| --- | --- |
| Task | T0036-private-database |
| Step | 7 · Review and QA |
| Author | Claude (separate reviewer session); recorded by the implementer from its report |
| Date (UTC) | 2026-12-29 |
| PR | #151 |
| Commit reviewed | `6c5bbf5e6d4efffde18ef2519bbd202f82a8873c` |
| Verdict | `APPROVE_FOR_MERGE`, QA `QA_PASS` |

## Findings
R1–R4 and C1–C3 confirmed fixed.
- **N1 (low, non-blocking):** ADR-0001 and the PR body say the database jobs use one identity; there are two.

## QA
- Bicep 0.46.1: five files and the parameter file (synthetic values) built, exit 0.
- `ruff`, `ruff format --check`, `mypy --strict`, diff hygiene: passed. `pytest -q scripts/tests`: 59 passed.
- Disposable PostgreSQL 16, non-superuser administrator in the database-owning role: `roles` and `verify` repeatable, migrations ran twice, application database paths worked as `khondi_app`, each forbidden privilege made `verify` fail.
- Administrator outside the owning role: `db-setup` failed loudly.
- `gh pr checks 151`: all passed.

Not tested: anything in Azure. Which role owns an ARM-created database on Azure is unconfirmed.
