# NILOTHEA: system design, system architecture, software architecture

28 December 2026. This describes what runs today. Anything that does not run is marked PLANNED. The state of each part, with its proof, is in `../STATUS.md`. The earlier plan with alternatives and costs is in `system_design.md`.

# 1. System design

## The problem and the promise

A visitor stands before a heavily inscribed stone and learns almost nothing. General chatbots answer smoothly and mix up the original, its cast and another statue of the same man. NILOTHEA makes one promise: **each statement comes from a named source, and where sources differ or are silent, the page says so.**

## What it must do

| Need | How it is met |
|---|---|
| Draw a visitor in | A journey: water runs over the real scan, through eight stops |
| Answer questions | Sentences written and sourced beforehand, chosen by rules |
| Help when a question is not understood | A small model suggests our own nearest questions; the visitor chooses |
| Speak the visitor's language | Six languages from a menu, one at a time |
| Keep look-alikes apart | Original, cast, model and second statue are separate records |
| Respect rights | A file or source is used only for what its licence record allows |

## Qualities, in order

1. **Honesty.** A refusal is better than a guess. No part of the system can write a new fact.
2. **Weak devices and networks.** Words and pictures come first; 3D follows. The page works without scripts and without 3D.
3. **Privacy.** No account, no cookies of ours, questions are not stored, no outside service is called.
4. **Low cost.** It runs on one ordinary computer, without a graphics card.

## What we measured

On the owner's computer, one user at a time. These are not load tests.

| Measure | Result |
|---|---|
| Record page data | 2 ms |
| Question read by rules | 5 ms |
| Question that needs the meaning model | 16 ms |
| Start of the engine, with the model | about 2.4 s |
| Memory the engine reserves | 560 MB, down from 983 |
| 3D scene at 1366 × 800 | about 55 frames a second, after it lowers its own sharpness once |
| Model file | 30.4 MB became 5.6 MB with every face kept; 1.5 MB for phones |

# 2. System architecture

```mermaid
flowchart LR
  V[Visitor's phone or computer]
  subgraph one[One computer]
    W["Page: Next.js, port 3000"]
    E["Evidence engine: FastAPI, port 8010"]
    D[("Reviewed files: records, sources, translations, questions")]
    M["Meaning model: E5 small, in memory"]
    G[("Prepared 3D files and pictures")]
  end
  L["Language model of a provider"]
  V -->|pages, questions| W
  W -->|JSON| E
  W --> G
  E --> D
  E --> M
  E -.->|OFF by default| L
```

- **The visitor's browser talks to the page only.** The engine's address is never sent to it.
- **Data is files, not a database.** 16 records and 67 claims fit in memory, are easy to review, and carry a checksum. PostgreSQL is PLANNED for when several people edit at once (`schema_draft.sql`).
- **The dashed line is closed.** It opens only when the owner sets `NILOTHEA_LLM` and a key.

## Paths through the system

**A question**

```mermaid
flowchart TD
  Q[Question] --> X{One of our own questions, word for word?}
  X -->|yes| F[Find the claims]
  X -->|no| R[Rules read it: which record, which property] --> K{Everything understood?}
  K -->|yes| F
  K -->|no| N[Say so] --> S[Meaning model: our nearest questions]
  F --> C{"Text, source and right to cite checked again"}
  C -->|passes| A["Answer: the claims' own words, all sides shown"]
  C -->|fails or nothing known| N
  S --> P[The visitor picks one] --> Q
```

The model never answers. Alone, on the same development questions, it chose 26 wrong properties where the rules chose none, so it may only suggest (`../AUDIT/meaning_reader.md`).

**The 3D model.** Owner's download → `scripts/model.mjs` checks the licence inside the file and writes two packed copies with checksums → `scripts/water.mjs` computes where water runs on that surface → `scripts/stills.mjs` draws the pictures. When a visitor asks for the file, the page asks the engine whether it may still be shown, and compares the checksum.

**An optional opening text (EXPERIMENTAL, off).** Supported sentences of one record → language model → every word, number, name and "not" compared with those sentences → shown with a note, or dropped. Nothing a visitor wrote is sent.

## When something fails

| Failure | What the visitor sees |
|---|---|
| Engine down | A clear page with "Try again"; no stored or invented answer |
| No 3D, no scripts, data saving | The same journey with pictures |
| Slow graphics | Lower sharpness, same content |
| 3D file changed or right withdrawn | The model disappears; the drawing and text stay |
| Meaning model missing | Answers as before, without suggestions |
| Language model slow, wrong or down | Nothing: the page is complete without it |
| A translation is missing or older than its original | The engine refuses to start |

## Trust boundaries

| Boundary | Guard |
|---|---|
| Visitor to page | Strict content policy with a one-time code, no outside scripts, form checked against its origin |
| Page to engine | Length limit, rate limit, one fixed form for input, errors without details |
| Files to engine | Checksums, licence classes, refusal when anything is unclear |
| Engine to provider | Closed; if opened, only public sentences leave |

`security_threat_model.md` and `security_controls.md` hold the details.

## Growing (PLANNED)

| Step | Change | When |
|---|---|---|
| Public demo | HTTPS, one small server, pages kept near the visitor | After the owner approves publishing |
| More objects | The same record form; the journey needs stops and camera places per object | After the pilot is reviewed |
| Several editors | PostgreSQL with history, sign-in, review queue | When a partner joins |
| Many readers | Several copies of the engine; it keeps nothing except its rate limit, which would move to a shared store | When measured, not before |

# 3. Software architecture

## Engine (`src/nilothea`, Python 3.12)

```mermaid
flowchart BT
  evidence["evidence: what a claim, source and status are"]
  registry["registry: record types, rights"] --> evidence
  ingestion["ingestion: load, check, merge translations"] --> evidence
  ingestion --> registry
  retrieval["retrieval: text, model"] --> evidence
  answers["answers: understand, find, check, suggest, story"] --> ingestion
  answers --> retrieval
  api["api: HTTP forms, limits"] --> answers
  evaluation["evaluation, release: tests and gates"] --> answers
```

| Part | Holds one decision |
|---|---|
| `evidence/claims.py` | What may be stated, and with what status |
| `ingestion/collection.py` | Whether the data is complete enough to start |
| `answers/understanding.py` | What a question asks (rules for Arabic, English, German) |
| `answers/meaning.py` | Which of our questions to suggest (six languages) |
| `answers/ask.py` | The path from question to answer (LangGraph) |
| `answers/story.py` | The closed place for a language model, and its checks |

**Models in use**

| Model | Task | Where | State |
|---|---|---|---|
| multilingual-e5-small, int8, MIT | Compare a question with our own questions | On the computer, 135 MB | TESTED, development questions only |
| A language model, `claude-opus-5-6` unless changed | Join sentences of one record | Provider | EXPERIMENTAL, off; never run for real |

This is retrieval without free generation: the retrieved sentence *is* the answer.

## Page (`web`, Next.js, React, TypeScript, Three.js)

| Part | Task |
|---|---|
| `app/[lang]/page.tsx` | The journey, complete in HTML before any script |
| `components/JourneyStage.tsx` | Loads the scan, follows the scroll, falls back to pictures |
| `components/JourneyScene.tsx` | Camera, light, streams and basin |
| `lib/stops.ts` | The eight stops: which claims, which camera |
| `app/[lang]/objects/[id]` | The evidence page of any record |
| `lib/text/` | One file for each language; a missing sentence stops the build |

Words, camera places and claims are data. A new object needs new data, not a new scene.

## Interface between them

| Address | Gives |
|---|---|
| `GET /v1/objects/{id}` | Record, claims, sources, differences |
| `GET /v1/objects/{id}/relationships`, `/models`, `/questions`, `/story` | What belongs to it |
| `GET /v1/objects/search`, `/v1/graph`, `/v1/sources` | Finding things |
| `POST /v1/ask` | An answer, a choice, suggestions or a refusal |
| `GET /health` | Versions of data, rules and models |

## How it is kept right

- Tests for the engine, and for the page in a running server. They include attempts to change a file, withdraw a right, slip a word into a model's text, and ask in the wrong language.
- `python -m nilothea.evaluation` runs 235 development questions and 36 in the added languages. **None is independent.** The hidden test needs outside authors.
- `python -m nilothea.release` refuses any record without human review. No record has passed yet.
- Decisions are in `ADRs/`; 0017 to 0019 cover the journey, the suggestions and the language model.
