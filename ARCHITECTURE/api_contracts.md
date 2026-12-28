# API contracts

Version 1. **Built and tested, running locally only** (`src/nilothea/api/`), except where marked "later". JSON over HTTPS, all paths under `/v1`. The public API only reads; the one thing it writes is a trace without the question text.

## Endpoints in the first slice

| Endpoint | Returns |
|---|---|
| `GET /health` | Service state and data version |
| `GET /v1/objects/{id}` | Names, identifiers, every claim with its sources, disagreements, parts |
| `GET /v1/objects/search?q=&lang=` | Matching records. An accession number is tried first |
| `GET /v1/objects/{id}/relationships` | Related records, each with status and sources |
| `GET /v1/graph` | All records and links |
| `GET /v1/sources` | Sources in use |
| `GET /v1/objects/{id}/models` | 3D models, what they show, credit and licence |
| `GET /v1/sources/{id}` | Source, licence, allowed uses and the day they were checked |
| `GET /v1/assets/{id}/rights` | Later, with the database |
| `GET /v1/objects/{id}/questions` | Our ready-made questions about it |
| `GET /v1/objects/{id}/story` | Optional opening text with its sources. Empty while the language model is off |
| `POST /v1/ask` | An answer, a choice, suggestions or a refusal |

The former paths `/v1/assertions`, `/v1/entities` and `/v1/answers` are gone. Nothing outside the project uses them.

Later, once a second person edits data: `POST /v1/claims/{id}/review`, `POST /v1/relationships/{id}/approve`, `GET /v1/review-queue`, `POST /v1/sources/import-preview`, `GET /v1/queries/{trace_id}`. Until then, import and review happen through data files and a command. Conservation endpoints wait for a data partner.

## Asking a question

```json
POST /v1/ask
{ "question": "What is the statue made of?", "answer_language": "en", "object_id": "ent_je46341" }
```

`question` holds 1 to 500 characters. `answer_language` is `ar`, `en` or `de`; if missing, the question's language is used. `object_id` is optional and sent by the object page.

```json
{
  "outcome": "answered",
  "properties": ["material"],
  "records": [ { "id": "ent_je46341", "label": "…", "type": "object", "nature": "original" } ],
  "statements": [
    {
      "claim_id": "clm_je_material_granodiorite",
      "text": "The Egyptian Museum describes the stone as granodiorite.",
      "status": "SUPPORTED",
      "certainty": null,
      "review": "DRAFT",
      "citations": [
        { "source_id": "src_cairo_museum", "institution": "Egyptian Museum, Cairo",
          "locator": "Material", "stance": "supports", "url": "https://egyptianmuseumcairo.eg/…" }
      ]
    },
    {
      "claim_id": "clm_je_material_basalt",
      "text": "The Egypt Centre newsletter calls it black basalt.",
      "status": "SUPPORTED",
      "certainty": null,
      "review": "DRAFT",
      "citations": [ { "source_id": "src_ec_newsletter", "institution": "The Egypt Centre",
          "locator": "page", "stance": "supports", "url": "https://…" } ]
    }
  ],
  "disagreements": [ { "property": "material", "values": ["Granodiorite", "black-basalt"] } ],
  "choices": [],
  "related": [],
  "trace_id": "6f0c…",
  "data_version": "2026-12-25.2",
  "rules_version": "…"
}
```

| `outcome` | When | Filled fields |
|---|---|---|
| `answered` | The record and property are known, and cited claims exist | `statements` |
| `needs_choice` | A name fits more than one record | `choices`, each with a distinguishing detail |
| `not_established` | The record is known, but no claim answers this | `related`, clearly separate |
| `declined` | Outside the collection | none |

The example is shortened: other sources say black granite, and all values must appear.

A refusal is a normal result with status 200, not an error.

**Promises to the interface**

- Every statement has at least one citation.
- `related` is never presented as the answer.
- Draft wording is always marked, so the page can say "not yet reviewed".
- A 3D model always says what it depicts and whether that is a copy.

## Rules for all endpoints

| Topic | Rule |
|---|---|
| Errors | `{ "error": { "code", "message", "trace_id" } }`. Codes: `invalid_request` 422, `not_found` 404, `not_allowed` 405, `too_large` 413, `too_many_requests` 429, `unavailable` 500 |
| Hidden records | Return 404, with no hint that they exist |
| Lists | Search returns at most 50. Paging comes later |
| Caching | Later. Answers and `/health` carry the data version |
| Languages | Every public claim must have all three wordings, or the import is refused |
| Raw and parsed values | `value_raw` is returned as the source wrote it. The parsed value is used only to find disagreements |
| Changes | Adding fields is allowed in version 1. Removing or renaming needs version 2 |
| Limits | 30 questions a minute per address, to be adjusted after measuring |

Target for `/v1/ask`: 95 of 100 answers within 1.5 seconds while the database is awake. Measured on this computer without a database: median 5 ms, slowest 14 ms over 30 questions. A sleeping free database adds a delay on the first request, so the demo wakes it beforehand.
