# The new answer engine: what was tested

25 December 2026. Rules in `src/nilothea/answers/`, questions in `data/evaluation/questions_v2.yaml`.

**None of this is an independent test.** One author (Claude) wrote the questions, the rules and the labels. The hidden set of 60 questions has not been written yet (ADR 10).

## First runs, before any change was made because of them

These are the most honest numbers here. The labels were set afterwards.

| Set | Questions | Right | Wrong | Missed | Rightly refused |
|---|---|---|---|---|---|
| new_1 | 58 | 29 | 0 | 15 | 14 |
| new_2, trickier | 42 | 7 | 3 | 15 | 17 |
| new_3 | 60 | 24 | 1 | 16 | 19 |
| **Total** | **160** | **60** | **4** | **46** | **50** |

So on new questions, 60 of 107 answerable ones were answered, and 4 of 64 answers given were wrong.

After that:

- About 40 more questions, asked while repairing the fault in new_3, showed 3 further kinds of wrong answer ("Did Djedhor live in Cairo?", "Was Djedhor from Cairo?", "Was Djedhor buried in Cairo?"). All are repaired and tested.
- 30 further new questions then gave no wrong answer; 9 were answered. They are not in the question file.

Expect more wrong answers from people who phrase things differently. This is why the hidden test matters.

## Same questions, old and new engine, after the repairs

| Engine | Right | Wrong | Missed | Rightly refused | Wrong kind of refusal |
|---|---|---|---|---|---|
| First engine | 49 | 50 | 80 | 55 | 1 |
| Current engine | 147 | 0 | 10 | 78 | 0 |

235 questions: 115 English, 62 Arabic, 58 German. The current engine was adjusted on them, so its row shows that known faults stay repaired, not how good it is. The first engine also has fewer records to draw on.

## What went wrong and what changed

| Fault | Repair |
|---|---|
| A word was understood but ignored: "Was the Chicago base **made by** Djedhor?" | Every meaningful word must fit the question type, or the answer stops |
| A second place was ignored: "Is the headless statue **in Chicago**?" | It is read as "where is it?" |
| "Cairo" turned a question about the man into one about the statue | The man is kept as the subject |
| "Was he buried" was read as "did he bury falcons" | Only "what did he have buried" means the falcons |

## A mistake in the labels

Most labels were first filled in from the engine's own replies. Reading them one by one showed that this had hidden the new_3 mistake, which was first counted as right. The label is corrected and the table above includes it. Someone else should check the labels.

One label is debatable: "What is written on the statue?" is answered with what the texts were for, not with their content.

## Added on 28 December 2026

The visitor page revealed a fault: when the engine could not answer, its "related" list was cut to three and could show **one side of a disagreement alone**. For "Who found the statue?" it gave Daressy's find spot without the newsletter that differs. Sides now appear together or not at all, and a test runs all 235 questions to check it.
