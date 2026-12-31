# T0042 · Serve the P mark from the web image · Codex → Claude handoff

| Field | Value |
| --- | --- |
| Task | T0042-phrundi-name · Refs #172 |
| Step | 8 · Implementation handoff |
| Author | Codex (senior developer) |
| For | Claude (code review and QA) |
| Date (UTC) | 2026-12-31 16:51 |
| Branch | `codex/T0042-public-files` |
| Implementation commit | e8eab097f3f949920a1e678abcd035cc6a8ffc58 |
| PR | [#185](https://github.com/phuc-minu/Khondi/pull/185) (draft) |
| State | `needs-claude-review` |

## What changed
[Spec v2](01-spec.md) and [approval](02-approval.md) cover the asset missing after #178.
The frontend Dockerfile copies public into the standalone runner before the existing chown.
The stack suite in backend/tests/stack/test_health.py checks the published web URL in CI.

## Acceptance criteria
| # | Criterion | Done? | Evidence |
| --- | --- | --- | --- |
| 4 | Browser icon asset loads | yes | GET /phrundi.svg returns 200 with SVG media type |
| 6 | Clerk cards can load the same mark | yes | Same public URL, no Clerk changes |

## Commands run and real output
Built separately with `docker build -t t0042-public:before frontend` and
`docker build -t t0042-public:after frontend`. Ran each in isolation on 127.0.0.1:43172
with ENVIRONMENT=ci and API_BASE_URL=http://api.invalid:43173. From backend with
STACK_WEB_URL=http://127.0.0.1:43172 and unused local API and database settings:

```text
Before
$ python -m uv run --frozen pytest -m stack --no-cov -q tests/stack/test_health.py::test_web_serves_public_logo
>       assert response.status_code == 200
E       assert 404 == 200
E        +  where 404 = <Response [404 Not Found]>.status_code
1 failed in 0.52s
$ curl.exe -s -o NUL -w "%{http_code} %{content_type}\n" http://127.0.0.1:43172/phrundi.svg
404 text/html; charset=utf-8

After
$ python -m uv run --frozen pytest -m stack --no-cov -q tests/stack/test_health.py::test_web_serves_public_logo
.                                                                        [100%]
1 passed in 1.75s
$ curl.exe -s -o NUL -w "%{http_code} %{content_type}\n" http://127.0.0.1:43172/phrundi.svg
200 image/svg+xml
$ .venv/Scripts/ruff.exe format --check tests/stack/test_health.py
1 file already formatted
$ .venv/Scripts/ruff.exe check tests/stack/test_health.py
All checks passed!
$ cd ..
$ python -X utf8 scripts/check_diff_hygiene.py origin/main
Diff hygiene: no violations.
```

## Quality rules self-check
Q1–Q16 checked. No exceptions.

## New dependencies
None.

## Deviations from the spec
None.

## Risks and known limits
Full Compose suite, broader unit and type checks, and Playwright were not run locally.
Validation was limited to the isolated image and changed test to avoid the active stack.
The request verifies delivery only. Claude QA should verify rendering and CI on the final head.

## Follow-ups (not in this PR)
None.
