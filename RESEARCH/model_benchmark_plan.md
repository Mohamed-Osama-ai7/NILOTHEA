# Model benchmark plan

Nothing here has been run. No model has been downloaded.

## Order of work

1. **Baseline:** current keyword search on the development questions.
2. **Without a model:** PostgreSQL full-text search, exact accession lookup, and a check that the evidence matches the question type.
3. **With embeddings:** add meaning-based search only if it beats step 2 on real evidence.
4. **With a language model:** only after 1–3, and only to phrase approved evidence. The citation check stays.

## Embedding candidates

Sizes and licences read from Hugging Face on 25 December 2026.

| Model | Licence | Download | Note |
|---|---|---|---|
| multilingual-e5-small | MIT | 471 MB; a compressed 118 MB file exists | First candidate. The compressed file targets newer processors, so test speed and quality here |
| paraphrase-multilingual-MiniLM-L12-v2 | Apache 2.0 | 471 MB; 235 MB variant | Second candidate |
| Qwen3-Embedding-0.6B | Apache 2.0 | 1.2 GB | Too large for this disk now |
| bge-m3 | MIT | 2.3 GB | Too large for this disk now |
| embeddinggemma-300m | Gemma terms, access on request | 1.2 GB | Skip |
| Hosted embedding API | Provider terms | None | No disk use, but needs a key, a budget and a privacy check |

An embedding model does not fix the wrong answers by itself. "Who found it?" and "Where was it found?" are close in meaning, so step 2 comes first.

## Question sets

Models are compared on development questions only. The final check uses the 60-question blind set in `blind_benchmark_spec.md`: 40 answerable, 10 unanswerable, 10 ambiguous or conflicting. The order of tests is in `evaluation_plan.md`.

## What we report

| Measure | Definition |
|---|---|
| Coverage | Answerable questions that got an answer |
| Correctness | Given answers that a reviewer accepts |
| Correct refusals | Unanswerable questions refused |
| Recall at 5 | Per question language |
| False merges | Must be 0 |

Always give counts such as "13 of 20", per language, next to the date and data version. Never combine them into one accuracy figure.

## Later workstreams

| Area | First experiment | Needed before starting |
|---|---|---|
| Entity resolution | Rules on accession, place and type against the Djedhor family, with the two Athribis sites as hard negatives | Data model from Phase C |
| Computer vision | Match visitor photos of the cast and similar statues using pretrained features | Photos with permission |
| THOTH | Reproduce published results on MEH | Licence review, GPU access |
| Time series | None | Real measurements |

Published work on Arabic–English retrieval found a bias toward one language and suggests drawing evenly from both [AM]. We found no benchmark covering Arabic, German and heritage together.
