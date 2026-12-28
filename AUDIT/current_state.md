# Current state audit

**Kept as a record of that moment.** Work has moved on since; the current state is in `../STATUS.md`.

Audited 25 December 2026, read-only. No file under `src/`, `data/` or `tests/` changed (24 checksums compared before and after).

## Main findings

1. **The answer engine does give wrong answers.** The earlier "no wrong answers" result holds only for its own 49 questions. In 26 harder questions written for this audit, 7 got a statement that does not answer the question. See `test_reproduction.md`.
2. **Results depend on hand-written search hints.** Without them, correct answers fall from 27 of 35 to 7 of 35, and wrong answers rise from 0 to 4.
3. **The Djedhor object family is incomplete.** The Cairo torso 4/6/19/1 is missing, and so is its probable link to the Chicago base.
4. **Virtualization is not off in the BIOS**, as we said earlier. Windows features are what is missing. See `environment.md`.
5. **There is no version control.** The folder is not a git repository, so there is no history and no rollback.

## Inventory

- Branches, migrations, deployment, CI: none.
- Code: 14 non-empty Python files, 973 lines including tests. Data: 3 YAML files. Tests: 69, all pass.
- API: `GET /health`, `/v1/sources`, `/v1/assertions`, `/v1/entities`, `/v1/entities/{id}` and `POST /v1/answers`.

## Reported state against actual state

| Reported | Verified | Label |
|---|---|---|
| 6 source records with rights | Yes. Rights are recorded per source, not per asset. No licence evidence (quote, capture) is stored. Two records rest on search excerpts only | TESTED |
| 17 claims in Arabic, English, German | Yes. Every claim has a citation and locator. All 51 texts are drafts with no reviewer | TESTED, unreviewed |
| FastAPI | Runs; endpoints answer | TESTED |
| LangGraph | Runs. Six fixed nodes, no language model, no prompts to version | TESTED |
| Keyword search | BM25 in memory, one index per language | EXPERIMENTAL |
| Qdrant | One test with invented two-number vectors. Not used by the API | EXPERIMENTAL |
| Neo4j | Generates statements only; never run on a server | EXPERIMENTAL |
| PostgreSQL, OpenSearch, Celery, Redis | Not present | PLANNED |
| 3D viewer, QR, any interface | Not present | PLANNED |
| THOTH, time series, digital twin | Not present | RESEARCH-ONLY |

## Gaps against directive v2.0

| Requirement | State |
|---|---|
| Separate entities for original, Chicago base, torso, cast, scan | 4 of 5. Torso missing |
| `PROBABLE` relations | No such status. Current labels: documented, interpreted, debated, unknown |
| Claim fields: subject, predicate, value, reviewer, review date, version, validity | Claims are sentences. Conflicting values sit in a free-text field, so they cannot be compared or filtered |
| Source-specific material and dimensions | Material yes, dimensions no |
| Per-asset rights statuses (`OPEN_CC_BY`, `VIEW_ONLY` and so on) | Five general decisions only |
| Trace IDs and stored query traces | None |
| Exact accession lookup | None. "JE 46341" works by chance because the text contains it; "OIM E10589" fails |
| Review queue, roles, audit log, authentication | None |
| Independent evaluation set | None. One author wrote the data, hints, questions and code |

## Code risks

| Risk | Where | Effect |
|---|---|---|
| Question words are discarded, so "who", "when" and "where" look the same | `retrieval/text.py` | Main cause of the wrong answers |
| One threshold decides answer or refusal | `retrieval/hybrid.py` | A question can pass on word overlap alone |
| The citation check compares text with its own source record | `answers/workflow.py` | Catches altered text, not irrelevant answers |
| The release test uses the test split | `tests/test_answers.py` | The split is no longer blind |
| No rate limit or authentication | `api/main.py` | Acceptable locally, not in public |

## Documents that were out of date

`README.md` and the research report described the test result too favourably, and `README.md` and the idea file name Neo4j, OpenSearch and Qdrant as first-stage parts. Directive v2.0 replaces that with PostgreSQL first.
