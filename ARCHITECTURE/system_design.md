# System design

**Plan of 25 December 2026.** What runs today is described in `architecture.md`.

Proposal for approval, 25 December 2026. Nothing here is built unless `../STATUS.md` says so.

## The decision in short

One Python application, one PostgreSQL database and one web interface. PostgreSQL holds the records, the relations, the places and the search indexes. The first slice covers one object family, Djedhor, in Arabic, English and German.

```mermaid
flowchart LR
  V[Visitor on phone] --> W[Web interface<br/>Next.js, 3D viewer]
  R[Reviewer] --> I[Import command]
  W --> A[API<br/>FastAPI]
  A --> Q[Answer workflow<br/>LangGraph]
  Q --> D[(PostgreSQL<br/>PostGIS, pgvector,<br/>full-text search)]
  A --> D
  Y[Reviewed data files] --> I --> D
  W --> F[3D file and still image]
```

| Part | Job | State |
|---|---|---|
| Data files | Hold the reviewed records, with a history of changes. The database can always be rebuilt from them | Exist; must move to the new model |
| Import command | Checks the files and loads them. Refuses the whole batch on any error | Exists for files only |
| PostgreSQL | Records, rights, evidence, search | Schema drafted and tried |
| API | Read-only for the public | Exists; must change to the new contract |
| Answer workflow | Turns a question into cited statements or an honest refusal | Exists; must be fixed |
| Web interface | Object page, evidence panel, relation graph, 3D viewer | Not started |

## How a question is answered

The current engine finds the closest text and shows it. That is the shared weakness behind seven wrong answers, which came from five different faults (`../AUDIT/wrong_answers.md`). The new engine first decides **what is being asked**, then looks only at that kind of record.

```mermaid
flowchart TD
  Q[Question] --> L[Detect language]
  L --> E{Which record?}
  E -->|two possible| C[Ask the visitor to choose]
  E -->|none known| N[Decline]
  E -->|one| P{Which property?}
  P -->|not recognised| S[Search sentences,<br/>show as related, not as the answer]
  P -->|recognised| K[Read claims for that record and property]
  K -->|none or UNKNOWN| U[Say it is not established]
  K -->|found| X[Attach sources and any disagreement]
  X --> V{Every statement cited<br/>and allowed?}
  V -->|no| U
  V -->|yes| O[Answer]
```

1. **Record:** an exact accession number wins, then a name. If a name fits two places, such as Athribis, the visitor chooses.
2. **Property:** question words and key terms in each language map to a property, such as `found_by` or `found_at`. "Who" and "where" are never thrown away.
3. **Claims:** read directly from the database. If sources disagree, all values are shown.
4. **Search:** used when no property is recognised. Its results are labelled as related information.
5. **Check:** every sentence needs a source the visitor may see. Otherwise it is not shown.

No language model is used in the first slice. One may later rephrase approved statements, behind the same check. It can never create claims, decide rights or merge records.

**Known risk:** property recognition starts as hand-written rules. They will miss unusual phrasing, and misses must become "not established" or "related", never a wrong answer. The blind test set measures this.

## Search

Tried on PostgreSQL with a few pilot sentences:

| Search | Result |
|---|---|
| "OIM-E10589" in another spelling | Found by exact lookup |
| Arabic with different alef forms, or with "لل" attached | Found |
| Arabic plural "التماثيل" for "تمثال" | **Missed** |
| German "Statue" for "Statuen" | **Missed** |
| English "find" for "found" | **Missed** |

PostgreSQL's built-in word handling is therefore not enough by itself. First remedy: a short list of term variants per language. Second: search by meaning with a small multilingual model, only if it helps on the blind test. See `../RESEARCH/model_benchmark_plan.md`.

## What to build, in order

| Capability | User value | Data ready | Rights | Cost | Difficulty | Main risk | Proof |
|---|---|---|---|---|---|---|---|
| Records, claims and rights in PostgreSQL | High | Yes | Clear for facts | Free tier | Medium | Mapping errors | 0 false merges; every claim cited |
| Answers by record and property | High | Yes | Same | None | Medium | Unusual phrasing | Blind set, wrong answers counted apart |
| Object page and evidence panel | High | Yes | Same | None | Medium | Time | Five usability sessions |
| Relation graph | High | Yes | Same | None | Low | Clutter on phones | A user can say which piece is the copy |
| 3D viewer of the cast | High | After the owner downloads it | CC BY 4.0 | None | Medium | Slow phones | Load time on a mid-range phone |
| QR entry | Medium | Yes | None | None | Low | Looks like MuseWay | Scan to source without help |
| Search by meaning | Medium | Yes | Open models | Disk or API | Medium | No gain | Beats plain search on the blind set |
| Photo recognition of objects | Medium | No photos | Permission needed | GPU | High | Wrong match | Later |
| THOTH, sensors, simulation, digital twin | High later | No | Unclear | High | Very high | False claims | Research only |

## First slice: done when

1. The five Djedhor records are separate, and the Cairo torso link reads "probable".
2. The 7 audit questions that failed, and their paired checks, behave as in `../AUDIT/wrong_answers.md`.
3. The 60-question blind set, written by other people, has been run once and passed its gate.
4. A visitor on a phone can scan, read, open a source and view the cast in 3D.
5. The cast is labelled "1933 plaster cast" wherever the model appears.
6. The demo also works without internet, from a saved copy.

## Changes to the repository

Small, and without moving everything at once:

- Keep `src/nilothea/` as the Python application and add a `storage/` part for PostgreSQL.
- Add `apps/web/` for the interface when that step starts.
- Remove the Qdrant code and dependency, and the Neo4j statement generator, **after approval**.
- Leave the proposal's other folders until something needs them.

## Cost

| Item | First slice | If the free tier is not enough |
|---|---|---|
| PostgreSQL on Neon | $0: 1 GB per project, 100 compute hours a month, sleeps after 5 minutes idle, Frankfurt available | Pay per use: $0.106 per compute hour and $0.35 per GB a month |
| API and web interface | $0: run on the owner's computer | A hosting choice for February, asked separately |
| Models | $0: none used | Asked separately |
| Disk | Under 50 MB for the database driver and code; more when the web interface starts | |

Prices from [Neon plans](https://neon.com/docs/introduction/plans) and [Neon pricing](https://neon.com/pricing), read 25 December 2026. The disk figure is an estimate.
