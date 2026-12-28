# Security threat model

Covers the first slice: a public read-only API, one database, data files reviewed by the owner. Updated after the first controls were built. Tests are listed in `security_controls.md`.

## What we protect

1. **Trust in the evidence.** A false claim, merge or citation does the most damage.
2. **Other people's rights.** Text, photos and models we may not show.
3. **Vulnerable sites.** Exact coordinates can help looters.
4. **Visitors' privacy.** Questions can reveal location or interests.
5. **Accounts and keys.** Database password now, model keys later.

## Who can do what

```mermaid
flowchart LR
  subgraph Public
    V[Visitor]
  end
  subgraph Application
    A[API account<br/>reads public views only]
  end
  subgraph Restricted
    O[Import account<br/>owner only]
    T[(Main tables)]
  end
  V -->|HTTPS| A
  A -->|views| T
  O -->|checked files| T
```

## Threats

| # | Threat | Effect | Measure | State |
|---|---|---|---|---|
| 1 | The engine gives a true statement that does not answer the question | Visitor misled | Match the property first; blind test | **Reduced, still open.** Known cases repaired; 4 of 64 answers to new questions were wrong |
| 2 | Copy shown as original | False identity | Separate records; the API always says what a model depicts | Tested |
| 3 | Two places or objects merged by name | False history | No merging; a person decides, with a reason | Constraint tried |
| 4 | Restricted text or photo appears | Rights breach | API account sees only permitted views; no decision means hidden | Tested in the import; database part drafted |
| 5 | Source text contains instructions for a model | Manipulated answer | No model now. Later: source text passed as data, no tools, output checked against claim ids | Planned |
| 6 | A model invents a claim | False evidence | Models cannot write claims | By design |
| 7 | Harmful input to the API | Data loss | Fixed queries with parameters, typed input, 500-character limit, account cannot edit | Limits tested; no database yet |
| 8 | A flood of questions | Free quota used up, demo down | Limit per address, short time-outs, saved copy for the demo | Limit tested; copy planned |
| 9 | Password or key leaks | Full control of data | Kept in `.env`, never in code; `.gitignore` before the first commit; two separate accounts | No keys exist yet; pattern search tested |
| 10 | Exact place of a vulnerable site leaks | Looting | Hidden unless released; only published sites in the pilot | Tested |
| 11 | Tampered or wrong import | False evidence | Whole batch refused on error; review of file changes; audit row | Refusal tested; no change history yet |
| 12 | Unsafe dependency | Compromise | Versions locked; vulnerability check before each release | Run on 25 December, none found |
| 13 | Links in data lead somewhere harmful | Visitor harmed | HTTPS only; the server never fetches addresses given by visitors | Constraint drafted |
| 14 | Harmful 3D file | Browser crash | One file, from the known source, size-limited, served by us | Checked with the real file on 28 December 2026 |
| 15 | A fake QR sticker | Phishing | Short printed address beside the code | Planned |
| 16 | Data lost | Demo fails | Database rebuilt from files; rebuild rehearsed | Planned |

## Privacy

- No visitor accounts in the first slice.
- The question text is not stored. The trace keeps language, property, outcome, claim ids and time taken.
- Traces are deleted after 30 days (planned, not built).
- Network addresses are used in memory for the limit and not saved by us. The hosting company may keep its own logs.
- Reviewer names appear only with their agreement.

## Before anything becomes public

1. Threat 1 closed, shown by the blind test.
2. Tests prove that the API account cannot read main tables on the real database.
3. Database rebuilt from files once, timed.
4. No secret in the code or its history.
5. Hidden records and hidden coordinates checked from outside.
6. A named contact for correction and removal requests.

When other people start reviewing, add sign-in with a second factor and separate roles for visitor, researcher, curator, conservator, rights administrator and platform administrator. An outside security review has not been done.
