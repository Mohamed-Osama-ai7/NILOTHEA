# NILOTHEA

[![check](https://github.com/Mohamed-Osama-ai7/NILOTHEA/actions/workflows/check.yml/badge.svg)](https://github.com/Mohamed-Osama-ai7/NILOTHEA/actions/workflows/check.yml)

Heritage intelligence platform. The pilot is a journey over the healing statue of Djedhor the Saviour from Athribis (Benha): visitors follow the water, then ask. Six languages: Arabic, English, French, German, Italian, Spanish.

![The basin scene: water runs over the scan into the base](docs/journey.jpg)

The water is our drawing on a 3D scan of a 1933 plaster cast. Scan: The Egypt Centre, CC BY 4.0, adapted (`NOTICE.md`).

**The whole story in Arabic: [PROJECT_REPORT.md](PROJECT_REPORT.md).** Everything runs on one computer; the page is not online, and no expert has reviewed it yet.

## Run

Needs [uv](https://docs.astral.sh/uv/) and Node.js 24.

```
uv sync
uv run python -m nilothea.fetch_model
uv run pytest
uv run python -m nilothea.evaluation
uv run python -m nilothea.release
uv run python -m nilothea.handover
uv run uvicorn nilothea.api.main:app --port 8010 --no-access-log
```

The page, in a second terminal, needs Node.js:

```
cd web
npm ci --ignore-scripts
npm run build
npm start
npm test
```

Then open http://127.0.0.1:3000. `npm test` needs the engine, the built page and `npm start`.

**The 3D model** is already prepared in `web/model/`. To prepare it again, download it as GLB from its [Sketchfab page](https://sketchfab.com/3d-models/djedher-the-saviour-w302-combined-6d103e81f2d34611a7416d5e23c3d4ca) (sign-in needed), keep it in this folder, then in `web`:

```
npm run model -- ..\djedher_the_saviour_w302_combined.glb
```

It checks the file, writes a full and a light copy, and records what changed. `web/model/README.md` has the details.

**The meaning model.** `fetch_model` downloads multilingual-e5-small (135 MB, MIT) into `models/e5/` and checks it. Without it the engine works, but suggests no questions.

**The language model is off.** To try it: `uv sync --extra llm`, then set `NILOTHEA_LLM=anthropic` and your own `ANTHROPIC_API_KEY` in the environment and restart the engine. This costs money on your account. Never write the key in a file of this project. It has not been run with a real model yet.

**Starting it.** Start it with `npm`, not `next`: our command switches off Next.js usage reports. `NILOTHEA_API` changes the engine's address, and `NILOTHEA_SITE` sets the public address used in QR codes.

API docs: http://127.0.0.1:8010/docs. Ask with `POST /v1/ask` and `{"question": "..."}`.

## Status

`STATUS.md` holds the current state of every part. `ROADMAP.md` shows what comes next, and `AUDIT/decision_register.md` what waits for the owner.

| Folder | Holds |
|---|---|
| `web/` | The visitor page (Next.js) |
| `AUDIT/` | Tests, faults found, component list, saved copies |
| `RESEARCH/` | Sources, licences, conflicts, competitors, evaluation and interview plans |
| `ARCHITECTURE/` | `architecture.md` (system design, system and software architecture), decisions, risks, security, privacy and operations |

**Known limits:** the engine repairs the seven wrong answers of the first audit, but new phrasings can still go wrong: 4 of its first 64 answers to new questions did not fit the question (`AUDIT/answer_engine_v2.md`). It misses many unusual phrasings. For a demo, use questions tried beforehand. The page runs on this computer only.

All text in all six languages is an unreviewed draft.

**Checks:** `.github/workflows/check.yml` runs every test on a clean Linux computer at GitHub after each push.

**Rights:** `NOTICE.md`. The project's own code and texts have no licence yet.
