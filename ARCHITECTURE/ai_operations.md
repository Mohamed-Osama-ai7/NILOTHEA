# Running data, rules and models

Covers DataOps, MLOps and LLMOps from proposal v3.0, parts 9 and 16. Labels as in `STATUS.md`.

## Models in use: none

| Task | Now | Candidate | Before it may be used |
|---|---|---|---|
| Understand the question | Hand-written rules. When they fail, a meaning model suggests our own questions | Let the model read more, still without answering | Beats the rules on the hidden set with no more wrong answers |
| Find related text | Keyword search, baseline only | Vectors in pgvector | `RESEARCH/model_benchmark_plan.md` |
| Translate or summarise | Fixed wording per language, unreviewed | Language model for drafts | A named person approves every sentence |
| Read hieroglyphs, compare images, predict damage | Nothing | RESEARCH-ONLY | Licensed data and an expert |

So there is no training, prompt, drift or token cost to manage yet. The steps below already apply to rules and data, and models would go through the same ones.

## What happens to a change

```mermaid
flowchart LR
  F[File from outside] --> I[Intake check]
  I --> P[Person checks rights and content]
  P --> D[Data files]
  D --> V[Import: refused whole on error]
  V --> W[Unusable claims withheld]
  W --> E[235 questions]
  E --> G{Gate}
  G -->|worse| X[Refused]
  G -->|passes| C[Candidate]
  C --> A[Person approves]
```

| Step | Command or place | State |
|---|---|---|
| Intake: type, size, checksum, links inside 3D files, active PDF content | `python -m nilothea.ingestion.intake FILE` | TESTED. No virus scan |
| Import: ids, numbers, allowed values, sources, wording in all six languages | `ingestion/collection.py` | TESTED |
| Withhold: no citation right, not opened, quarantined, revoked, not public | same | TESTED |
| Evaluation against the first engine | `python -m nilothea.evaluation` | TESTED, not independent |
| Gate and release record | `python -m nilothea.release` | TESTED |
| Approval by a named person | `python -m nilothea.release approve ID "NAME"` | TESTED. **No version has been approved** |
| Trace for each question | `api/protection.py` | TESTED. Written to the program's log only |
| Automatic run on every change | `.github/workflows/check.yml` | BLOCKED by the GitHub account's billing |
| Dashboards and alerts | | PLANNED, needs hosting |

## The release record

Each candidate is one file in `data/releases/`: checksums of code, data, rules and dependencies, data version, withheld claims, the meaning model with its checksums, prompts (none) and evaluation results. Any wrong answer blocks it, as do fewer right answers than the approved version on the same questions.

States used: `CANDIDATE` and `APPROVED_FOR_PILOT`. The proposal lists eight. Staging states make sense once there is a staging server, and Deprecated and Quarantined once a version has been approved.

**Going back:** restore the code and data whose checksums match the earlier approved record. Git holds both.

## The language model

Built on 28 December 2026 and **switched off** (`ADRs/0019-language-model-off.md`). `answers/story.py` follows rules 2 to 5 below. Still open before anyone switches it on in public: the model's name and settings in the release record, a spending limit on the owner's account, and a person who reads each text.

1. Prompt, model name and settings get a version and enter the release record.
2. It receives only public claims, after the rights check.
3. It has no tools and cannot write claims.
4. Every sentence is checked against claim ids. A failed check shows the fixed wording.
5. No visitor question goes to an outside provider before the privacy questions in `privacy_and_governance.md` are settled.
6. Cost and time per question get a limit.

## No tracking platform yet

One log line per question is enough while there is no model. Langfuse, when self-hosted, needs PostgreSQL, ClickHouse, Redis and file storage, according to a comparison published by MLflow, its competitor. MLflow is lighter, under Apache 2.0. **If a model is added, try MLflow first and use only one.** Check both projects' own documents at that point.

LangGraph brings the LangSmith client along. If its tracing were switched on, visitors' questions would go to an outside company, so the engine refuses to start in that case (TESTED).
