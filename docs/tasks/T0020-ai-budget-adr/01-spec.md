# T0020 · Architecture for signed-in AI budgeting · Spec

| Field | Value |
| --- | --- |
| Task | T0020-ai-budget-adr |
| Step | 1 · Spec (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (T0021 onward) |
| Date (UTC) | 2026-11-29 |
| Spec version | v2 (review fixes: `/` in middleware scope, atomic spend reservation, site-wide cookie copy) |
| Related | #95 (this), epic #94, #93, #96–#99; [ADR-0002](../../architecture/ADR-0002-signed-in-ai-budgeting.md) |

## Goal
Get the owner's approval of one versioned design for Clerk sign-in and the live AI budget estimate, so the implementation tasks can start without further design questions.

## Context
#95 requires "explicit owner approval of the exact ADR version before coding". The epic touches the hard boundary (sign-in and personal data, provider credentials, paid API calls), so it is outside the website delegation and needs Phil's Gate 1 approval.

## Scope
**In scope:** [ADR-0002 v2](../../architecture/ADR-0002-signed-in-ai-budgeting.md): routing, Clerk integration, API verification, request/response contract, provider port and selection, limits, privacy and retention, configuration, UI states, QA plan and the task split T0021–T0026.

**Out of scope:** any code, dependency, migration, secret, account creation, paid call or deployment. Live quotes (#14), saved trips, booking and payments.

## Acceptance criteria
1. ADR-0002 answers every item #95 lists: Clerk integration and trade-offs, redirects, post-login and sign-out destinations, public routes, safe redirect validation, FastAPI session verification, identity data minimization, secret storage, local and hosted configuration, fixture-based CI, the request/response contract, provider evaluation, privacy, retention, token limits, estimated spend, UI states and a QA plan.
2. Every hard-boundary item is a separate, named owner decision (O1–O4), and the ADR says that approving it does not authorize spending or deployment.
3. Open product questions are listed (P1–P4) for the Product Manager.

## Dependencies
None in this PR. The ADR names the dependencies the later tasks will add (`@clerk/nextjs`, `clerk-backend-api`, one vendor SDK), each to be justified in its own handoff (Q12).

## Risks and open questions
See ADR-0002 "Owner decisions requested" and "Product questions". The main risk is Clerk on public pages. The ADR keeps Clerk code off public pages, and requires the site-wide footer's "doesn't use cookies" line to change in the same PR that adds sign-in, since a signed-in browser sends the session cookie everywhere on the site.

## Size
Docs only, about 300 lines.

## Approval request
Phil, please approve ADR-0002 **v2** by merging this PR (O0), and answer O1–O4 on #95 or in this PR. Backend tasks T0021 and T0022 can start as soon as it merges; T0023, T0024 and T0026 wait for the Clerk keys (O1), and T0025 waits for O3.
