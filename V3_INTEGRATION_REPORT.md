# Proposal v3.0: integration report

For Mohamed Osama, 25 December 2026. The current state is always in `STATUS.md`.

## A. Already in progress

Phases A, B and C were finished. The ten decisions waited for you, and no code was being changed. The folder has no version control, so there is no branch. Nothing was running.

## B. Already implemented

A source registry with rights checks, three-language keyword search, a small API and 69 passing tests. The answer engine gave wrong answers to 7 of 26 audit questions.

## C. What the proposal adds

Each requirement is placed in `ARCHITECTURE/requirements_v3.md`. In short:

- **Covered now:** separate records, claims with sources, data classes, data checks, local API protection.
- **Partly:** answers, operations, supply chain, incidents, privacy.
- **Missing:** visitor pages, database.
- **Deferred:** language models, image comparison, sign-in, THOTH. Sensors and digital twin do not apply without real measurements.
- **Blocked by people:** hidden test, reviews, interviews, registration.

## D. Research, checked 25 December 2026

| Finding | Source |
|---|---|
| Egypt's privacy law is fully enforceable since 1 November 2026. Licences are needed for processing and for sending data abroad | [A&O Shearman](https://www.aoshearman.com/en/insights/ao-shearman-on-data/egypt-personal-data-protection-law-grace-period-ends-and-full-compliance-is-required), [Clyde & Co](https://www.clydeco.com/en/insights/2026/01/egypt-regulatory-update-on-data-privacy). Law firms, not the official text |
| OWASP has a 2026 list of risks for language model applications | [Cloud Security Alliance](https://cloudsecurityalliance.org/blog/2026/10/21/the-owasp-top-10-for-llm-applications-2026-what-changed-and-why-it-matters), a summary |
| NIST's incident guide, Revision 3, is final since April 2025 | [NIST](https://csrc.nist.gov/pubs/sp/800/61/r3/final), seen in search results only |
| NIST's secure development guide 1.2 was still a draft | [NIST](https://csrc.nist.gov/pubs/sp/800/218/r1/ipd), seen in search results only |

Sources on Djedhor, competitors and licences are in `RESEARCH/`. Still open: Sherman 1981, the TLA page, and the copyright of Daressy 1919.

## E. Decisions

| Chosen | Instead of | Why |
|---|---|---|
| Rules that find the record and the property first (ADR 7) | A language model | Repeatable, free, sends nothing outside |
| One log line per question | Langfuse or MLflow | No model to trace yet |
| A release file and a gate | A model registry | Covers data and rules now, models later |
| Data files | PostgreSQL, for now | Waits for the account; same model |
| Tests and `ruff`, `pip-audit` run by hand | Automatic pipeline | Needs version control |

No money was spent. The ten decision records are still "proposed".

## F. Operations

- **Exists:** import checks, quarantine, intake check, evaluation against the first engine, release gate, one log line per question.
- **Designed only:** model catalogue, prompt versions, automatic runs.
- **Too early:** drift monitoring, training pipeline, model hosting.

Details: `ARCHITECTURE/ai_operations.md`.

## G. Security

Controls with their tests are in `ARCHITECTURE/security_controls.md`. No known vulnerability in 59 packages. Main remaining risks: a true sentence that misses the question, no sign-in, no copy outside this computer, no outside test. It is ready for a demonstration, not for an institution's private data.

## H. Tests

- **324 passed, 0 failed.** 235 of these check language recognition for each question.
- **235 questions, same labels:** first engine 49 right, 50 wrong, 80 missed, 56 refused; current engine 147 right, 0 wrong, 10 missed, 78 rightly refused. *(Corrected on 28 December: the refusals were left out. See `AUDIT/evaluation_reconciliation_235.md`.)* The current engine was adjusted on these questions.
- **160 new questions, first try:** 60 right, 4 wrong, 46 missed, 50 rightly refused. About 40 more showed three further kinds of fault, now repaired.
- **Overlap:** the 235 include the 75 older questions. One author wrote them all.
- **Labels:** most were first filled in from the engine's own replies, which hid one mistake until they were read one by one.
- **Independent test:** not done.
- **Live run:** 30 of 36 quick questions accepted, 6 refused by the limit; median 5 ms on this computer.

## I. Work done

| Area | Files |
|---|---|
| Records | `data/pilot/records.yaml`, `data/sources.yaml` |
| Rules for claims, import | `evidence/claims.py`, `ingestion/collection.py`, `registry/models.py` |
| Answers | `answers/understanding.py`, `answers/ask.py`, `answers/lexicon.yaml` |
| API | `api/main.py`, `api/protection.py` |
| Operations | `ingestion/intake.py`, `release.py`, `evaluation.py`, `data/evaluation/questions_v2.yaml`, `data/releases/` |
| Tests | `tests/test_core.py`, `test_answers.py`, `test_api.py`, `test_operations.py` |
| New documents | `requirements_v3.md`, `ai_operations.md`, `security_controls.md`, `privacy_and_governance.md`, `incident_and_recovery.md` in `ARCHITECTURE/`; `AUDIT/answer_engine_v2.md`; this report |
| Updated documents | Status, readme, contracts, data model, threats, risks, decision index, evaluation plan |

Code paths are under `src/nilothea/`. The former API paths and two test files were rewritten. The earlier versions are in `AUDIT/snapshots/2026-12-25_before_v3_code.zip`, and the current ones in `2026-12-25_after_v3_code.zip` beside it. None of your files was deleted or changed.

## J. Waiting for you

See the list in `STATUS.md`. The most urgent is the second team member and the registration, by 31 December.

## K. Next

The object page with evidence, relations and questions, once you agree to install Next.js. Then the 3D viewer, the hidden test and the reviews.

## L. Where the product honestly stands

NILOTHEA has a working, tested core for one statue and its related pieces. It answers in three languages with a source for every sentence, shows disagreements, and says when it does not know. Visitors cannot use it yet, because it has no pages. Its texts have not been reviewed by an Egyptologist or native-speaking editors, and its quality has not been tested by anyone independent. No museum is a partner.
