# T0033 · Five usable destinations in under five seconds

Product proposal v1 · 2026-12-24 UTC · ChatGPT Product Manager · P1 · [Epic #94](https://github.com/phuc-minu/Khondi/issues/94)

Phil asked for an Anywhere wait under five seconds and excluded Haiku. A traveller comparing places needs prices before deciding which breakdown to read. [T0031](../T0031-destination-options/01-spec.md) generates every explanation up front. Its [comparison](../T0031-destination-options/06-comparison-report.md) does not establish a browser latency baseline.

## Acceptance

1. For blank or Anywhere, measure from valid form submission until all five distinct cards are painted and keyboard actionable. Include authentication checks, network, retries, validation and rendering. A loading indicator or partial list cannot stop the clock.
2. Each of the ten T0031 blank cases must finish in **under 5,000 ms** on the signed-in local stack with `gpt-6-luna` and fresh results. Include the first request. Record each duration, median, maximum, errors and environment. An error, timeout, duplicate or missing card fails the case. Report misses even if a retry succeeds. This is a release sample, not a production guarantee.
3. Show destination, one short reason, estimated total, difference from budget and AI estimate disclosure. Keep closest first and show overages honestly. Preserve [T0032](https://github.com/phuc-minu/Khondi/pull/124) pricing independence, T0031 travel disclaimers and all named-destination behavior. Exclude Haiku from comparisons and fallback. The next T0032 comparison remains Luna and Sonnet only.
4. Measure first detail load separately. Opening a second place may require another call. Reopening a loaded place is immediate for the current report. No detail latency target was requested.

## Proposed change to T0031 D2

Keep one daily estimate per report. Replace eager generation with a short list request and a detail request per newly opened destination. This avoids generating unused prose. Streaming full reports still makes the fifth card wait, and parallel generation spends on every place.

1. **API and provider fixtures.** After T0032, version the Anywhere contract across the estimate service, prompts, adapters and typed clients. Request only names, reasons and the six category amounts in cents. Compute totals and differences on the server. Validate count, uniqueness, currency and amounts before showing any card.
2. **Details and limits.** Bind the original trip and validated category amounts to the signed-in owner, report and option using short-lived authenticated state. Do not trust client prices. Request explanations and items only for that selection. Reject changed totals or items that fail to reconcile. Denied, expired, altered or cross-user requests must make zero provider calls. Keep trip text out of logs and persistent browser storage.
3. **Accounting.** Enforce one daily unit at list creation and at most five successful distinct detail loads per report. Coalesce concurrent opens and bound retries server-side. Reserve the worst case before every provider attempt, including retries, against the existing $20 monthly limit. Retain the full reservation for unknown usage. A denied detail leaves the list usable. Document measured token ceilings and maximum cost for a list plus five details before rollout.
4. **Budget page.** Show an accessible loading status immediately. Keep cards visible while a selection loads. On success focus the breakdown heading and on Back restore card focus. On failure show an inline retry or an expiry message with a new-search action. Ignore stale replies after switching options or submitting again. Clear in-memory details on new search or sign-out. Verify at 320 and 390 px and desktop with keyboard and axe.

## Evidence and approval

Split work into backend contract and accounting, then web integration and end-to-end tests. Keep the existing path working until both are ready. Cover malformed results, reconciliation, stale replies, replay, concurrent opens, timeouts, quota exhaustion and named-trip regression with deterministic fixtures. Verify request counts in Playwright. Fixture timings cannot certify live speed.

Phil, please review this proposal for the change to on-demand details. Claude architecture and QA review should cover state lifetime, replay protection and costs before implementation. No deployment, provider change or paid run is authorized here. Obtain a separate live measurement budget before testing. Do not reuse T0032 funds. Stop before any attempt whose worst case would exceed the approved test budget, including unreported usage.
