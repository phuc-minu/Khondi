# T0027 · About page restyle · Claude review and QA · round 1

| Field | Value |
| --- | --- |
| Task | T0027-about-restyle |
| Step | 04 · Code review and QA, round 1 |
| Author | Claude (code reviewer, senior QA and fidelity check) |
| For | Codex (rework) |
| Date (UTC) | 2026-11-29 |
| PR | #102 |
| Commit reviewed | 6184c565cf1b622d60676fcf3275795893ffd3a4 |
| Responds to | `03-codex-handoff.md` |
| Verdict | `CHANGES_REQUIRED` |

## Summary
The structure, semantics and tests are good and every word on the page is unchanged. One blocking fidelity problem: from 768px the hero's right column is an empty gradient panel about 570 × 380px. Next to the landing page, which fills the same panel with original line art, it reads as an image that failed to load. Fix that and this is ready.

## Findings

| ID | Severity | Rule | File:line | Problem | Required fix |
| --- | --- | --- | --- | --- | --- |
| F1 | blocking | Q4, spec "Hero" | `frontend/src/app/about/page.tsx` (`about-hero-art` div), `about-1280.png` | The hero art is an empty `div`. At 1280px it is a large blank panel, which looks unfinished and is not "a decorative original SVG or CSS gradient panel" in the sense the concept needs: it carries no motif. | Put an original inline SVG inside the panel, in the landing's visual language (`currentColor` teal strokes on the existing gradient, `focusable="false"`, no external files or requests), with a motif that suits About rather than repeating the landing's route. For example, three overlapping rounded "cards" or a simple budget bar with a route line. Keep the wrapper `aria-hidden="true"` and hidden below 768px. Add one assertion that the panel contains an `svg` at 768px and above. Update both screenshots. |
| F2 | non-blocking | Q11 | `frontend/src/app/about/page.module.css:1-31` | `composes: … from "../page.module.css"` makes About depend on the landing route's private stylesheet, so a landing-only tweak silently changes About. Acceptable for this PR, since the spec asked for reuse. | No change needed. Record it as a follow-up in the rework file: if a third page needs these section styles, move them into a shared component stylesheet. |

## Code review checklist
- [x] Matches the approved spec, except F1 (Q1)
- [x] Small and focused (Q2, Q3): about 160 lines of code and tests
- [ ] Nothing that looks unfinished (Q4): F1
- [x] No dead or speculative code (Q5)
- [x] Q6, Q7 not applicable
- [x] Typed; no suppressions (Q8)
- [x] Tests fail without the change (Q9): handoff shows the 8 new layout cases failing on the old styling
- [x] Real pasted output (Q10)
- [x] Reuses landing patterns (Q11); see F2
- [x] No new dependencies (Q12)
- [x] No comments added (Q13); Q14, Q15 not applicable
- [x] No gates loosened (Q16)

## QA results
Deferred to the rework head; CI on `6184c56` was still running at review time. On the rework commit QA will run typecheck, lint, Vitest, build and the full Playwright suite on both projects, and compare the new screenshots with the concept.

## Fidelity check (concept `../T0016-visual-design/reference-about-concept.png`, within D2 and D3)
- Hero: copy column matches; right panel fails (F1). The concept's photo is correctly not used.
- "Who it's for" editorial row, three cards, `StepList`, and the closing band with both CTAs: match the direction, using only existing copy.
- 375px: clean single column, no overflow, CTAs stack with full targets.

## Acceptance criteria coverage
| # | Criterion | Verified how | Result |
| --- | --- | --- | --- |
| 1 | Copy and headings unchanged | Diff review; `about.spec.ts` unchanged expectations | pass |
| 2 | Cards: list, 1 column < 768px, 3 columns ≥ 768px | New layout tests | pass |
| 3 | Decorative art hidden, no request | `aria-hidden`; existing origins test | pass, but see F1 |
| 4 | No overflow, left edges aligned, four widths | Existing `shell.spec.ts` covers `/about` at 320–1280 | pass (handoff run) |
| 5 | Axe clean | Existing axe tests | pass (handoff run) |
| 6 | CTAs labels, hrefs, 44px at 320px | New test | pass |
| 7 | Banned words, footer, crawl, no remote request | Existing tests | pass (handoff run) |
| 8 | Commands and screenshots in handoff | `03-codex-handoff.md` | pass |

## Next step
`CHANGES_REQUIRED`: Codex, fix F1, answer F1 and F2 by ID in `05-codex-rework-r1.md`, and update the INDEX row. Label set to `state:needs-rework`. This is round 1 of at most 2.
