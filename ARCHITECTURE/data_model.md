# Data model

The same model already runs from data files (`data/pilot/records.yaml`, TESTED). The database draft is `schema_draft.sql`, not in use. It keeps records apart, ties every fact to a source, and shows nothing without citation rights.

```mermaid
erDiagram
  entity ||--o{ entity_name : "is called"
  entity ||--o{ entity_identifier : "is numbered"
  entity ||--o{ claim : "is described by"
  entity ||--o| place : "is located"
  predicate ||--o{ claim : "types"
  claim ||--o{ claim_evidence : "rests on"
  claim ||--o{ claim_text : "is worded in"
  source ||--o{ source_asset : "provides"
  source_asset ||--o{ claim_evidence : "is cited in"
  source_asset ||--o{ rights_decision : "is governed by"
  entity ||--o| digital_surrogate : "is a 3D model"
  entity ||--o{ entity_match : "is compared in"
```

## Main ideas

**Facts and relations are one thing: a claim.** "Made of granodiorite" and "cast of JE 46341" both have a subject, a property, a status and sources. This is also why no separate graph database is needed.

**Different values are different claims.** Black granite, granodiorite and black basalt are stored side by side, each with its source. The database works out that they disagree. Nobody has to remember to mark it, and nothing is averaged or overwritten.

**Measurements carry a scope and an order.** Figure, base and whole are measured separately. The order, such as height first, is stored only if the source gives it. Different scopes are not reported as a conflict.

**Parts are records too.** The figure and base of JE 46341, and of the cast, each have a record joined by a component link. The full list is in `djedhor_entity_model.md`.

**Every link has a kind.** Identity, component, replica, representation or association. How certain it is gets stored apart.

**Records are never merged.** Two records may be judged the same or different, with a reason and a name, but both stay.

**Rights belong to one asset.** The text, the photos and the 3D model of one museum page are separate assets. Each rights decision is added, never edited. The latest one counts.

**The public side sees views only.** The API account cannot read the main tables, so an unread or revoked source cannot leak through a coding mistake.

## Status of a claim

| Label shown | Stored as |
|---|---|
| Supported | `SUPPORTED` |
| Interpretation | `INTERPRETATION` |
| Probable | `INTERPRETATION` with certainty `PROBABLE` |
| Disputed | Worked out from differing values |
| Unknown | `UNKNOWN`, with the sources that were checked and are silent |
| Rejected | `REJECTED`, with the source that rules it out |
| Replaced | `SUPERSEDED`, never shown |

## Djedhor in this model

| Subject | Property | Value | Status |
|---|---|---|---|
| JE 46341 | found at | Athribis, Benha | Supported |
| JE 46341 | found on | 10 September 1918 | Supported |
| JE 46341 | found by | none | Unknown: Daressy names no finder |
| JE 46341 | material | Black granite; granodiorite; black basalt | Each supported by a source, so **disputed** |
| Figure of JE 46341 | dimensions | Height 65 cm, plus thin base 13.5 cm; "78x43x25 cm" | **Disputed** |
| Base of JE 46341 | dimensions | 94 × 56 × 31 cm; "93x53x38 cm" | **Disputed** |
| OIM E10589 | same monument as | Cairo torso 4/6/19/1 | Interpretation, **probable** |
| OIM E10589 | missing base of | JE 46341 | **Rejected** |
| W302 cast | cast of | JE 46341 | Supported |
| 3D model | depicts | W302 cast | Supported |

`UNKNOWN` for "found by" is allowed only after someone checks the listed sources for a finder. A missing record gives the visitor a softer sentence: "our records do not cover this".

## Meaning of properties

CIDOC CRM is a reference, not a framework we run. Each property notes its nearest CIDOC term, so a Linked Art export is possible later. The mapping needs a check against the current CIDOC release before we call it compatible.

## Tables in the proposal that wait

| Proposed table | Now | Add when |
|---|---|---|
| objects, people, places, periods, institutions | One `entity` table with a kind | A kind needs its own fields |
| relationships, interpretations, translations | `claim` and `claim_text` | |
| events | Properties such as `found_at` | We need dates and people for one event |
| inscriptions, segments | Claims with a source location | Showing text on the 3D model |
| review_tasks, users, roles, api_keys | Names in the review fields; one account for import, one for the API | A second person edits data |
| conservation_observations, sensors, sensor_readings | None | A partner supplies measurements |

## What was tried

The schema ran on an in-memory PostgreSQL 19 (PGlite 0.6.4) in a temporary folder, with a small Djedhor sample, not the full pilot data.

- 14 forbidden actions were refused, among them: one accession number on two records, a reviewed text without a reviewer, editing rights history, a "probable" label on a supported claim, and the API account reading or changing main tables.
- Marking a source as revoked hid its claim at once.
- The path 3D model → cast → original → Benha was found with an ordinary query.
- An unread source (TLA) stayed hidden.

Not tried yet: the full pilot data, the hosted service, speed, and backup.

## Known limits

- A visible claim may have contradicting evidence that we cannot cite. The import must report this to the reviewer.
- Each embedding model size needs its own column. The draft fits the first candidate, 384 numbers.
- Correcting a rights mistake adds a row, so a wrong decision stays in the history. That is intended.
