# Task index

One line per task. Updated in the same commit as each handoff file. The PR label is the live state; this table is the record.

| Task | Title | State | Spec PR | Implementation PR | Last handoff |
| --- | --- | --- | --- | --- | --- |
| [T0001](T0001-handoff-workflow/) | Claude–Codex handoff workflow | merged | (requested directly by Phil) | #48 | `01-spec.md` |
| [T0002](T0002-local-infra-azure-parity/) | Local dev infrastructure that can be duplicated in Azure | merged | #49 | (T0003–T0009) | `01-spec.md` |
| [T0003](T0003-service-skeletons-config/) | Service skeletons and configuration | merged | #50 (covered by T0002 approval) | #52 | `22-claude-review-r11.md` |
| [T0004](T0004-compose-stack/) | Compose stack and networking | merged | #63 (merged; design in T0002 v1) | #64 | `06-codex-review-r2.md` |
| [T0005](T0005-postgres-migrations/) | PostgreSQL, migrations and recovery | merged | #65 (merged; design in T0002 v1) | #66, carried to main by #74 | `03-claude-devops-handoff.md` |
| [T0006](T0006-redis-worker/) | Redis and worker | merged | #67 (merged; design in T0002 v1) | #68 | `05-codex-review-r2.md` |
| [T0007](T0007-observability/) | Observability | merged | #70 (merged; design in T0002 v1) | PR 1 #71 (via #69, #68); PR 2 #72; PR 3 #73 | `11-codex-review-pr3-r2.md` |
| [T0008](T0008-integration-tests/) | Integration tests and Playwright | PR 1 merged (#76); PRs 2–3 not started | #75 (merged; design in T0002 v1, four additions) | PR 1 (this branch) | `03-claude-devops-handoff-pr1.md` |
| [T0009](T0009-azure-dev-template/) | Azure single-environment Bicep baseline | merged | #88 (this PR) | #88 | `03-codex-handoff.md` |
| [T0010](T0010-website-epic53/) | Public website: three pages and budget-first flow (epic #53) | merged (T0011–T0015 all merged) | this PR | (T0011–T0015) | `02-claude-delegated-signoff.md` |
| [T0011](T0011-site-shell/) | Website site shell and test harness (#55, #60) | merged | #61 (covered by T0010 signoff) | #78 | `06-codex-qa-followup.md` |
| [T0012](T0012-about-page/) | About page (#59) | merged | this PR (delegated) | #79 (merged) | `04-claude-review-r1.md` |
| [T0013](T0013-new-orleans-example/) | Illustrative $3,000 New Orleans trip (#58) | merged | this PR (delegated) | #81 | `08-claude-ci-fix.md` |
| [T0014](T0014-budget-starter/) | Budget-first trip starter (#56) | merged | [#92](https://github.com/phuc-minu/Khondi/pull/92) (delegated) | [#85](https://github.com/phuc-minu/Khondi/pull/85) | `06-codex-design-handoff.md` |
| [T0015](T0015-landing/) | Landing page (#57, #54) | merged | [#90](https://github.com/phuc-minu/Khondi/pull/90) (delegated) | [#91](https://github.com/phuc-minu/Khondi/pull/91) | `03-codex-handoff.md` |
| [T0016](T0016-visual-design/) | Visual design for the public website (#55) | design accepted; Owner decisions D1–D3 recorded 2026-11-24 | this PR (delegated) | | `03-claude-design-review.md` |
| [T0017](T0017-design-shell/) | Design tokens and site shell (#55) | merged | #83 (delegated) | #86 | `03-codex-handoff.md` |
| [T0018](T0018-example-restyle/) | New Orleans example restyle (#55, #58) | merged | [#87](https://github.com/phuc-minu/Khondi/pull/87) (delegated) | [#89](https://github.com/phuc-minu/Khondi/pull/89) | `03-codex-handoff.md` |
| [T0019](T0019-about-copy/) | About trust text without "live price" (#82) | merged | #101 (delegated) | #101 | `05-merge-record.md` |
| [T0020](T0020-ai-budget-adr/) | Architecture for signed-in AI budgeting (#95, epic #94) | merged (ADR-0002 v2 approved) | #100 | (T0021–T0026) | `01-spec.md` |
| [T0027](T0027-about-restyle/) | About page restyle (#55, #59) | merged | #102 (delegated) | #102 | `07-merge-record.md` |
| [T0021](T0021-estimate-provider/) | Estimate provider port and fixture adapter (#97) | merged | ADR-0002 v2 (#100) | #103 | `05-merge-record.md` |
| [T0022](T0022-estimate-api/) | Protected budget estimate API (#98) | merged (#104, #105) | ADR-0002 v2 (#100) | #104, #105 | `12-merge-record.md` |
| [T0023](T0023-clerk-sign-in/) | Clerk sign-in, /login, /home and the / redirect (#93) | merged | ADR-0002 v2 (#100); owner decisions on #95 | #106 | `09-merge-record.md` |
| [T0024](T0024-budget-page/) | Signed-in budget page /budget and /api/budget (#99) | merged | ADR-0002 v2 (#100); P1–P3 on #94 | #107 | `07-merge-record.md` |
| [T0025](T0025-anthropic-adapter/) | Claude estimate adapter and model comparison (#97) | merged | spec v1, #108 | [#109](https://github.com/phuc-minu/Khondi/pull/109) | `05-merge-record.md` |
| [T0028](T0028-clerk-core3-upgrade/) | Clerk Core 3 SDK upgrade (epic #94, blocks #96) | merged | #110 (spec v1) | #111 | `04-merge-record.md` |
| [T0029](T0029-openai-adapter/) | OpenAI estimate adapter and cross-vendor comparison (epic #94, #96) | merged (model: gpt-6-luna) | #113 (spec v1) | #114 | `06-merge-record.md` |
| [T0026](T0026-signed-in-e2e/) | Signed-in budgeting end-to-end verification and live smoke (#96, epic #94) | Part A merged; Part B (live smoke) pending | #116 (spec v1) | [Draft PR](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0026-signed-in-e2e) | `05-merge-record.md` |
| [T0030](T0030-estimate-breakdown/) | Illustrative breakdown and any destination (epic #94) | merged (re-run done; gpt-6-luna confirmed) | #118 (spec v1) | [Draft PR](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0030-estimate-breakdown) | `05-merge-record.md` |
| [T0033](T0033-fast-options/) | Anywhere in under five seconds (epic #94, after T0032) | merged; repeat live timing run passed (10 of 10) | #125 (v1), #133 (v2), #143 (v3) | #129, #134, #138 (B1), #139 (B2), #140 (C), #145 (v3) | `36-timing-report-2.md` |
| [T0037](T0037-country-city-options/) | Five city options for a country (epic #94, after T0035) | merged; live run passed (10 of 10) | #149 (spec v1) | [#150](https://github.com/phuc-minu/Khondi/pull/150), [#152](https://github.com/phuc-minu/Khondi/pull/152) | `09-live-run.md` |
| [T0040](T0040-believable-prices/) | Believable list prices (#164, epic #94) | merged; live run passed (12 of 12) | [#166](https://github.com/phuc-minu/Khondi/pull/166) (spec v1) | [#167](https://github.com/phuc-minu/Khondi/pull/167) | `08-live-run.md` |
| [T0041](T0041-getting-there/) | Say clearly whether getting there is included (#169, epic #94) | merged; live run passed (10 of 10) | [#183](https://github.com/phuc-minu/Khondi/pull/183) (spec v2), [#173](https://github.com/phuc-minu/Khondi/pull/173) (spec v1) | [#177](https://github.com/phuc-minu/Khondi/pull/177), [#180](https://github.com/phuc-minu/Khondi/pull/180), [#189](https://github.com/phuc-minu/Khondi/pull/189) | `17-live-run-3.md` |
| [T0031](T0031-destination-options/) | Five destination options (epic #94, after T0030) | merged (re-run: budget-anchoring defect, follow-up needed) | #118 (spec v1) | [Draft PR](https://github.com/phuc-minu/Khondi/pulls?q=is%3Apr+head%3Acodex%2FT0031-destination-options) | `05-merge-record.md` |
| [T0032](T0032-prompt-v4/) | Estimates must not anchor to the budget (prompt v4) (epic #94) | merged; live comparison: anchoring fixed, criterion 1 missed (19 of 20 valid) | #124 (spec v1) | #126, #157 | `09-live-comparison.md` |
| [T0042](T0042-phrundi-name/) | Show the name Phrundi (#172) | merged | #174 (spec v2) | [#178](https://github.com/phuc-minu/Khondi/pull/178), [#185](https://github.com/phuc-minu/Khondi/pull/185) | `09-claude-review-r1.md` |
| [T0034](T0034-azure-launch/) | Azure launch Bicep draft | merged | owner chat instructions (no spec PR) | #128, #141, #144 | `06-merge-record.md`, `10-merge-record.md` |
| [T0035](T0035-affordable-first/) | Show affordable places first (epic #94) | merged | #143 (spec v1) | [#148](https://github.com/phuc-minu/Khondi/pull/148) | `08-merge-record.md` |
| [T0038](T0038-country-polish/) | Country search polish (#153, epic #94) | merged | #156 (spec v1) | #160 | `05-merge-record.md` |
| [T0036](T0036-private-database/) | Private database network | merged | #146 (spec v1) | #151 | `12-merge-record.md` |
| [T0043](T0043-near-and-far/) | Mix nearby and farther places (#170, epic #94) | cancelled; second comparison failed, current instruction stays | [#175](https://github.com/phuc-minu/Khondi/pull/175) (spec v1), [#187](https://github.com/phuc-minu/Khondi/pull/187) (spec v2) | [#184](https://github.com/phuc-minu/Khondi/pull/184) | `09-review-evidence.md` |
| [T0039](T0039-honest-budget/) | Honest budget answers (#158, #127, epic #94) | merged; live run passed (list pricing follow-up #164) | [#162](https://github.com/phuc-minu/Khondi/pull/162) (spec v1) | #163 | `06-live-run.md` |
| [T0045](T0045-flaky-country-test/) | Country question focus race (#181) | approved for merge | test only | #188 | `04-claude-review-r1.md` |
| [T0046](T0046-lodging-prices/) | Realistic lodging prices (#186, epic #94) | awaiting-plan-approval | [#192](https://github.com/phuc-minu/Khondi/pull/192) (spec v1) | – | `01-spec.md` |

States: `awaiting-plan-approval`, `in-progress`, `needs-claude-review`, `needs-rework`, `ready-to-merge`, `needs-owner-approval`, `blocked`, `merged`, `cancelled`. An issue is closed only after its PR merged and the post-merge `e2e` job on `main` passed. Older task folders may say `ready-for-phil`; that state was retired on 2026-11-23 ([D0001](../decisions/D0001-claude-merges-code.md)).
