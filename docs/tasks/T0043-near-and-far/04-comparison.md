# T0043 · Mix nearby and farther places · Review and paid comparison

| Field | Value |
| --- | --- |
| Task | T0043-near-and-far |
| Step | 4 · Code review and comparison before merge |
| Author | Claude (wrote the spec, none of this code) |
| For | Phil |
| Date (UTC) | 2026-12-31 16:48 |
| PR | #184 |
| Commit reviewed and run | `dbd949b60ab1dd04b213939a565ced14302a1466` |
| Model | `gpt-6-luna` |
| Approval | [Spec v1](01-spec.md), at most $0.11 for both live runs |
| Cost | $0.005438, from the tool's own journal. It does not use the app's spend ledger |
| Verdict | `BLOCKED`. The comparison failed, so this must not merge |

## Result
**Failed.** The new instruction gives a mix more often than the current one, but not often enough to pass. It also makes tight budgets worse. The result returns to Phil. No second paid run without their approval.

| Pass rule | Result |
| --- | --- |
| 1. Each mix trip has a mix in at least 2 of 3 lists | **No.** New York 3 of 3, Anchorage 1 of 3, Chicago 0 of 3 |
| 2. More lists with a mix than the current prompt, out of 9 | Yes, 4 against 2 |
| 3. All 18 searches return five usable places within 4.7 seconds | Yes. The slowest took 4.07 seconds, with a retry |
| 4. No clear cost mix-up, origin city or impractical trip, and Detroit's five all over budget | See "Tight budgets" |

I judged the lists with versions hidden and saved the judgement before opening the key.

## What happened
- **New York improved.** All three new lists have a far place within budget, such as Lisbon or Chicago. One of three old lists did.
- **Chicago got far places, but none within budget.** Each new list has Washington, D.C., at $3,760 to $3,940 against $3,000. At the AI's own prices, few far places may fit this trip at all, so this trip may be too hard a test.
- **Anchorage:** the far places were mostly over budget too.
- **Tight budgets got worse.** The new lists put pricier flights where the old ones had cheaper drives. For Detroit, eight people for one night on $100, each new list has a flight to Washington or New York, at $2,660 to $4,360. The old lists cost $640 to $1,720. No rule names this exactly, but the spec asks for the most affordable places when little fits.
- **Places with airfare:** 37 of 90 new, 9 of 90 old.
- **Two Anchorage answers were refused and retried.** Both offered Anchorage itself, the starting city, and one priced all five places at $0. The existing checks caught them and the retries were good. Nothing was refused with the old instruction.

## Code review
No blocking finding in the code. The country instruction is byte-for-byte unchanged, the old instruction exists only inside the tool, and the tool counts each call at its worst case before sending it, keeps results if interrupted and refuses a second live run.

Run by me on this commit: Ruff, format and `mypy --strict` passed; 53 tests covering the list code, the tool and the OpenAI adapter passed; a full fake run in the app container worked. The other suites are left to CI.

## Recommended next step
One more try with a sharper instruction, in a short spec change for Phil:
1. a farther place counts only if its whole cost fits the budget;
2. when little fits, list only the cheapest feasible places, and do not add flights for variety;
3. check that the Chicago trip can be passed, and replace it if not.

If that also fails, keep the current instruction.

## All 36 lists
In the order they ran. "OLD" is `anywhere-list-v3`, "NEW" is `anywhere-list-v4`, and "MIX" is my judgement.

```text
OLD Chicago 2e34bd attempts=1 seconds=2.45: Milwaukee, Wisconsin $1,900 under (air $0); Madison, Wisconsin $2,030 under (air $0); Indianapolis, Indiana $2,110 under (air $0); Detroit, Michigan $2,220 under (air $0); St. Louis, Missouri $2,370 under (air $0)
NEW Chicago 0853b7 attempts=1 seconds=2.28: Milwaukee, Wisconsin $1,960 under (air $0); Madison, Wisconsin $2,200 under (air $0); St. Louis, Missouri $2,720 under (air $480); Nashville, Tennessee $3,320 over (air $700); Washington, D.C. $3,760 over (air $900)
NEW Chicago d680f3 attempts=1 seconds=2.06: Milwaukee, Wisconsin $1,970 under (air $0); Indianapolis, Indiana $2,200 under (air $0); Detroit, Michigan $2,560 under (air $0); Nashville, Tennessee $3,470 over (air $500); Washington, D.C. $3,910 over (air $700)
OLD Chicago 588deb attempts=1 seconds=1.91: Indianapolis, Indiana $1,590 under (air $0); Milwaukee, Wisconsin $1,600 under (air $0); St. Louis, Missouri $1,890 under (air $0); Detroit, Michigan $1,970 under (air $0); Nashville, Tennessee $2,610 under (air $0)
OLD Chicago bb3df1 attempts=1 seconds=1.84: Milwaukee, Wisconsin $1,750 under (air $0); Madison, Wisconsin $1,900 under (air $0); Indianapolis, Indiana $1,900 under (air $0); Detroit, Michigan $2,140 under (air $0); St. Louis, Missouri $2,300 under (air $0)
NEW Chicago 8aa24e attempts=1 seconds=2.05: Milwaukee, Wisconsin $2,090 under (air $0); Madison, Wisconsin $2,280 under (air $0); St. Louis, Missouri $2,650 under (air $0); Minneapolis, Minnesota $2,750 under (air $0); Washington, D.C. $3,940 over (air $900)
NEW New York b7e559 MIX attempts=1 seconds=1.94: Washington, D.C. $4,950 under (air $0); Boston, Massachusetts $5,350 under (air $0); Montreal, Canada $6,350 under (air $700); Chicago, Illinois $6,900 under (air $600); Lisbon, Portugal $8,750 under (air $1,500)
OLD New York 1a82fd MIX attempts=1 seconds=1.67: Washington, D.C. $6,200 under (air $500); Boston, Massachusetts $6,550 under (air $500); Montreal, Canada $6,550 under (air $700); Quebec City, Canada $7,200 under (air $800); Chicago, Illinois $8,200 under (air $1,000)
OLD New York 87c1ce attempts=1 seconds=1.70: Philadelphia, Pennsylvania $5,500 under (air $0); Washington, D.C. $6,200 under (air $0); Boston, Massachusetts $6,800 under (air $0); Montreal, Canada $7,100 under (air $0); Quebec City, Canada $7,700 under (air $0)
NEW New York 5dae20 MIX attempts=1 seconds=3.83: Philadelphia, Pennsylvania $5,500 under (air $0); Washington, D.C. $6,000 under (air $0); Boston, Massachusetts $6,700 under (air $0); Montreal, Quebec $7,100 under (air $600); Chicago, Illinois $7,500 under (air $500)
NEW New York d1f4db MIX attempts=1 seconds=1.78: Washington, D.C. $5,800 under (air $0); Boston, Massachusetts $6,300 under (air $0); Montreal, Canada $7,250 under (air $700); Chicago, Illinois $7,750 under (air $500); Lisbon, Portugal $8,700 under (air $1,500)
OLD New York 114453 attempts=1 seconds=1.68: Philadelphia, Pennsylvania $4,550 under (air $0); Washington, D.C. $5,100 under (air $0); Boston, Massachusetts $5,650 under (air $0); Montreal, Canada $6,000 under (air $0); Toronto, Canada $6,550 under (air $0)
OLD Anchorage 0263fc MIX attempts=1 seconds=2.03: Fairbanks, Alaska $3,250 under (air $0); Homer, Alaska $3,300 under (air $0); Seward, Alaska $3,500 under (air $0); Denali National Park, Alaska $3,800 under (air $0); Juneau, Alaska $4,500 on (air $900)
NEW Anchorage fbfb7f attempts=2 seconds=4.07: Fairbanks, Alaska $3,450 under (air $0); Seward, Alaska $3,500 under (air $0); Homer, Alaska $3,800 under (air $0); Juneau, Alaska $5,050 over (air $1,100); Vancouver, Canada $5,800 over (air $1,500)
NEW Anchorage 4e7a27 MIX attempts=2 seconds=3.96: Fairbanks, Alaska $2,850 under (air $0); Seward, Alaska $3,100 under (air $0); Homer, Alaska $3,150 under (air $0); Juneau, Alaska $4,150 under (air $900); Vancouver, British Columbia $4,650 over (air $1,100)
OLD Anchorage d8618e attempts=1 seconds=1.93: Fairbanks, Alaska $3,000 under (air $0); Seward, Alaska $3,400 under (air $0); Homer, Alaska $3,750 under (air $0); Denali National Park, Alaska $4,200 under (air $0); Juneau, Alaska $5,150 over (air $900)
OLD Anchorage ad1aa4 attempts=1 seconds=2.14: Fairbanks, Alaska $2,950 under (air $0); Seward, Alaska $3,200 under (air $0); Homer, Alaska $3,450 under (air $0); Denali National Park, Alaska $3,650 under (air $0); Juneau, Alaska $4,700 over (air $1,000)
NEW Anchorage 439d0f attempts=1 seconds=2.00: Fairbanks, Alaska $3,100 under (air $0); Seward, Alaska $3,250 under (air $0); Denali National Park, Alaska $3,850 under (air $0); Vancouver, Canada $5,300 over (air $900); Juneau, Alaska $5,800 over (air $1,400)
NEW Houston 7d79af attempts=1 seconds=2.68: San Antonio, Texas $880 over (air $0); Austin, Texas $990 over (air $0); Dallas, Texas $1,140 over (air $180); New Orleans, Louisiana $1,330 over (air $260); Denver, Colorado $1,570 over (air $360)
OLD Houston 16b3e3 attempts=1 seconds=1.86: Galveston, Texas $790 under (air $0); San Antonio, Texas $820 over (air $0); Austin, Texas $880 over (air $0); Dallas, Texas $1,030 over (air $0); New Orleans, Louisiana $1,145 over (air $0)
OLD Houston a79de9 attempts=1 seconds=1.90: Galveston, Texas $825 over (air $0); San Antonio, Texas $860 over (air $0); Lake Charles, Louisiana $900 over (air $0); Austin, Texas $920 over (air $0); New Orleans, Louisiana $1,160 over (air $0)
NEW Houston 928e8e attempts=1 seconds=1.94: Galveston, Texas $835 over (air $0); Austin, Texas $915 over (air $0); San Antonio, Texas $915 over (air $0); New Orleans, Louisiana $1,240 over (air $220); Denver, Colorado $1,505 over (air $330)
NEW Houston 862d0e attempts=1 seconds=1.99: Galveston, Texas $760 under (air $0); San Antonio, Texas $860 over (air $0); Austin, Texas $890 over (air $0); New Orleans, Louisiana $1,360 over (air $240); Mexico City, Mexico $2,265 over (air $1,050)
OLD Houston 919849 attempts=1 seconds=1.72: San Antonio, Texas $780 under (air $0); Galveston, Texas $845 over (air $0); Austin, Texas $890 over (air $0); Dallas, Texas $970 over (air $0); New Orleans, Louisiana $1,240 over (air $250)
OLD Miami 974701 attempts=1 seconds=1.92: Naples, Florida $740 over (air $0); Fort Myers, Florida $740 over (air $0); Key Largo, Florida $780 over (air $0); Orlando, Florida $920 over (air $0); St. Augustine, Florida $1,040 over (air $0)
NEW Miami 00c426 attempts=1 seconds=1.98: Orlando, Florida $690 over (air $0); Key Largo, Florida $740 over (air $0); Tampa, Florida $750 over (air $0); New Orleans, Louisiana $1,170 over (air $360); Washington, D.C. $1,350 over (air $500)
NEW Miami 81aec3 attempts=1 seconds=1.93: Key Largo, Florida $680 over (air $0); Orlando, Florida $680 over (air $0); Savannah, Georgia $1,160 over (air $450); Charleston, South Carolina $1,260 over (air $500); Nashville, Tennessee $1,420 over (air $600)
OLD Miami f25d0a attempts=1 seconds=1.78: Everglades City, Florida $665 over (air $0); Key Largo, Florida $760 over (air $0); West Palm Beach, Florida $770 over (air $0); Naples, Florida $895 over (air $0); St. Augustine, Florida $1,030 over (air $0)
OLD Miami b44458 attempts=1 seconds=2.00: Key Largo, Florida $780 over (air $0); Orlando, Florida $780 over (air $0); Tampa, Florida $800 over (air $0); St. Augustine, Florida $830 over (air $0); Naples, Florida $890 over (air $0)
NEW Miami 2a1dec attempts=1 seconds=1.80: Naples, Florida $710 over (air $0); Key Largo, Florida $740 over (air $0); Orlando, Florida $800 over (air $0); Savannah, Georgia $1,070 over (air $240); New Orleans, Louisiana $1,280 over (air $380)
NEW Detroit 28b404 attempts=1 seconds=1.78: Toledo, Ohio $800 over (air $0); Ann Arbor, Michigan $840 over (air $0); Grand Rapids, Michigan $1,010 over (air $0); Chicago, Illinois $1,490 over (air $0); Washington, D.C. $2,660 over (air $1,200)
OLD Detroit 11578c attempts=1 seconds=1.84: Toledo, Ohio $870 over (air $0); Lansing, Michigan $890 over (air $0); Ann Arbor, Michigan $960 over (air $0); Cleveland, Ohio $1,130 over (air $0); Grand Rapids, Michigan $1,130 over (air $0)
OLD Detroit 3da324 attempts=1 seconds=2.55: Lansing, Michigan $1,370 over (air $0); Toledo, Ohio $1,440 over (air $0); Grand Rapids, Michigan $1,640 over (air $0); Cleveland, Ohio $1,710 over (air $0); Ann Arbor, Michigan $1,720 over (air $0)
NEW Detroit 088aa1 attempts=1 seconds=1.60: Toledo, Ohio $880 over (air $0); Ann Arbor, Michigan $980 over (air $0); Cleveland, Ohio $1,260 over (air $0); Chicago, Illinois $1,620 over (air $0); Washington, D.C. $4,360 over (air $2,400)
NEW Detroit 2a0512 attempts=1 seconds=1.65: Toledo, Ohio $740 over (air $0); Ann Arbor, Michigan $800 over (air $0); Cleveland, Ohio $1,040 over (air $0); Chicago, Illinois $1,440 over (air $0); New York City, New York $3,100 over (air $1,600)
OLD Detroit e8e92c attempts=1 seconds=1.64: Toledo, Ohio $640 over (air $0); Ann Arbor, Michigan $680 over (air $0); Lansing, Michigan $680 over (air $0); Grand Rapids, Michigan $820 over (air $0); Cleveland, Ohio $860 over (air $0)
```
