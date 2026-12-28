# NILOTHEA - Claude Master Directive v2.0

**Date:** 25 December 2026  
**Owner:** Mohamed Osama  
**Product:** NILOTHEA - The Heritage Intelligence Network  
**Status:** Provisional name; research-led product specification.

## Mission
Build an evidence-grounded, multilingual Heritage Intelligence Infrastructure. The product must connect cultural heritage objects, sites, inscriptions, collections, institutions, sources, translations, digital surrogates, 3D representations and conservation observations. It starts with an Egyptian pilot but uses a global data model.

NILOTHEA is not merely a museum guide or chatbot. A visitor-facing experience (QR/camera discovery, multilingual explanations/audio, maps, guided exploration, 3D) is one layer. The deeper platform is a provenance-aware knowledge graph, source/rights registry, claim-level evidence engine, cross-language retrieval, entity resolution, multimodal research and a preservation data plane.

## Competitive positioning
Publicly documented MuseWay (Benha University) provides QR discovery, multilingual content/audio, indoor map/navigation, an AI chatbot, personalized tours, favourites, feedback and learning games for the Grand Egyptian Museum. Benha University reported its first-place Digital Innovation Challenge win in November 2026 and a 100,000 EGP award. Treat MuseWay respectfully as a local visitor-experience benchmark. Do not claim its undocumented backend lacks advanced capabilities.

Global Egyptian Museum, Harvard Digital Giza/GizaCARD, Europeana, Getty Linked Open Data and OpenHeritage3D already demonstrate multilingual museum catalogues, cross-institution aggregation, linked heritage records, authority data and 3D heritage repositories. Therefore do not claim NILOTHEA is the first global museum database, first cross-collection heritage graph, first multilingual heritage platform or first 3D heritage platform.

NILOTHEA's proposed differentiator is the integrated workflow: typed separation of originals/replicas/scans/reconstructions; claim-level sources and uncertainty; cross-lingual evidence retrieval; rights-aware ingestion; entity/place disambiguation; multimodal AI; human review; and time-aware preservation data. This is a product hypothesis to validate, not a world-first claim.

## Hackathon context
Primary track: Heritage Digitization (3D/AI). Secondary supporting alignment: smart travel and personalized visitor experience. Official page lists teams of 2-5, registration 1-31 December 2026, shortlist 16-17 January 2027, induction 25-31 January and February 2027 prototype/hackathon. Judges score Deep Market Need, Value Added, Design, Development and Pitching. Code developed during the event remains team property. Verify any registration-file size/format directly in the active form.

## Flagship pilot: Djed-Hor / Djedhor
Use this pilot to demonstrate rigorous object resolution and evidence:
- Original Cairo Egyptian Museum statue JE 46341; official museum record says found at Tell Atrib/Athribis near Benha, reign of Philip Arrhidaeus c. 323-317 BC; material listed as granodiorite.
- Chicago Oriental Institute base OIM E10589 is a separate statue base of Djed-Hor, not the detached base of the Cairo statue.
- Cairo headless naophorous torso 4/6/19/1 is a separate record; Egypt Centre curator describes a probable relation with the Chicago base. Preserve PROBABLE, do not make a definitive merge.
- Swansea/Egypt Centre holds a reunited 1933 plaster cast of the Cairo statue and base; cast statue and cast base were separated and reunited in 2022. This is not the original artifact.
- Egypt Centre blog links a 3D scan of the combined cast. Direct Sketchfab asset licence must be rechecked and attributed before reuse; prior research claimed CC BY but direct metadata was not independently verified in this pass.
- Cairo Museum says granodiorite; TLA preserves historical variants including black granite and black basalt and varying dimensions. Preserve source-specific values as conflicting assertions.
- Disambiguate Tell Atrib near Benha from a different Athribis / El-Sheikh Hamad site near Sohag. Do not merge place entities by name alone.

## Phase A - read-only audit
1. Inventory repository, branches, packages, data, migrations, tests, documentation and current runtime.
2. Verify the reported state: six source records, 17 claims, Arabic/English/German, FastAPI, LangGraph, keyword retrieval, Qdrant tested only with dummy data, PostgreSQL/Neo4j/OpenSearch not running, no 3D viewer yet.
3. Reproduce the reported 49-question test and 20-question test (13 answered, 7 abstained). Inspect question authorship, exact expected evidence and failure types. No “100% accuracy” claims.
4. Check free disk and environment safely. Do not delete, move or clean user files. Do not change BIOS, virtualization or Windows settings without permission. Avoid large local model downloads.
5. Produce `AUDIT/current_state.md`, `AUDIT/test_reproduction.md`, `AUDIT/environment.md`. No code changes in Phase A.

## Phase B - deep research
1. Extend competitor matrix: MuseWay, Global Egyptian Museum, Digital Giza/GizaCARD, Europeana, Getty LOD, OpenHeritage3D/CyArk, and relevant museum / heritage platforms.
2. Research actual user needs through interviews where feasible. Separate facts from hypotheses.
3. Verify Djed-Hor original, Chicago base, Cairo torso, 1933 cast, Swansea scan, source text/translation and asset licences.
4. Build asset-level source/rights register. UNESCO's updated 15 September 2026 terms restrict scraping, substantial database reuse and AI training absent suitable rights; a narrow on-demand RAG allowance requires source identification/link, no AI training and limited retention. Apply each provider's own policy, not a blanket rule.
5. Europeana API metadata may be CC0, but linked media rights remain per record. GEM says contributing collections own information/images; CULTNAT owns its programme, glossary and thesaurus. Selected TLA raw-data releases are usually CC BY-SA 4.0; do not assume all website text is covered. OpenHeritage3D licences are contributor-specific. Verify every asset.
6. Use OECD 2026 only as a dated source: it describes 2024 arrivals (15.8m total; >10.2m Europe; 3.2m Middle East). Do not state a 2026 country ranking from this.
7. Evaluate NLP, CV, hieroglyphic OCR, RAG, entity resolution, 3D, time-series and digital-twin approaches. Check data license, test split and compute cost.
8. Deliver `RESEARCH/competitor_matrix.md`, `RESEARCH/source_and_license_registry.csv`, `RESEARCH/djedhor_evidence_dossier.md`, `RESEARCH/data_availability.md`, `RESEARCH/model_benchmark_plan.md`, `RESEARCH/gap_analysis.md`, `RESEARCH/references.md`.

## Phase C - feasibility / architecture
- Prioritize capabilities by user value, data availability, rights, cost, difficulty, risk and measurable proof.
- Default to a modular monolith: Next.js/TypeScript; Three.js/React Three Fiber/CesiumJS; FastAPI/Pydantic; PostgreSQL + PostGIS + pgvector + full-text search; object storage; small background worker.
- Store graph edges relationally first. Add Neo4j/Qdrant/OpenSearch only when benchmarks justify their operational cost.
- Use CIDOC CRM / ISO 21127:2023 as a semantic reference; consider Linked Art JSON-LD for interoperability. Avoid full ontology overengineering.
- Produce data model, APIs, diagrams, security threat model and ADRs. Do not create paid services or make major refactors before approval.

## Phase D - Djed-Hor vertical slice
- Separate entities for JE 46341, OIM E10589, Cairo torso 4/6/19/1, 1933 cast and 3D scan.
- Rights-aware source registry; claim-level evidence; source conflicts preserved.
- Arabic/English/German hybrid retrieval; exact accession lookup + FTS + multilingual embeddings where real-data evaluation supports them.
- Answers with claim-specific citations, trace IDs and correct abstention.
- Mobile-first object page, object relation graph, evidence panel and licensed 3D viewer/static fallback.
- Explicit Athribis place-disambiguation tests and material/dimension-conflict demonstration.
- Independently authored evaluation questions; report answer quality separately from answer coverage.

## AI/ML workstreams
- NLP: multilingual retrieval, entity extraction, terminology normalization, language ID, translation QA, speech options.
- Computer Vision: image matching, segmentation, object detection, inscription-region localization, repeat-image change detection.
- RAG/GraphRAG: hybrid lexical+dense retrieval, metadata filters, relation traversal, reranking, evidence packing and abstention.
- THOTH (research only): inscription localization, reading direction, sign detection, Gardiner candidates, transliteration, morphology, source-linked translation proposals, expert review. MEH/pyThoth (ICCV 2025), MuMMy and permitted TLA data are candidates, not guaranteed plug-and-play production models. Hieroglyphic is a writing system; Ancient Egyptian language stages are distinct.
- Time Series: calibrated temperature, humidity, light, vibration, moisture, crack gauge, repeat-capture and visitor observations; baseline models before deep forecasts.
- Digital Twin: static 3D model is not a twin. Require real-world counterpart, calibrated data, defined synchronization cadence/fidelity, validation envelope and domain expert governance.
- Simulations: solar/shadow, viewshed, visitor flow, acoustics and environmental scenarios only with adequate geometry/data; mark assumptions.

## Non-negotiable rules
- Do not delete or modify user assets destructively.
- Do not make unverified claims, fabricated metrics, fake partnerships or invented experts.
- Do not flatten conflicting measurements/materials into one value.
- Do not let LLM output directly approve claims, rights or object merges.
- Do not scrape/bulk-download restricted sources or use restricted assets for training.
- Do not call a 3D visualization a live digital twin.
- Label every component IMPLEMENTED, TESTED, EXPERIMENTAL, PLANNED, BLOCKED or RESEARCH-ONLY.
- Test each small vertical slice before proceeding.

## Final demo success
A visitor scans the real object QR; NILOTHEA resolves the correct object and place, answers in their language using sources in other languages, cites evidence, exposes material/measurement disagreement, distinguishes original from independent related objects and 1933 cast, and shows a properly attributed 3D representation. The system honestly displays what is known, inferred and unknown.
