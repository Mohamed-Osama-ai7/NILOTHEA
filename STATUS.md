# Status, 28 December 2026

The one place for the current state. The journey over the real 3D scan, its engine and six languages work locally. **The code is public on GitHub. The page itself is not online, and nothing is approved for release or independently tested.**

**Registration closes on 31 December.** It needs two to five members.

| Component | Label | Proof or reason |
|---|---|---|
| 16 separate records, 67 claims with sources | TESTED | `tests/test_core.py`. Wording and facts unreviewed |
| Rights, classes and quarantine at import | TESTED | `tests/test_core.py` |
| Answers in Arabic, English and German | TESTED, not independently | First try on 160 new questions: 60 right, 4 wrong, 46 missed, 50 rightly refused. Known faults repaired since |
| Texts in French, Italian and Spanish, and all page texts in six languages | TESTED for completeness only | Written by Claude. **No speaker has reviewed them** |
| Read API, limits, headers, safe errors | TESTED, local only | `tests/test_api.py` and a live run on 25 December |
| Intake check for files | TESTED | No virus scan |
| Release record and gate | TESTED | Only `CANDIDATE` records, **approved by nobody** |
| Ledger of all 235 questions | TESTED | `AUDIT/evaluation_ledger_235.csv`. Labels not independent |
| Review sheet and hidden-test program | TESTED | No reviewer or hidden question yet |
| Restoring from a copy | TESTED locally | The copy is on the same disk |
| 3D model licence | Settled: CC BY 4.0 | `RESEARCH/model_3d_record.md`. The owner downloaded the file on 28 December |
| First engine, keyword search, Qdrant, Neo4j statements | EXPERIMENTAL | Kept only for comparison |
| Database design | EXPERIMENTAL | Draft, not in use |
| PostgreSQL, PostGIS, pgvector | PLANNED | Needs approval and an account |
| The journey: eight stops on the scan, water, pictures when 3D cannot run | TESTED, local only | `web/`, checked at phone and desktop size in one browser. No real phone and no visitor has tried it |
| Evidence page, language menu, questions, differing sources, QR label | TESTED, local only | 21 page tests |
| 3D viewer with the real scan | TESTED, local only | Five marked places, **not checked by anyone who knows the statue** |
| Preparing the model | TESTED on the real file | 30.4 MB became 5.6 MB with all 736,916 faces; 1.5 MB and 220,000 faces for phones |
| Meaning model that suggests our questions | TESTED on our own questions | 28 of 36 in French, Italian and Spanish at the first run. `AUDIT/meaning_reader.md` |
| Language model for an opening text | EXPERIMENTAL, off | Its checks are tested. **Never run with a real model**. `ARCHITECTURE/ADRs/0019-language-model-off.md` |
| Version control and a public copy on GitHub | TESTED | Downloaded again and tested on 28 December. The proposal PDFs, saved pages and zip copies stay on the owner's computer |
| Automatic checks on GitHub | BLOCKED | `.github/workflows/check.yml` is written and has never run: GitHub reports a payment problem or spending limit on the account |
| Sign-in, HTTPS, hosting, alerts | PLANNED | |
| Heritage Layers, HeritageChange, FragmentLink, TourismTruth, UncertaintyTwin | PLANNED | `RESEARCH/gap_analysis_35_ideas.md` |
| Hidden test of 60 questions | BLOCKED | Two authors, a checker and a keeper |
| Interviews; expert and language review; lawyer | BLOCKED | Other people |
| TLA page, Sherman 1981 | BLOCKED | The owner must obtain them |
| THOTH, sensors, digital twin, simulation | RESEARCH-ONLY | |

**Tests:** 21 page and viewer tests and 395 engine tests passed on 28 December 2026. 235 of them only check that a question's language is recognised. One engine run of that evening had a single failure that we did not identify; the six full runs after it passed. The computer was almost out of memory at the time.

**Design and architecture:** `ARCHITECTURE/architecture.md`. **Waiting for the owner:** `AUDIT/decision_register.md`. **Next work:** `ROADMAP.md`.

Proposal v5.0 is the current brief. Version 4.0 and the 101-page report on 35 ideas, which it names, are not in this folder and have not been read.
