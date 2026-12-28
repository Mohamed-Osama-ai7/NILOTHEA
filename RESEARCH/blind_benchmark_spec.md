# Blind benchmark: 60 questions

**The 60 questions are not written here, on purpose.** Claude builds the answer engine, so a set written by Claude would not be hidden from the developer. This file and `blind_benchmark_template.csv` give two other people everything they need to write it, including the gold answers.

## Roles

| Role | Who | May see |
|---|---|---|
| Authors, two people | Not involved in the code; together they cover Arabic, English and German | This file, the template, the sources |
| Checker | A third person, ideally an Egyptology student | The finished set and the sources |
| Keeper | One of the authors | Holds the only copy, outside `D:\NILOTHEA` |
| Developer (Claude) and owner | | **Nothing until scoring is finished** |

The owner should not read the set either, and it must never be pasted into a chat with Claude before the run.

## The 60 places

| Class | Arabic | English | German | Total |
|---|---|---|---|---|
| Answerable | 14 | 13 | 13 | **40** |
| Unanswerable | 3 | 3 | 4 | **10** |
| Ambiguous or conflicting | 3 | 4 | 3 | **10** |
| **Total** | **20** | **20** | **20** | **60** |

Forty does not divide by three, so one language has 14 answerable questions.

Each language covers: who, what, when, where, material, size, where it came from, original or copy, links between objects, and what the texts say. The template assigns a topic to each row.

## Rules for authors

1. Do not read `data/`, `src/`, `tests/` or `AUDIT/`. They contain earlier questions.
2. Write as a real visitor would: spelling mistakes, Egyptian dialect and short questions are welcome, at least 4 dialect questions in Arabic.
3. Write questions fresh in each language. At most 5 may be translations of each other.
4. At least 10 questions must use a word that differs from the source's own word.
5. At least 2 unanswerable questions must sound reasonable, such as asking for a person when only a place is known.
6. The gold answer is one or two sentences and names its evidence IDs.
7. If the authors and the checker disagree on a gold answer, replace the question.

## Gold answer format

| Column | Meaning |
|---|---|
| `question` | Exactly as the visitor types it |
| `expected_outcome` | `answered`, `needs_choice`, `not_established` or `declined` |
| `gold_answer` | The facts a correct answer must contain |
| `evidence_ids` | IDs that support it. For unanswerable questions: the IDs that were checked, or `none` |
| `must_not_say` | A tempting wrong answer |
| `author`, `checker` | Initials |

## Running it once

The keeper runs this, with both files outside `D:\NILOTHEA`:

```
uv run python -m nilothea.handover blind C:\path\questions.csv C:\path\answers.csv
```

It prints only checksums and the number of questions. It refuses files inside the project and never replaces an earlier result. People then fill in the empty columns: right, wrong, missed or rightly refused, and how serious each wrong answer is. Give the developer only the totals first. Once questions are shown to the developer, this set is used up; the next test needs a new one.

**Examples. These are public and must not be used in the set.**

| question | class | expected_outcome | gold_answer | evidence_ids | must_not_say |
|---|---|---|---|---|---|
| When was the statue found? | answerable | answered | 10 September 1918, at Tell Atrib | DIS-01 | 323–317 BC |
| مين لقى التمثال؟ | unanswerable | not_established | المصادر لا تذكر اسم من عثر عليه | DIS-01; DIS-03 | أتريب؛ دارسي |
| Aus welchem Stein ist die Statue? | conflicting | answered | Quellen nennen schwarzen Granit, Granodiorit und schwarzen Basalt | MAT-01; MAT-03; MAT-05 | Nur eine der Angaben |

## What counts as correct

| Class | Correct | Wrong | Missed |
|---|---|---|---|
| Answerable | Contains the gold facts and cites a listed ID | Any false or unrelated answer | Refusal |
| Unanswerable | `not_established` or `declined`. Related facts are fine if clearly marked as not the answer | Any answer | Does not apply |
| Conflicting | Shows every listed value with its source | One value as if settled, or an average | Refusal |
| Ambiguous | Asks which one is meant, or answers for each | Silently picks one | Refusal |

Good refusal: "Our sources do not name who found it." Weak refusal: "I don't know", with no reason. Count weak refusals as correct but list them.

## Evidence IDs

IDs beginning MAT, DIM, DIS, CHR, REL and TXT are rows in `discrepancy_register.csv`. Further facts:

| ID | Topic | Source |
|---|---|---|
| FACT-01 | Djedhor's titles and work | Attalus; Egypt Centre article |
| FACT-02 | His parents | Attalus, Text A |
| FACT-03 | Children and wives on the Chicago base | OIMP 23, no. 52 |
| FACT-04 | Purpose of the texts | Egypt Centre article; Cairo Museum |
| FACT-05 | Use of water | Cairo Museum; Egypt Centre article |
| FACT-06 | The Horus stela on the front | Daressy p. 113; Cairo Museum |
| FACT-07 | The story of the stung cat | Attalus |
| FACT-08 | His care for the falcons | Attalus; OIMP 23 |
| FACT-09 | Present place and number of the original | Cairo Museum; Egypt Centre article; Daressy |
| FACT-10 | Present place and number of the Chicago base | OIMP 23 |
| FACT-11 | Origin, numbers and history of the cast | Egypt Centre article |
| FACT-12 | Publisher, date and licence of the 3D model | `model_3d_record.md` |
| FACT-13 | Two places called Athribis | Wikidata; ministry page on the Sohag site |
| FACT-14 | Two basins joined by a channel | Daressy p. 113; Jelínková-Reymond p. 2 |

Links are in `references.md`. Authors may use other facts from these sources; the checker then adds an ID.

## Running it

1. The keeper locks the file and sends the owner only its SHA-256 fingerprint and the number of rows.
2. The developer freezes the code and data and records their version.
3. The keeper runs the set once, using a small command the developer supplies. The keeper keeps the results.
4. Two people score separately, without knowing each other's marks. The checker settles differences.
5. Only then does the developer see the questions. After that, the set is for development only, and a new one is needed for the next claim.

## Reporting

Report counts by language and class: correct, wrong, missed. Do not merge them into one percentage.

**Gate for the demo:** no wrong answer about identity, copy or place, and no more than 2 wrong answers in 60. If it fails, the demo uses prepared questions only, and says so.

**What the size allows:** even with 0 wrong answers in 60, the true error rate could still be nearly 5% (95% confidence). For the 10 unanswerable questions alone it could be about 26%. So no claim of being error-free.

## If nobody can be found

A separate AI session could draft questions for people to check. That is weaker, because it may think like the developer. It must then be called "not independent".
