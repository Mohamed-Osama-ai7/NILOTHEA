# Evaluation plan

**Update, 25 December 2026.** The engine was rebuilt and tried on 160 further questions by the same author. Results: `../AUDIT/answer_engine_v2.md`. The tables below describe the first engine. The hidden set is still needed.

## The question sets we have

| Set | Size | Relation to the others | Independent? |
|---|---|---|---|
| A. `questions.yaml` | 49 | The whole file: 22 dev and 27 test | **No** |
| B. "The 20 questions" | 20 | **Inside A:** the answerable half of its test part | **No**, it is not a new test |
| C. Audit questions | 26 | No question repeated from A. Six share at least half their main words with a dev question, none with a test question | **No:** new, but the same author |

```mermaid
flowchart LR
  subgraph A[Set A: 49 questions]
    D[Dev: 15 answerable, 7 not]
    subgraph T[Test: 27]
      B[Set B: 20 answerable]
      N[7 not answerable]
    end
  end
  C[Set C: 26 audit questions<br/>11 answerable, 15 not]
```

So there are **75 different questions**, not 95. One developer wrote all of them, and also the records and the code.

| Set | Correct | Wrong | Missed | Correct refusals |
|---|---|---|---|---|
| A, dev (22) | 14 | 0 | 1 | 7 |
| A, test (27) | 13 | 0 | 7 | 7 |
| *of which B (20)* | *13* | *0* | *7* | |
| C (26) | 6 | **7** | 5 | 8 |

By language, set C has 17 English, 5 Arabic and 4 German questions. Its wrong answers: 5 English, 2 German, 0 Arabic. Five Arabic questions are too few to say Arabic is safer, and one refusal was luck (`../AUDIT/wrong_answers.md`, case 6).

**None of these results may be quoted as proof of quality.** All 75 questions are now development material.

After the new evidence, some expected answers in set C change: five questions first marked "no answer" can be answered, fully or in part, once the records are added. They are cases 2, 3 and 7, the English question on dimensions, and the question about Djedhor's father. Set C must be relabelled before reuse.

## What to test, in order

| Stage | Test | Passes when |
|---|---|---|
| 1 | The 7 failures and their paired checks | All behave as in `../AUDIT/wrong_answers.md` |
| 2 | Same question in three languages | Same outcome in each |
| 3 | Copy, component and place rules | 0 false merges |
| 4 | Conflicting values | Every value shown with its source, none averaged |
| 5 | Sets A and C, relabelled | No new wrong answers. Coverage recorded, not used as proof |
| 6 | **Blind benchmark** (`blind_benchmark_spec.md`) | Gate in that file |
| 7 | Five people use the page on a phone | Each can say which object is the copy and open a source |

Search models are compared only at stage 5, following `model_benchmark_plan.md`. The blind set is never used to choose between them.
