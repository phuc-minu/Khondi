# T0027 · About page restyle · Spec

| Field | Value |
| --- | --- |
| Task | T0027-about-restyle |
| Step | 1 · Spec (delegated Gate 1, see `../T0010-website-epic53/02-claude-delegated-signoff.md`; direction per `../T0016-visual-design/03-claude-design-review.md`) |
| Author | Claude (architect) |
| For | Codex (implementation) |
| Date (UTC) | 2026-11-29 |
| Spec version | v1 |
| Related | #55, #59, epic #53; T0012 (About page), T0017 (tokens and shell), T0015 (landing patterns), T0019 (About copy fix); concept `../T0016-visual-design/reference-about-concept.png` |

## Numbering note
The T0016 design review planned this work as "T0019 About restyle". That ID was then used for the #82 copy fix (merged in #101), and T0020–T0026 are reserved by ADR-0002. This task is the planned About restyle under a new ID.

## Goal
Make `/about` look like the approved concept using the T0017 tokens and the landing page's patterns. Every word, heading and link stays exactly as it is today.

## Precondition
T0017, T0015 and T0019 are merged into `main`. Branch from `main`; no stacked PRs.

## Scope
**In scope** (`frontend/src/app/about/`, tests; shared components only if reused unchanged)
- **Hero:** h1 "About Khondi" and the intro paragraph as the lead, in the landing hero treatment: copy column plus a decorative, `aria-hidden` original SVG or CSS gradient panel from 768px (no photo, Owner decision D3). Reuse the landing's existing approach; do not copy concept imagery.
- **"Who it's for":** an editorial row, heading left and the existing paragraph right from 768px, stacked below.
- **"What makes it different":** the existing three list items become three cards in a list (keep `ul`/`li` semantics), one column below 768px and three from 768px. Each card holds only its existing sentence, with an optional decorative `aria-hidden` icon. No new headings or copy (Owner decision D2).
- **"How it works":** the existing `StepList`, unchanged.
- **"Where Khondi is today":** a quiet band (`--color-surface-subtle` or the landing `.sample` treatment) holding the heading, the existing paragraph and the existing two CTAs (Start planning, See example trip).
- Sections use the T0017 `.container`, token spacing, radii and shadows; match the landing's section rhythm. Reuse landing styles where identical rather than duplicating them (Q11); if a style must be shared, move it into a component only when both pages use it unchanged.

**Out of scope:** photos, the concept's extra copy ("Travel planning built around real budgets", the fourth card, card headings, "Our mission", the checklist, "See How It Works" button, audience cards), social icons, new routes, header or footer changes, other pages, copy changes of any kind.

## Acceptance criteria
1. Title, one h1, h2 order ("Who it's for", "What makes it different", "How it works", "Where Khondi is today") and every text node on the page are unchanged; the existing `about.spec.ts` assertions still pass without edits to their expected text.
2. "What makes it different" is still a list with three items, rendered as cards: one column below 768px, three columns at 768px and above (Playwright measures positions).
3. Decorative art is `aria-hidden="true"`, makes no network request and is not an image file from the concept.
4. At 320, 375, 768 and 1280px: no horizontal overflow, the content's left edge matches the header's, text wraps at word boundaries.
5. No axe violations, including color contrast, at desktop and mobile.
6. Both CTAs keep their labels and destinations and have a 44px minimum target at 320px.
7. Banned-word, footer-sentence, link-crawl and no-remote-request checks stay green.
8. Typecheck, lint, unit tests, build and Playwright (desktop and mobile) pass, with real output in the handoff (Q10). Include desktop and 375px screenshots in the handoff for the fidelity review.

## Test plan
| Criterion | Test type | What the test proves |
| --- | --- | --- |
| 1 | Playwright `about.spec.ts` (existing) | Copy and structure unchanged |
| 2 | Playwright, new | Card layout per breakpoint, list semantics |
| 3 | Playwright, new | Art hidden from assistive tech; no extra requests |
| 4 | Playwright, new or extended | Overflow and left-edge alignment at four widths |
| 5 | Playwright axe (existing pattern) | Accessibility |
| 6, 7 | Playwright (existing) | No regression |
| 8 | CI quality gates | Standard checks |

## Dependencies
None.

## Risks and open questions
None blocking. Photos and the concept's extra copy wait on D2 and D3 as recorded in T0016.

## Size
About 150–250 changed lines of CSS, markup and tests. One PR.

## Approval
Signed off under the epic #53 delegation (see Step). Codex records this in `02-approval.md` and implements on branch `codex/T0027-about-restyle`. After Claude's review, Claude compares the screenshots with the concept for fidelity, within D2 and D3.
