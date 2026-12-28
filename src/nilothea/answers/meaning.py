"""Offer our own questions that are closest in meaning, when the rules did not understand a visitor.

It never answers. Measured alone on 235 questions it was wrong 26 times at its strictest setting, so it only
suggests, and the visitor chooses (AUDIT/meaning_reader.md). Three things keep a suggestion back: a name we do
not know, a record that does not match, and a nearest example that is a question we must not answer.
"""

import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml
from qdrant_client import QdrantClient, models

from nilothea.answers.understanding import Reading
from nilothea.evidence.models import Language
from nilothea.retrieval.text import normalize

INTENTS_FILE = Path(__file__).resolve().parents[3] / "data" / "intents.yaml"
MAIN = "ent_je46341"  # "the statue" in our own questions
Embed = Callable[[list[str]], list[list[float]]]

# Set on the Arabic, English and German questions only, before the first run on French, Italian and Spanish.
SUGGEST_FROM = 0.84
MARGIN = 0.004  # by how much one of our questions must beat the nearest one we must not answer

_NAMES = {
    "chicago": r"chicago|شيكاغو|e ?10589",
    "cast": r"swansea|سوانزي|w302|moulage|platre|calco|gesso|vaciado|yeso|\bcast\b|plaster|abguss|gips|قالب|جبس|جص",
    "model": r"\b3 ?-?d\b|modele|modello|modelo|\bmodel|modell|ثلاثي|موديل|نموذج",
    "torso": r"sans tete|senza testa|sin cabeza|headless|kopflos|بلا راس|بدون راس|4/6/19/1",
}


@dataclass(frozen=True)
class Intent:
    about: str
    asks: tuple[str, ...]
    names: frozenset[str]
    other: str | None
    words: dict[Language, str]
    also: tuple[str, ...] = ()  # other common ways to ask it; read like the question itself, never shown

    def reading(self, subject: str) -> Reading:
        return Reading(self.asks, (subject,), named=bool(self.names) or subject == "ent_djedhor", other=self.other)


@dataclass(frozen=True)
class Match:
    intent: Intent
    similarity: float


def _plain(text: str) -> str:
    text = unicodedata.normalize("NFD", normalize(text))
    return " ".join(re.findall(r"[\w/]+", "".join(c for c in text if not unicodedata.combining(c))))


@lru_cache
def _file() -> dict:
    return yaml.safe_load(INTENTS_FILE.read_text(encoding="utf-8"))


@lru_cache
def intents() -> tuple[Intent, ...]:
    extra = {"about", "asks", "names", "other", "also"}
    return tuple(
        Intent(i["about"], tuple(i["asks"]), frozenset(i.get("names", ())), i.get("other"),
               {k: v for k, v in i.items() if k not in extra}, tuple(i.get("also", ())))
        for i in _file()["intents"]
    )


@lru_cache
def _exact() -> dict[str, Intent]:
    return {_plain(words): i for i in intents() for words in (*i.words.values(), *i.also)}


def exact(question: str) -> Intent | None:
    """One of our own questions, word for word. Needs no model."""
    return _exact().get(_plain(question))


def _named(question: str) -> frozenset[str]:
    text = _plain(question)
    return frozenset(name for name, pattern in _NAMES.items() if re.search(pattern, text))


def _unknown_name(question: str, known: set[str]) -> bool:
    """A capital letter inside a sentence, or a number, that none of our texts contains."""
    words = re.findall(r"[^\W_]+", question)
    return any(
        _plain(w) not in known for n, w in enumerate(words)
        if any(ch.isdigit() for ch in w) or (n and w[0].isupper() and len(w) > 2)
    )


class MeaningReader:
    COLLECTION = "intents"

    def __init__(self, embed: Embed, texts: list[str]):
        self._embed = embed
        self._known = {w for t in texts for w in _plain(t).split()} | {w for i in intents() for t in (*i.words.values(), *i.also) for w in _plain(t).split()}
        rows = [(n, text) for n, i in enumerate(intents()) for text in (*i.words.values(), *i.also)]
        rows += [(-1, text) for o in _file()["outside"] for text in o.values()]
        vectors = embed([text for _, text in rows])
        self._client = QdrantClient(":memory:")  # a few hundred vectors, rebuilt at start; nothing to keep in step
        self._client.create_collection(
            self.COLLECTION,
            vectors_config=models.VectorParams(size=len(vectors[0]), distance=models.Distance.COSINE),
        )
        self._client.upsert(self.COLLECTION, [
            models.PointStruct(id=k, vector=v, payload={"intent": n})
            for k, ((n, _), v) in enumerate(zip(rows, vectors, strict=True))
        ])

    def matches(self, question: str, page_record: str | None = None) -> list[Match]:
        """Our questions closest in meaning, best first. Empty when the nearest is one we must not answer."""
        if _unknown_name(question, self._known):
            return []
        hits = self._client.query_points(self.COLLECTION, query=self._embed([question])[0], limit=400).points
        best: dict[int, float] = {}
        for h in hits:
            best.setdefault(h.payload["intent"], h.score)
        refuse = best.pop(-1, 0.0)
        named = _named(question)
        found = []
        for n, score in best.items():
            intent = intents()[n]
            if intent.names != named and not (not named and intent.about == page_record):
                continue
            if score < max(SUGGEST_FROM, refuse + MARGIN):
                break
            if not any(m.intent.asks == intent.asks for m in found):
                found.append(Match(intent, score))
        return found
