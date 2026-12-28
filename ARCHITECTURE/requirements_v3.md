# Proposals v3.0 and v5.0 against what exists

25 December 2026, extended on 28 December. **Covered** means working and tested here. **Partly** means a working piece exists. **Missing** is worth building. **Deferred** waits for a condition. **Blocked** needs someone else.

| Requirement (section) | State | What exists, or what it waits for |
|---|---|---|
| Separate records, never merged (5.1, 8.1) | Covered | 16 records in `data/pilot/records.yaml` |
| Finding a record by number or name (5.1) | Covered | `/v1/objects/search` |
| Source and rights register (5.2) | Covered | `data/sources.yaml`, checked at import |
| Claims with evidence, certainty and conflicts (5.3, 8.2) | Covered | 67 claims, all still unreviewed |
| Relations and time (5.4) | Partly | Relations with certainty: yes. Periods as records: no |
| Three languages (5.5) | Partly | Questions and answers work. No native reviewer yet |
| Answers from evidence only (5.9) | Partly | Known faults repaired. Independent test missing |
| Language models, image comparison (5.6, 5.7) | Deferred | A measured benefit over the rules, and licensed data |
| THOTH, hieroglyph reading (5.8) | Deferred, RESEARCH-ONLY | Licensed corpus and an Egyptologist |
| 3D model with exact labelling (5.10, 8.4) | Partly | Facts, credit and licence served. Viewer missing, file not downloaded |
| Sensors, digital twin, simulation (5.11 to 5.13) | Not applicable now | A partner with real measurements |
| Visitor pages, QR (5.14, 8.3) | Covered, local only | `web/`. 3D viewer ready, real model missing. No visitor or screen-reader user has tried it |
| PostgreSQL, PostGIS, pgvector (7) | Missing | Schema drafted. Needs the owner's Neon account |
| Data checks and versions (9.1) | Covered | Import checks, checksum, version |
| Model lifecycle and registry (9.2, 9.4) | Partly | Release record and gate. No model to manage |
| Prompts, cost, tracing of models (9.3) | Not applicable now | No language model |
| Monitoring (9.5) | Partly | One log line per question. No dashboard |
| Data classes (10.2) | Covered | Withheld at import |
| Sign-in and roles (10.3) | Deferred | A second editor |
| Encryption (10.4) | Deferred | Hosting |
| API protection (10.5) | Covered for local use | `security_controls.md` |
| Checks on incoming files (10.6) | Partly | No virus scan |
| AI security (10.7) | Partly | Tested against instructions in questions |
| Supply chain (10.8) | Partly | Checks run by hand |
| Security operations, incidents (10.9, 10.10) | Partly | Written, restore rehearsed locally |
| Privacy and Egyptian law (10.11) | Partly | No personal data kept. Lawyer needed |
| Hidden benchmark (11.2) | Blocked | Two authors and a checker |
| Human evaluation (11.6) | Blocked | Reviewers and visitors |
| Interviews, team, registration (12) | Blocked | The owner, **by 31 December 2026** |
| Business model (13) | Missing | Interviews first |

## The demo in section 12.2

| Step | State |
|---|---|
| 1. Search for the object | Works in the API, no page |
| 2. Tell the two cities called Athribis apart | Works in the API, no page |
| 3. Original, cast and related pieces kept apart | Works in the API, no page |
| 4. Relations with certainty | Works in the API, no page |
| 5. Question in three languages | Works in the API, no page |
| 6. Sources for every sentence | Works in the API, no page |
| 7. A real disagreement | Works in the API, no page |
| 8. 3D model | Missing |
| 9. A security behaviour | Works: a restricted record disappears everywhere |

## What proposal v5.0 adds, 28 December 2026

| Requirement | State | Where, or what it waits for |
|---|---|---|
| Every one of the 235 questions accounted for (14.3) | Covered | `AUDIT/evaluation_reconciliation_235.md` |
| Hidden test protocol (14.1) | Covered; the test itself is blocked | `RESEARCH/blind_benchmark_spec.md` and `handover.py` |
| Package for reviewers (phase 3) | Covered | `RESEARCH/claims_for_review.csv` |
| Operating decisions as numbered records (13.4) | Covered, proposed | ADRs 7 and 11 to 14 |
| Decision for each of the 35 ideas (4) | Covered | `RESEARCH/gap_analysis_35_ideas.md` |
| Five selected ideas (5) | Deferred | Licensed 3D parts, repeat surveys, two collections, checked statistics |
| Evidence passport (6.1) | Partly | Claims, sources and rights are served. No single export |
| Gap explorer (6.2) | Partly | Import reports withheld claims. No list of gaps with owners |
| Change monitor for sources and rights (6.3) | Missing | Now by hand. `quarantined` and `revoked` already hide claims |
| Collection import mapper (6.4) | Deferred | A second collection |
| Accessible, light pages (6.5) | Partly | Works by keyboard and without scripts, with no downloaded fonts or images. No outside accessibility test |
| Linked Art export (6.6) | Deferred | An institution that needs it |
| Claim states of 9.3 | Partly | Ours are SUPPORTED, INTERPRETATION, UNKNOWN, REJECTED, SUPERSEDED. Disputes are worked out from the values. INFERRED and RECONSTRUCTED belong to 3D parts |
| Rights states of 12.1 | Partly | Decision and allowed uses per source. No expiry date |

## Where each document of section 18 lives

Existing files were kept instead of creating a second set under `docs/`.

| Topic | File |
|---|---|
| Vision and requirements | The proposal PDF, and this file |
| Competitors, gaps, data, dossier, evaluation, licences | `RESEARCH/` |
| Architecture, data model, API, decisions, risks | `ARCHITECTURE/` |
| Model catalogue and operations | `ai_operations.md` |
| Threats; controls | `security_threat_model.md`; `security_controls.md` |
| Privacy and governance; incidents | `privacy_and_governance.md`; `incident_and_recovery.md` |
| Roadmap; decisions waiting | `../ROADMAP.md`; `../AUDIT/decision_register.md` |
| Tests and environment | `AUDIT/`. The v5.0 names `TEST_REPORT.md`, `hidden_test_protocol.md` and `SECURITY_AND_PRIVACY_READINESS.md` are covered by the files above, to avoid two versions of one fact |
