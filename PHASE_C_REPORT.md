# NILOTHEA: Phase C report

**Kept as a record of that moment.** Work has moved on since; the current state is in `STATUS.md`.

For Mohamed Osama, 25 December 2026. **Documentation only. No source code, data or tests were changed. Work stops here until you approve.**

## Summary

- **The idea holds up.** The Djedhor statue gives a real, documented case of what NILOTHEA is for: a copy, a separate base, a probable match, and sources that disagree about stone and size.
- **The answer engine is not ready to show.** Seven of 26 new questions got a wrong answer, from five different faults.
- **We found the discovery date** in the first publication: 10 September 1918. It was missing from our records.
- **The largest gaps need people, not code:** a teammate by 31 December, interviews, question authors and reviewers.

## 1. Verified facts

We opened each source ourselves.

| Fact | Source |
|---|---|
| JE 46341 came to light on 10 September 1918 during earth removal at Tell Atrib. No finder is named | [Daressy 1919](https://archive.org/details/annalesduservice18egyp), p. 113 |
| Its figure and base are two separate pieces | Daressy, p. 113; [Jelínková-Reymond 1956](https://archive.org/details/BdE23), p. 2 |
| It dates to the reign of Philip Arrhidaeus, about 323–317 BC | [Egyptian Museum](https://egyptianmuseumcairo.eg/artefacts/statue-of-the-priest-of-god-amun-called-djedhor/) |
| Chicago's OIM E10589 is the base of another statue, now missing | [OIMP 23](https://oi-idb-static.uchicago.edu/multimedia/85/oimp23.pdf), no. 52 |
| The plaster cast was made in 1933. Its figure was in the Petrie Museum and its base in Swansea until they met again on 29 November 2022 | [Egypt Centre](https://egyptcollectionblog.blogspot.com/2022/12/reuniting-statue-of-djedhor-saviour.html) |
| The 3D model is by The Egypt Centre, licensed CC BY 4.0 | [Model page](https://sketchfab.com/3d-models/djedher-the-saviour-w302-combined-6d103e81f2d34611a7416d5e23c3d4ca); proof saved |

**One thing you asked to confirm is not so.** The model page does not say "1933 plaster cast". It has no description, only a tag, "cast". The Egypt Centre's article supplies that fact and links to this model. Our own label must therefore say it. See [model_3d_record.md](RESEARCH/model_3d_record.md).

## 2. Unverified claims

| Claim | Why it is open |
|---|---|
| The Chicago base and Cairo torso 4/6/19/1 were one monument | "Probable" in one article. Sherman's 1981 study not read |
| TLA's size and stone for JE 46341 | Seen only in a search excerpt; the page asks for a bot check |
| The museum's 78 cm includes the thin base Daressy lists apart | Our arithmetic: 65 + 13.5 = 78.5 |
| Visitors and professionals have this problem | No interviews yet |
| 15.8 million visitors in 2024 | From the proposal; OECD refused our request |
| Rivals lack our features | Not tested, so never claim it |

NILOTHEA has no partnership with, or endorsement from, any institution named here.

## 3. Conflicting evidence

All 38 entries are in [discrepancy_register.csv](RESEARCH/discrepancy_register.csv). Nothing is averaged or chosen.

| Topic | Values |
|---|---|
| Stone | Black granite (1919, 1956); granodiorite (museum); black basalt (Egypt Centre newsletter) |
| Height of the figure | 65 cm plus a 13.5 cm thin base (1919); 78 in "78x43x25", order not stated (museum) |
| Base | 94 × 56 × 31 cm (1919, 1956); "93x53x38" (museum). The 31 and 38 remain unexplained |
| Findspot | South-east of the site, near the Coptic cemetery (1919); "in the Temple of Athribis" (newsletter) |
| Which monument came first | Chicago's: stated as fact by Chicago, "likely" by the Egypt Centre |

The nine records and their links are in [djedhor_entity_model.md](ARCHITECTURE/djedhor_entity_model.md).

## 4. Benchmark findings

| Set | Correct | Wrong | Missed | Correct refusals |
|---|---|---|---|---|
| 49 questions | 27 | 0 | 8 | 14 |
| 26 audit questions | 6 | **7** | 5 | 8 |

- **The 20-question set is inside the 49.** There are 75 different questions, all by one author. None of the results is independent.
- **The seven failures have five causes:** question type lost (3), wrong property (1), doer and receiver confused (1), words joined from two records (1), a name read as a size (1). Each has a test case in [wrong_answers.md](AUDIT/wrong_answers.md).
- **One fix is not enough.** Checking "who" against "where" would still let "Who is the king of Chicago?" through.
- **The first audit needed correcting.** Two refusals we called right were gaps in our records.
- **The 60 blind questions are not written.** I build the engine, so mine would not be hidden. The [specification](RESEARCH/blind_benchmark_spec.md) and [template](RESEARCH/blind_benchmark_template.csv) are ready for two outside authors to write the questions and gold answers.

## 5. Remaining risks

The five that matter most, from [risk_register.md](ARCHITECTURE/risk_register.md):

1. No second member by 31 December means no registration.
2. The engine gives wrong answers today.
3. No interview supports the need yet, and need is a judging criterion.
4. No authors, native-speaker reviewers or Egyptologist.
5. The project folder has no version history or backup.

## 6. Recommended MVP

**In:** one object page for Djedhor; nine linked records; sources and disagreements shown; Arabic, English and German; 3D view of the cast; a QR code to open the page; an offline copy for the event.

**Out:** language model answers, photo recognition, THOTH, sensors, digital twin, more objects, visitor accounts.

**Cut first if time is short:** the drawn relation graph (keep a list), then QR.

## 7. Next steps, by priority

Nothing below starts without your approval.

| # | Step | Working time for Claude | Depends on |
|---|---|---|---|
| 1 | Start version control and a private backup | 5 minutes | Your approval, and where to keep it |
| 2 | Rewrite the records: parts, torso, discovery date, sizes, separate values | 20–30 minutes | Approval |
| 3 | Rebuild answering around record and property | 30–45 minutes | Step 2 |
| 4 | Add the 7 regression cases and their paired checks; relabel old sets | 15 minutes | Step 3 |
| 5 | PostgreSQL: tables, import, restricted public account | 30–45 minutes | You create the free Neon account |
| 6 | New API | 20–30 minutes | Steps 3 and 5 |
| 7 | Object page with evidence and relations | 45–60 minutes | Step 6; disk space |
| 8 | 3D viewer with still image | 30 minutes | You download the model |
| 9 | QR and offline copy | 15–20 minutes | Steps 7 and 8 |
| 10 | Blind benchmark | 10 minutes | Question authors |

These times are rough and exclude your reviews. Together they come to about 4 to 5 hours. **People will set the calendar, not the code.**

### What only you can arrange

| Need | By |
|---|---|
| At least one teammate, and the registration | 31 December |
| Two question authors and one checker | 5 January |
| Interviews with 5–8 people ([plan](RESEARCH/interview_plan.md)) | 12 January |
| One Arabic reviewer, one German reviewer, one Egyptologist | Before the shortlist, 16–17 January |
| Sherman 1981 from a library, and the TLA page saved from your browser | When possible |

**Money:** $0 for steps 1–10 as planned. Any paid service would be asked about separately.

## 8. Decisions waiting for you

Ten decision records are in [ADRs](ARCHITECTURE/ADRs/README.md), all marked "proposed". Three need particular attention:

1. **No background worker for now.** This departs from the directive. Nothing in the first slice needs one.
2. **Hosted PostgreSQL on Neon's free plan**, because the disks are nearly full.
3. **Remove the unused Qdrant and Neo4j code.** Needs your explicit yes, because it deletes code.

## How this phase was done

- Files read or changed: this report, `STATUS.md`, `README.md`, and documents in `AUDIT/`, `RESEARCH/` and `ARCHITECTURE/`. Checksums confirm that code, data and tests are unchanged.
- The draft database design ran on a temporary in-memory PostgreSQL outside the project. Its three small packages went into the temporary folder **before** your instruction not to install packages arrived. That folder has been deleted. Nothing was installed on the system.
- 14 forbidden operations were refused in that trial. The full pilot data, the hosted service, speed and backup were not tried.
- Cost: no money.
