"""Evidence-only answers as a LangGraph workflow.

understand -> retrieve -> compose -> check_citations -> answer
                    \\-> decline <-/

`compose` returns curated evidence text word for word. A language model can replace that step later;
`check_citations` stays in place and refuses any sentence that its cited evidence does not contain.
"""

from enum import StrEnum
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from nilothea.evidence.models import Language, Relation, Status, Strict
from nilothea.ingestion.loader import Dataset
from nilothea.registry.models import Use
from nilothea.retrieval.hybrid import Candidate, HybridRetriever
from nilothea.retrieval.text import detect_language


class Outcome(StrEnum):
    ANSWERED = "answered"
    KNOWN_UNKNOWN = "known_unknown"  # sources were read and do not settle the question
    DECLINED = "declined"


DECLINED_TEXT: dict[Language, str] = {
    "en": "The sources we have do not answer this question.",
    "ar": "المصادر المتاحة لدينا لا تجيب عن هذا السؤال.",
    "de": "Unsere Quellen beantworten diese Frage nicht.",
}


class Sentence(Strict):
    text: str
    assertion_id: str


class Answer(Strict):
    outcome: Outcome
    language: Language
    sentences: list[Sentence] = []
    message: str = ""
    connections: list[Relation] = []
    see_also: list[str] = []


class State(TypedDict, total=False):
    question: str
    answer_language: Language | None
    question_language: Language
    candidates: list[Candidate]
    sentences: list[Sentence]
    valid: bool
    answer: Answer


def citation_problems(sentences: list[Sentence], data: Dataset, lang: Language) -> list[str]:
    problems = [] if sentences else ["empty answer"]
    for s in sentences:
        evidence = data.assertions.get(s.assertion_id)
        if evidence is None:
            problems.append(f"unknown evidence {s.assertion_id}")
        elif s.text != evidence.text[lang]:
            problems.append(f"text differs from {s.assertion_id}")
        elif not all(data.sources[c.source].allows(Use.CITE) for c in evidence.citations):
            problems.append(f"{s.assertion_id} cites a source that may not be cited")
    return problems


class AnswerWorkflow:
    def __init__(self, data: Dataset, retriever: HybridRetriever):
        self._data, self._retriever = data, retriever
        graph = StateGraph(State)
        graph.add_node("understand", self._understand)
        graph.add_node("retrieve", self._retrieve)
        graph.add_node("compose", self._compose)
        graph.add_node("check_citations", self._check)
        graph.add_node("finish", self._finish)
        graph.add_node("decline", self._decline)
        graph.add_edge(START, "understand")
        graph.add_edge("understand", "retrieve")
        graph.add_conditional_edges("retrieve", self._has_support, {True: "compose", False: "decline"})
        graph.add_edge("compose", "check_citations")
        graph.add_conditional_edges("check_citations", lambda s: s["valid"], {True: "finish", False: "decline"})
        graph.add_edge("finish", END)
        graph.add_edge("decline", END)
        self._graph = graph.compile()

    def ask(self, question: str, language: Language | None = None) -> Answer:
        return self._graph.invoke({"question": question, "answer_language": language})["answer"]

    def _understand(self, state: State) -> State:
        asked_in = detect_language(state["question"])
        return {"question_language": asked_in, "answer_language": state.get("answer_language") or asked_in}

    def _retrieve(self, state: State) -> State:
        return {"candidates": self._retriever.search(state["question"], state["question_language"])}

    @staticmethod
    def _has_support(state: State) -> bool:
        return any(c.supported for c in state["candidates"])

    def _compose(self, state: State) -> State:
        best = next(c for c in state["candidates"] if c.supported)
        text = self._data.assertions[best.assertion_id].text[state["answer_language"]]
        return {"sentences": [Sentence(text=text, assertion_id=best.assertion_id)]}

    def _check(self, state: State) -> State:
        return {"valid": not citation_problems(state["sentences"], self._data, state["answer_language"])}

    def _finish(self, state: State) -> State:
        used = {s.assertion_id for s in state["sentences"]}
        evidence = [self._data.assertions[i] for i in used]
        about = {ref for a in evidence for ref in a.about}
        unknown = all(a.status is Status.UNKNOWN for a in evidence)
        return {
            "answer": Answer(
                outcome=Outcome.KNOWN_UNKNOWN if unknown else Outcome.ANSWERED,
                language=state["answer_language"],
                sentences=state["sentences"],
                connections=[r for r in self._data.relations if {r.subject, r.object} & about],
                see_also=[c.assertion_id for c in state["candidates"] if c.supported and c.assertion_id not in used],
            )
        }

    def _decline(self, state: State) -> State:
        lang = state["answer_language"]
        return {"answer": Answer(outcome=Outcome.DECLINED, language=lang, message=DECLINED_TEXT[lang])}
