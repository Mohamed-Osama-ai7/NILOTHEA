"""Answer a question from claims, as a LangGraph workflow.

understand -> find_claims -> check -> finish
                      \\-> refuse <-/ -> suggest

The question is read first; only claims about that record and that property can become the answer. The
sentences are the claims' own wording, word for word. `check` runs last and compares every sentence with
the collection again. No language model takes part; story.py is separate and off by default.
"""

import os
from enum import StrEnum
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from nilothea.answers.meaning import MAIN, Embed, MeaningReader, exact, intents
from nilothea.answers.understanding import Reading, fits, understand
from nilothea.evidence.claims import PROPERTIES, Claim, Status
from nilothea.evidence.models import TRANSLATED, EntityType, Language, Strict
from nilothea.ingestion.collection import Collection, disagreements
from nilothea.onboarding.objects import ready_question, wording
from nilothea.registry.models import Use
from nilothea.retrieval.text import detect_language


class Outcome(StrEnum):
    ANSWERED = "answered"
    NEEDS_CHOICE = "needs_choice"  # the question fits several records
    NOT_ESTABLISHED = "not_established"  # we know the record, but no source we read says this
    DECLINED = "declined"  # not about this collection


MESSAGES: dict[Outcome, dict[Language, str]] = {
    Outcome.NEEDS_CHOICE: {
        "en": "Which one do you mean?", "ar": "أي قطعة تقصد؟", "de": "Welches Stück meinen Sie?",
    },
    Outcome.NOT_ESTABLISHED: {
        "en": "The sources we have read do not establish this.",
        "ar": "المصادر التي قرأناها لا تثبت إجابة عن هذا السؤال.",
        "de": "Die von uns gelesenen Quellen belegen das nicht.",
    },
    Outcome.DECLINED: {
        "en": "This is outside our collection, so we do not answer it.",
        "ar": "هذا السؤال خارج نطاق مجموعتنا، لذلك لا نجيب عنه.",
        "de": "Das liegt außerhalb unserer Sammlung, daher beantworten wir es nicht.",
    },
}
NOT_UNDERSTOOD: dict[Language, str] = {
    "en": "We did not understand part of the question, so we do not guess. Try asking it another way.",
    "ar": "لم نفهم جزءًا من السؤال، لذلك لا نخمّن. جرّب صياغة أخرى.",
    "de": "Einen Teil der Frage haben wir nicht verstanden, deshalb raten wir nicht. Bitte anders formulieren.",
}


class Sentence(Strict):
    claim_id: str
    text: str


class Answer(Strict):
    outcome: Outcome
    language: Language
    properties: tuple[str, ...] = ()
    records: tuple[str, ...] = ()
    assumed_record: bool = False  # the question said only "the statue" or "it"
    statements: tuple[Sentence, ...] = ()
    disagreements: tuple[dict, ...] = ()
    choices: tuple[str, ...] = ()
    related: tuple[Sentence, ...] = ()  # not the answer; must be shown apart
    message: str = ""
    unknown_words: tuple[str, ...] = ()
    suggestions: tuple[str, ...] = ()  # questions of ours that may be what the visitor meant


class State(TypedDict, total=False):
    question: str
    page_record: str | None
    answer_language: Language | None
    reading: Reading
    claims: list[Claim]
    sentences: tuple[Sentence, ...]
    problems: list[str]
    answer: Answer


# Questions whose answer lives under another property, depending on the record.
READS_AS = {
    "nature": ("nature", "replica_of", "represents"),
    "link": ("component_of", "same_monument_as", "same_as_necropolis_statue"),
}


SHARED_BY_PARTS = frozenset({
    "nature", "keeper", "date_made", "material", "made_by", "commissioned_by", "history", "ruler",
    "found_at", "found_on", "found_by", "found_how",
})


def citation_problems(
    sentences: tuple[Sentence, ...], data: Collection, lang: Language, allowed: frozenset[str]
) -> list[str]:
    problems = [] if sentences else ["empty answer"]
    for s in sentences:
        claim = data.claims.get(s.claim_id)
        if claim is None:
            problems.append(f"unknown claim {s.claim_id}")
        elif s.text != claim.text[lang]:
            problems.append(f"text differs from {s.claim_id}")
        elif not all(data.sources[e.source].allows(Use.CITE) for e in claim.evidence):
            problems.append(f"{s.claim_id} rests on a source that may not be cited")
        elif s.claim_id not in allowed:
            problems.append(f"{s.claim_id} is not about what was asked")
    return problems


def _whole(claims: list[Claim], limit: int) -> list[Claim]:
    """The first few claims. Sources that differ come together or not at all, so one side is never shown alone."""
    sides = {i: d["claim_ids"] for d in disagreements(claims) for i in d["claim_ids"]}
    kept: dict[str, None] = {}
    for c in claims:
        group = sides.get(c.id, [c.id])
        if c.id not in kept and (len(kept) + len(group) <= limit or not kept):
            kept.update(dict.fromkeys(group))
    return [c for c in claims if c.id in kept]


class AskWorkflow:
    def __init__(self, data: Collection, embed: Embed | None = None):
        # LangGraph brings LangSmith along. Switched on, it would send every visitor's question to that company.
        for name in ("LANGSMITH_TRACING", "LANGSMITH_TRACING_V2", "LANGCHAIN_TRACING", "LANGCHAIN_TRACING_V2"):
            if os.environ.get(name, "").lower() not in {"", "false", "0"}:
                raise RuntimeError(f"{name} is on: visitors' questions would leave this system")
        self._data = data
        texts = [t for r in data.records.values() for t in r.labels.values()]
        texts += [t for c in data.claims.values() for t in c.text.values()]
        self._meaning = MeaningReader(embed, texts) if embed else None
        graph = StateGraph(State)
        for name in ("understand", "find_claims", "check", "finish", "refuse", "suggest"):
            graph.add_node(name, getattr(self, f"_{name}"))
        graph.add_edge(START, "understand")
        graph.add_conditional_edges("understand", self._answerable, {True: "find_claims", False: "refuse"})
        graph.add_conditional_edges("find_claims", self._established, {True: "check", False: "refuse"})
        graph.add_conditional_edges("check", lambda s: not s["problems"], {True: "finish", False: "refuse"})
        graph.add_edge("finish", END)
        graph.add_edge("refuse", "suggest")
        graph.add_edge("suggest", END)
        self._graph = graph.compile()

    def ask(self, question: str, language: Language | None = None, page_record: str | None = None) -> Answer:
        page_record = page_record if page_record in self._data.records else None
        return self._graph.invoke(
            {"question": question, "answer_language": language, "page_record": page_record}
        )["answer"]

    def _understand(self, state: State) -> State:
        """One of our own questions means what we wrote it to mean. Everything else goes through the rules."""
        page, asked_in = state.get("page_record"), detect_language(state["question"])
        if ours := exact(state["question"]):
            here = ours.about == MAIN and page and (
                page in self._data.onboarded or any(self._data.find(page, p) for p in ours.asks if p in PROPERTIES)
            )
            reading = ours.reading(page if here else ours.about)
            asked_in = next((lang for lang, words in ours.words.items() if words == state["question"]), asked_in)
        elif page in self._data.onboarded and (ready := ready_question(state["question"])):
            prop, asked_in = ready
            reading = Reading((prop,), (page,), named=True)
        else:
            reading = understand(state["question"], asked_in, page, self._data.names, self._data.onboarded)
        return {"reading": reading, "answer_language": state.get("answer_language") or asked_in}

    def _suggest(self, state: State) -> State:
        a, reading = state["answer"], state["reading"]
        if a.outcome is Outcome.NEEDS_CHOICE or a.statements or not self._meaning:
            return {}
        near = self._meaning.matches(state["question"], state.get("page_record"))
        near = [m.intent for m in near if m.intent.asks != reading.properties or reading.unknown_words]
        page = state.get("page_record")
        if page in self._data.onboarded:  # our questions about the statue do not fit here; the ready ones do
            known = dict.fromkeys(p for i in near for p in i.asks if p in self._ready(page))
            words = tuple(wording()["questions"][p][a.language] for p in known)[:3]
        else:
            words = tuple(i.words[a.language] for i in near)[:3]
        if not words:
            return {}
        return {"answer": a.model_copy(update={
            "suggestions": words, "message": self._say("not_understood", a.language),
        })}

    def _say(self, what: str, lang: Language) -> str:
        if lang in TRANSLATED:
            return self._data.messages[lang][what]
        return NOT_UNDERSTOOD[lang] if what == "not_understood" else MESSAGES[Outcome(what)][lang]

    def questions(self, record: str, lang: Language) -> list[str]:
        """Our own questions about this record that the sources can answer."""
        if record in self._data.onboarded:
            return [wording()["questions"][p][lang] for p in self._ready(record)]
        known = lambda i: any(c.status is not Status.UNKNOWN for c in self._claims(i.reading(i.about)))
        return [i.words[lang] for i in intents() if i.about == record and known(i)]

    def _ready(self, record: str) -> list[str]:
        """Properties of an onboarded object that have a ready question and a claim to answer it."""
        return [p for p in wording()["questions"] if self._data.find(record, p)]

    def _type(self, record: str) -> EntityType | None:
        found = self._data.records.get(record)
        return found.type if found else None

    def _answerable(self, state: State) -> bool:
        r = state["reading"]
        return not (r.outside or r.unknown_words or not r.properties or len(r.subjects) != 1) and any(
            fits(p, self._type(r.subjects[0])) for p in r.properties if self._type(r.subjects[0])
        )

    def _claims(self, r: Reading) -> list[Claim]:
        subject = r.subjects[0]
        found: list[Claim] = []
        for prop in r.properties:
            if prop == "holdings":
                found += [c for c in self._data.claims.values() if c.property == "keeper" and c.object == subject]
            elif prop == "different_from":
                found += [c for c in self._data.claims.values() if c.property == prop]
            else:
                for p in READS_AS.get(prop, (prop,)):
                    found += self._data.find(subject, p)
                    if p == "same_monument_as":  # holds in both directions
                        found += [c for c in self._data.claims.values() if c.property == p and c.object == subject]
        if not found:  # a part without its own claim shares these facts with the whole, never its size
            for whole in [c.object for c in self._data.find(subject, "component_of") if c.status is Status.SUPPORTED]:
                for prop in SHARED_BY_PARTS.intersection(r.properties):
                    found += [c for p in READS_AS.get(prop, (prop,)) for c in self._data.find(whole, p)]
        if r.other:  # "does A belong to B?": an explicit yes or no about B comes alone
            found = [c for c in found if c.object == r.other] or found
        return found

    def _find_claims(self, state: State) -> State:
        claims, lang = self._claims(state["reading"]), state["answer_language"]
        return {"claims": claims, "sentences": tuple(Sentence(claim_id=c.id, text=c.text[lang]) for c in claims)}

    @staticmethod
    def _established(state: State) -> bool:
        return any(c.status is not Status.UNKNOWN for c in state["claims"])

    def _check(self, state: State) -> State:
        allowed = frozenset(c.id for c in self._claims(state["reading"]))
        return {"problems": citation_problems(state["sentences"], self._data, state["answer_language"], allowed)}

    def _finish(self, state: State) -> State:
        r = state["reading"]
        return {
            "answer": Answer(
                outcome=Outcome.ANSWERED, language=state["answer_language"], properties=r.properties,
                records=r.subjects, assumed_record=not r.named, statements=state["sentences"],
                disagreements=tuple(disagreements(state["claims"])),
            )
        }

    def _refuse(self, state: State) -> State:
        r, lang = state["reading"], state["answer_language"]
        # The rules know Arabic, English and German. A sentence in another language is not "outside": we could not read it.
        unread = lang in TRANSLATED and bool(r.unknown_words)
        kinds = {self._type(s) for s in r.subjects}
        misplaced = r.properties and not any(fits(p, k) for p in r.properties for k in kinds if k)
        if not unread and r.outside or (misplaced and kinds & {EntityType.INSTITUTION, EntityType.PLACE}):
            outcome = Outcome.DECLINED
        elif len(r.subjects) > 1 and r.properties and not r.unknown_words:
            outcome = Outcome.NEEDS_CHOICE
        else:
            outcome = Outcome.NOT_ESTABLISHED

        statements: tuple[Sentence, ...] = ()
        related: list[Claim] = []
        if outcome is Outcome.NOT_ESTABLISHED and not r.unknown_words and r.properties:
            statements = state.get("sentences", ())  # "the reports we read name no finder", with its sources
            nearby = [n for p in r.properties if p in PROPERTIES for n in PROPERTIES[p].nearby]
            related = [c for n in dict.fromkeys(nearby) for c in self._data.find(r.subjects[0], n)]
            related = _whole([c for c in related if c.status is not Status.UNKNOWN], 3)
        return {
            "answer": Answer(
                outcome=outcome, language=lang, properties=r.properties, records=r.subjects,
                assumed_record=bool(r.subjects) and not r.named, statements=statements,
                choices=r.subjects if outcome is Outcome.NEEDS_CHOICE else (),
                related=tuple(Sentence(claim_id=c.id, text=c.text[lang]) for c in related),
                disagreements=tuple(disagreements([self._data.claims[s.claim_id] for s in statements] + related)),
                message=self._say("not_understood" if r.unknown_words else outcome.value, lang),
                unknown_words=r.unknown_words,
            )
        }
