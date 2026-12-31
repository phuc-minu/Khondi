# T0042 · Show the name Phrundi · Spec

| Field | Value |
| --- | --- |
| Task | T0042-phrundi-name |
| Step | 1 · Spec (Gate 1 proposal) |
| Author | Claude (architect) |
| For | Phil (approval), then Codex (implementation) |
| Date (UTC) | 2026-12-31 14:56 |
| Spec version | v1 |
| Based on | `main` at `9135088` |
| Product review | [Codex Product Manager, #172](https://github.com/phuc-minu/Khondi/issues/172#issuecomment-8257253297), P1 |
| Related | #172 |

## Goal
As a visitor, I want to see one name, Phrundi, on every page, so I know I am using the same service throughout.

## Already decided by Phil (2026-12-31)
The visible name is **Phrundi**. The address will be **phrundi.com**, which Phil will register. **khondi.com** will not redirect.

## Two releases
| Release | What changes | When |
| --- | --- | --- |
| **1. Name (this spec)** | Everything visitors read, the logo mark and the browser icon | After this spec is approved |
| 2. Address (its own spec) | `phrundi.com` and `www.phrundi.com`, certificates, DNS and sign-in domains | After Phil registers the domain |

Splitting them means a domain or sign-in problem cannot hold up the name.

## What the visitor sees
A direct swap of the name. No other wording changes.

| Place | New text |
| --- | --- |
| Home title | Phrundi — Plan the right trip for your budget |
| Other page titles | [Page] — Phrundi, for example "Sign in — Phrundi" |
| Header | Phrundi, with "Your budget, your trip" below |
| Home section | Why Phrundi is different |
| About page | About Phrundi; Where Phrundi is today; the same swap in its text and description |
| Sample trip button | About Phrundi |
| Planner notice | Phrundi sends your trip details to an AI provider to generate your estimate. |
| Footer | Phrundi uses cookies only to keep you signed in. No analytics. · © 2026 Phrundi |

**Logo mark and browser icon.** The K becomes a P in the same style, with the same colours, line width and gold dot. The letter path is `M10 24V8h6a5 5 0 0 1 0 10h-6`. I rendered it at 160, 32 and 16 px and it reads clearly as a P. The icon file becomes `/phrundi.svg`, so browsers do not keep showing the old one.

## Decisions
| # | Decision | Reason |
| --- | --- | --- |
| D1 | **Internal names stay** (list below) | Visitors never see them, and renaming them could break the running setup |
| D2 | **The sign-in screen's name is a Clerk setting**, not code | Clerk supplies that screen and its emails. Phil changes one field, see below |

## Scope
**Web only**
1. The text in the table, in `frontend/src`.
2. The mark in `BrandMark.tsx`, and the icon file and its link.
3. Browser tests that check the old name or icon.
4. One new browser check: no public page, title or description contains "Khondi".

**Out of scope:** the domain defaults in `infra/azure`, DNS, certificates, Clerk domains, any deployment, and other wording or design. These internal names also stay: the GitHub repository, `khondi_api`, `khondi-web`, log names, containers, databases, `KHONDI_*` settings, the test account's email, agent skills, and past task records.

## Clerk setting (Phil, at merge time)
In the Clerk dashboard, change the **application name** to **Phrundi**. This changes the name on the sign-in screen and in sign-in emails. No key, domain or login method changes. Codex and Claude do not touch Clerk. Until it is changed, the sign-in screen can still show the old name.

## Acceptance criteria
1. Home, About, sample trip, Plan, AI estimate, Sign in and "Sign-in is not configured" show no "Khondi" in visible text, title, description or accessible names.
2. The texts in the table appear exactly as written.
3. The header link's accessible name is "Phrundi Your budget, your trip" and it opens Home. The sample trip's "About Phrundi" button opens About.
4. The P mark shows in the header and footer and stays hidden from screen readers. `/phrundi.svg` loads and is the page icon.
5. At 320 px, the brand and Menu button fit on one row with no clipping or sideways scrolling. Both are at least 44 × 44 px with visible keyboard focus. Escape closes the menu and returns focus.
6. Sign-in, and the existing empty, limit and error messages, behave as before.
7. All lint, type, unit, browser and CI jobs pass with real output. No API, dependency or infrastructure change.
8. **After the Clerk change:** Claude confirms with the test account that the sign-in screen says Phrundi. Phil confirms the name in one real sign-in email, because test accounts do not receive any.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1–5 | Playwright on desktop and mobile | The name, icon and layout on each page |
| 6, 7 | existing suites | Nothing else changed |
| 8 | manual check | Clerk shows the new name |

## Dependencies
None for this release.

## Risks
- **Mixed names for a while.** The address bar shows the old or local address until release 2, and the sign-in screen shows the old name until the Clerk setting changes.
- **The name is not checked.** Nobody has confirmed that `phrundi.com` is available, or looked for trademark conflicts. I recommend registering the domain before the code merges, so the site does not take a name whose address you cannot get.

## Size
About 25 changed lines plus tests. One PR.

## Approval request
Phil, merging this PR approves **T0042 spec v1**: the name swap, the P mark and icon, and shipping the name before the address. It does not approve any domain, DNS, certificate, Clerk domain or deployment change. No AI cost.
