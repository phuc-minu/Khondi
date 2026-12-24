# T0034 · Optional Redis and West US 3 · 2026-12-24 UTC

The owner requested optional Redis and West US 3 in the local Azure draft. No deployment or push. This supersedes the Redis prerequisite in the previous handoff. Use an image containing this API change before serving.

The API omits the Redis probe for missing and empty URLs. Configured URLs still validate at startup and participate in readiness. Queue diagnostics require a URL. PostgreSQL stays mandatory. The worker and local Compose stack retain Redis. The Azure workload has no Redis environment variable, vault reference or secret grant. All regional defaults now use westus3.

Local verification with synthetic inputs. Initial regression cases and standalone Bicep build exit codes follow.

```text
6 failed, 25 deselected, 11 warnings in 15.02s
params 0
certificates.bicep 0
dns.bicep 0
identity.bicep 0
main.bicep 0
workloads.bicep 0
```

No live cloud action or service-backed integration tests. Check regional capacity and run stack tests before release.

Final mypy --strict, Ruff lint and format, and pytest for test_api, test_settings and test_worker excluding integration and stack tests:

```text
Success: no issues found in 46 source files
All checks passed!
48 files already formatted
39 passed, 7 deselected, 11 warnings in 8.54s
```
