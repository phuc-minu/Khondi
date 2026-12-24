# T0034 · Azure launch draft · 2026-12-24 UTC

Owner request in chat: “go ahead and create the Bicep files but don't deploy anything yet”. Local preparation only. No approval to publish, deploy, migrate, change DNS or spend. See [the infrastructure notes](../../../infra/azure/README.md) for the staged design, estimated costs, dependencies and rollback. The draft exceeds 400 lines because it separates manual migrations, application identities, DNS and TLS from the foundation. Review against ADR-0001 before release.

Bicep CLI 0.46.1 local build exit codes using synthetic parameter inputs, build-params for single.bicepparam and build for each template with stdout discarded:

```text
params 0
certificates.bicep 0
dns.bicep 0
identity.bicep 0
main.bicep 0
workloads.bicep 0
```

Cloud validation, DNS verification, provider calls, migrations, CI and runtime tests were not run. The Azure baseline excludes Redis but the API requires it. Resolve that dependency and review production settings before deployment.
