# D0002 · Codex is the Product Manager

| Field | Value |
| --- | --- |
| Decision by | Product Owner Phil (GitHub `@phuc-minu`) |
| Date | 2026-12-25 |
| Given to | The Claude orchestrator session for this project, directly |
| Recorded by | Claude |
| Scope | The whole Khondi project |
| Status | In force once the PR that adds this file merges. Permanent until Phil changes it |

## The owner's words

> go ahead with both, make Codex the Product Manager and make it a permanent change.

## Why

ChatGPT had to be started by hand, with text copied between tools for every product question. T0030, T0031 and T0032 went from the owner's request straight to a Claude spec with no product review. The docs also disagreed: the workflow required Product Manager-approved requirements before Gate 1, while the task guide called the review optional.

## What changes

1. **Codex holds the Product Manager role**, replacing ChatGPT. Claude starts the session directly; Phil copies nothing.
2. **Product review comes before the spec for every user-visible change**, meaning any change to what travellers see or can do. Codex writes the user story, acceptance criteria (including failure and empty states), priority and open questions. The spec links them, and Claude does not ask Phil for Gate 1 approval without that link.
3. **Small fixes and technical work skip product review**: bug fixes that restore approved behaviour, refactoring, tests, infrastructure and docs. The spec, if there is one, says why it was skipped.
4. **Product work uses its own Codex session**, never the one that implements the same task, so product advice is not shaped by what is easy to build.
5. **Phil gets one approval request** covering the story and the spec together, with any open questions.

## What does not change

- The Product Manager recommends; only Phil approves (Gate 1). Product advice never authorizes implementation, a merge, spending or anything on the hard boundary.
- Claude still writes specs, reviews, runs QA and merges under [D0001](D0001-claude-merges-code.md).
- Phil can ask ChatGPT, or anyone else, for an outside opinion at any time. It is advice.
- Earlier records that name ChatGPT as Product Manager stay as written. They describe what happened then.
