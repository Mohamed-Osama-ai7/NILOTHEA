# The 235 questions, all accounted for

28 December 2026. One row per question: `evaluation_ledger_235.csv`. Rebuild it with `python -m nilothea.evaluation ledger FILE.csv`.

## The 78 "missing" questions

They were never unclassified. They are **questions the engine rightly refused**. The v3 report wrote "147 right, 0 wrong, 10 missed" and left the refusals out of that sentence. The first engine's line had the same gap. It is corrected there.

| | Right | Wrong | Missed | Rightly refused | Wrong kind of refusal | Total |
|---|---|---|---|---|---|---|
| First engine | 49 | 50 | 80 | 55 | 1 | **235** |
| Current engine | 147 | 0 | 10 | 78 | 0 | **235** |

The 78 by set:

| Set | Written | Questions | Rightly refused |
|---|---|---|---|
| known_49 | Before the first audit | 49 | 14 |
| audit_26 | For the first audit | 26 | 11 |
| new_1 | 25 December | 58 | 14 |
| new_2 | 25 December | 42 | 20 |
| new_3 | 25 December | 60 | 19 |
| **Total** | | **235** | **78** |

No question appears twice. The "75 older questions" are known_49 and audit_26.

## Separate measures, current engine

| Measure | Result | What it does not show |
|---|---|---|
| Right when it answers | 147 of 147 | Quality on new questions. It was adjusted on these |
| Answers what can be answered | 147 of 157 | The same |
| Right to refuse, of all refusals | 78 of 88 | The same |
| Every shown sentence has a source | Yes, by design and test | That the source really says it. No outsider has checked |

By language:

| | Right | Missed | Rightly refused |
|---|---|---|---|
| English, 115 | 63 | 9 | 43 |
| Arabic, 62 | 44 | 0 | 18 |
| German, 58 | 40 | 1 | 17 |

**The fairer figure** is the first try on 160 new questions: 60 right, 4 wrong, 46 missed, 50 rightly refused (`answer_engine_v2.md`).

## Where the expected answers came from

| Origin | Questions |
|---|---|
| Agrees with the label written for the first engine | 49 |
| Judged in the audit, property copied from the current engine's reply | 21 |
| Set by hand against the engine's reply | 18 |
| **Copied from the current engine's reply, then read by the same author** | **147** |

That the last number is also 147 is a coincidence; the two groups are different.

So 168 labels lean on the engine they are meant to judge. The ledger marks every row, and `independently_adjudicated` says "no" everywhere. Another person should judge at least those 168 rows. The ledger has no expected source for questions outside known_49, because none was written down in advance.

**Not to be quoted:** "0 wrong" or "100%".
