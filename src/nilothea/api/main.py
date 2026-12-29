"""Public read API, version 1 (ARCHITECTURE/api_contracts.md). It only ever sees the public collection."""

from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import Field

from nilothea.answers.ask import AskWorkflow, Outcome
from nilothea.answers.story import Narrator, StorySentence, joinable, narrator
from nilothea.answers.understanding import rules_version
from nilothea.api.protection import protect, trace
from nilothea.evidence.claims import (
    PROPERTIES,
    Certainty,
    Claim,
    LinkKind,
    Record,
    Status,
    years,
)
from nilothea.evidence.gaps import Missing, gaps
from nilothea.evidence.models import LANGUAGES, EntityType, Language, Strict
from nilothea.ingestion.collection import Collection, disagreements, load_collection
from nilothea.linked_art import CONTEXT, linked_art
from nilothea.registry.models import Decision, Use
from nilothea.retrieval.embedding import NAME, embedder
from nilothea.retrieval.text import normalize

DATA = Path(__file__).resolve().parents[3] / "data"
API_VERSION = "0.2.0"

app = FastAPI(title="NILOTHEA", version=API_VERSION)
protect(app)


@lru_cache
def collection() -> Collection:
    return load_collection(DATA / "sources.yaml", DATA / "pilot" / "records.yaml")


@lru_cache
def workflow() -> AskWorkflow:
    return AskWorkflow(collection(), embedder())


Data = Annotated[Collection, Depends(collection)]
Workflow = Annotated[AskWorkflow, Depends(workflow)]
Lang = Annotated[Language, Query()]


class Question(Strict):
    question: str = Field(min_length=1, max_length=500)
    answer_language: Language | None = None  # defaults to the language of the question
    object_id: str | None = Field(default=None, max_length=80)  # the page the visitor is on


class Citation(Strict):
    source_id: str
    institution: str
    title: str
    attribution: str
    locator: str
    stance: str
    url: str
    languages: list[str]


class ClaimView(Strict):
    claim_id: str
    subject: str
    property: str
    object: str | None
    scope: str | None
    value_raw: str | None  # as the source gives it
    order: str | None
    text: str
    status: Status
    certainty: Certainty | None
    link: LinkKind | None
    review: str
    citations: list[Citation]


class RecordRef(Strict):
    id: str
    label: str
    type: EntityType
    nature: str | None  # original, cast or digital: always shown, so a copy is never taken for the original


class RecordView(Strict):
    record: Record
    claims: list[ClaimView]
    disagreements: list[dict]
    parts: list[RecordRef]


class Dated(Strict):
    first: int  # 360 BC is -360
    last: int
    claim: ClaimView


class InTime(Strict):
    record: RecordRef
    dates: list[Dated]  # every date a source gives; more than one when they differ


class LinksView(Strict):
    records: list[RecordRef]
    links: list[ClaimView]


class ModelView(Strict):
    model: RecordRef
    depicts: RecordRef
    note: str
    claims: list[ClaimView]
    may_display: bool
    attribution: str
    licence: str


class SourceView(Strict):
    id: str
    title: str
    institution: str
    url: str
    attribution: str
    licence: str
    decision: Decision
    allowed_uses: list[Use]
    access: str
    checked_on: str


class AnswerView(Strict):
    outcome: Outcome
    language: Language
    message: str
    properties: tuple[str, ...]
    records: list[RecordRef]
    assumed_record: bool
    statements: list[ClaimView]
    disagreements: tuple[dict, ...]
    choices: list[RecordRef]
    related: list[ClaimView]
    suggestions: tuple[str, ...]  # our own questions, closest in meaning; the visitor chooses
    trace_id: str
    data_version: str
    rules_version: str


def view(c: Claim, lang: Language, data: Collection) -> ClaimView:
    citations = []
    for e in c.evidence:
        s = data.sources[e.source]
        citations.append(Citation(
            source_id=s.id, institution=s.institution, title=s.title, attribution=s.attribution,
            locator=e.locator, stance=e.stance, url=str(s.url), languages=s.languages,
        ))
    return ClaimView(
        claim_id=c.id, subject=c.subject, property=c.property, object=c.object, scope=c.scope, value_raw=c.value,
        order=c.order, text=c.text[lang], status=c.status, certainty=c.certainty, link=PROPERTIES[c.property].link,
        review=c.review, citations=citations,
    )


def ref(record_id: str, lang: Language, data: Collection) -> RecordRef:
    r = data.records[record_id]
    return RecordRef(id=r.id, label=r.labels[lang], type=r.type, nature=r.nature)


def known(record_id: str, data: Data) -> Record:
    """A withheld record gets the same answer as one that does not exist."""
    if record_id not in data.records:
        raise HTTPException(404, "No such record.")
    return data.records[record_id]


Known = Annotated[Record, Depends(known)]


@app.get("/health")
def health(data: Data) -> dict:
    return {
        "status": "ok", "api_version": API_VERSION, "data_version": data.version, "data_checksum": data.checksum[:12],
        "rules_version": rules_version(), "records": len(data.records), "claims": len(data.claims),
        "meaning_model": NAME if embedder() else None, "language_model": narrator() is not None, "languages": [*LANGUAGES, *data.messages],
    }


@app.get("/v1/objects")
def objects(data: Data, lang: Lang = "en") -> list[InTime]:
    """Every whole object and model, oldest first. A new object appears here with no change to the program."""
    listed = []
    for r in data.records.values():
        if not r.nature or any(c.status is Status.SUPPORTED for c in data.find(r.id, "component_of")):
            continue
        dates = [(years(c.norm), c) for c in data.find(r.id, "date_made") if c.status is Status.SUPPORTED]
        listed.append(InTime(record=ref(r.id, lang, data), dates=[
            Dated(first=span[0], last=span[1], claim=view(c, lang, data)) for span, c in dates if span
        ]))
    return sorted(listed, key=lambda i: min((d.first for d in i.dates), default=9999))


@app.get("/v1/objects/search")
def search(data: Data, q: Annotated[str, Query(min_length=1, max_length=100)], lang: Lang = "en") -> list[RecordRef]:
    """An exact number first, then names. Names never decide that two records are one thing."""
    squeeze = lambda s: "".join(ch for ch in normalize(s) if ch.isalnum())
    wanted = squeeze(q)
    if not wanted:
        return []
    by_number = [r.id for r in data.records.values() if wanted in {squeeze(n) for n in r.identifiers.values()} | {r.id}]
    by_name = [r.id for r in data.records.values() if any(wanted in squeeze(name) for name in r.labels.values())]
    return [ref(i, lang, data) for i in dict.fromkeys(by_number or by_name)][:50]


@app.get("/v1/objects/{record_id}")
def record(known: Known, data: Data, lang: Lang = "en") -> RecordView:
    parts = data.parts(known.id)
    claims = [c for c in data.claims.values() if c.subject in {known.id, *parts}]
    return RecordView(
        record=known, claims=[view(c, lang, data) for c in claims], disagreements=disagreements(claims),
        parts=[ref(p, lang, data) for p in parts],
    )


@app.get("/v1/objects/{record_id}/questions")
def questions(known: Known, flow: Workflow, lang: Lang = "en") -> list[str]:
    """Ready-made questions about this record. Each one has an answer in the sources."""
    return flow.questions(known.id, lang)


@app.get("/v1/objects/{record_id}/gaps")
def missing(known: Known, data: Data) -> list[Missing]:
    """What this record still lacks, one line per reason. There is no score."""
    return gaps(known.id, data)


@app.get("/v1/objects/{record_id}/linked-art")
def as_linked_art(request: Request, known: Known, data: Data, lang: Lang = "en") -> JSONResponse:
    """The object in Linked Art 1.0, for other museums' programs."""
    if known.type is not EntityType.OBJECT:
        raise HTTPException(404, "Only objects can be exported.")
    address = str(request.url_for("as_linked_art", record_id=known.id))
    return JSONResponse(linked_art(known.id, address, data, lang), media_type=f'application/ld+json;profile="{CONTEXT}"')


@app.get("/v1/objects/{record_id}/story")
def story(known: Known, data: Data, teller: Annotated[Narrator | None, Depends(narrator)], lang: Lang = "en") -> list[StorySentence]:
    """A short text a language model joins from this record's sentences. Empty while the model is off or its text is refused."""
    claims = joinable([c for c in data.claims.values() if c.subject == known.id])
    told = teller.tell(claims, lang) if teller and claims else None
    return list(told.sentences) if told else []


@app.get("/v1/objects/{record_id}/relationships")
def relationships(known: Known, data: Data, lang: Lang = "en") -> LinksView:
    links = data.links(known.id)
    ids = dict.fromkeys([known.id, *(i for c in links for i in (c.subject, c.object))])
    return LinksView(records=[ref(i, lang, data) for i in ids], links=[view(c, lang, data) for c in links])


@app.get("/v1/graph")
def graph(data: Data, lang: Lang = "en") -> LinksView:
    links = [c for c in data.claims.values() if c.object]
    return LinksView(
        records=[ref(i, lang, data) for i in data.records], links=[view(c, lang, data) for c in links]
    )


@app.get("/v1/objects/{record_id}/models")
def models(known: Known, data: Data, lang: Lang = "en") -> list[ModelView]:
    """3D models of this object or of a copy of it. What a model really shows is always stated."""
    copies = {c.subject for c in data.claims.values() if c.property == "replica_of" and c.object == known.id}
    found = []
    for c in data.claims.values():
        if c.property == "represents" and (c.object in {known.id, *copies} or c.subject == known.id):
            cited = [data.sources[e.source] for e in c.evidence]
            source = next((s for s in cited if s.allows(Use.DISPLAY)), cited[0])
            found.append(ModelView(
                model=ref(c.subject, lang, data), depicts=ref(c.object, lang, data), note=c.text[lang],
                claims=[view(m, lang, data) for m in data.claims.values() if m.subject == c.subject],
                may_display=source.allows(Use.DISPLAY), attribution=source.attribution, licence=source.license,
            ))
    return found


def source_view(s) -> SourceView:
    return SourceView(
        id=s.id, title=s.title, institution=s.institution, url=str(s.url), attribution=s.attribution,
        licence=s.license, decision=s.decision, allowed_uses=sorted(s.allowed_uses), access=s.access,
        checked_on=s.checked_on.isoformat(),
    )


@app.get("/v1/sources")
def sources(data: Data) -> list[SourceView]:
    """Only sources that a public claim rests on."""
    used = dict.fromkeys(e.source for c in data.claims.values() for e in c.evidence)
    return [source_view(data.sources[s]) for s in used]


@app.get("/v1/sources/{source_id}")
def source(source_id: str, data: Data) -> SourceView:
    if not any(e.source == source_id for c in data.claims.values() for e in c.evidence):
        raise HTTPException(404, "No such source.")
    return source_view(data.sources[source_id])


@app.post("/v1/ask")
def ask(body: Question, request: Request, data: Data, flow: Workflow) -> AnswerView:
    a = flow.ask(body.question, body.answer_language, body.object_id)
    shown = lambda sentences: [view(data.claims[s.claim_id], a.language, data) for s in sentences]
    trace(
        request, outcome=a.outcome, language=a.language, properties=a.properties, records=a.records,
        claim_ids=[s.claim_id for s in a.statements], words_not_understood=len(a.unknown_words),
        data_version=data.version, rules_version=rules_version(), model=NAME if a.suggestions else None,
    )
    return AnswerView(
        outcome=a.outcome, language=a.language, message=a.message, properties=a.properties,
        records=[ref(r, a.language, data) for r in a.records], assumed_record=a.assumed_record,
        statements=shown(a.statements), disagreements=a.disagreements,
        choices=[ref(r, a.language, data) for r in a.choices], related=shown(a.related), suggestions=a.suggestions,
        trace_id=request.state.trace_id, data_version=data.version, rules_version=rules_version(),
    )
