"""BM25 keyword search, one index per language.

Runs in process for the pilot dataset. In the full deployment OpenSearch takes this role behind the
same `search` method.
"""

import math
from collections import Counter
from dataclasses import dataclass

from nilothea.evidence.models import LANGUAGES, Assertion, Language
from nilothea.retrieval.text import terms


@dataclass(frozen=True)
class LexicalHit:
    assertion_id: str
    score: float
    coverage: float  # share of the question's information found in this evidence, 0 to 1


class LexicalIndex:
    def __init__(self, assertions: list[Assertion], k1: float = 1.2, b: float = 0.75):
        self._k1, self._b = k1, b
        self._docs: dict[Language, dict[str, Counter]] = {
            lang: {a.id: Counter(terms(" ".join([a.text[lang], *a.asks[lang]]), lang)) for a in assertions}
            for lang in LANGUAGES
        }

    def _idf(self, term: str, docs: dict[str, Counter]) -> float:
        n = sum(term in d for d in docs.values())
        return math.log(1 + (len(docs) - n + 0.5) / (n + 0.5))

    def search(self, question: str, lang: Language) -> list[LexicalHit]:
        docs = self._docs[lang]
        # A word that appears in no evidence gets the highest weight, so it lowers coverage most.
        weights = {t: self._idf(t, docs) for t in terms(question, lang)}
        total = sum(weights.values())
        if not total:
            return []
        average = sum(d.total() for d in docs.values()) / len(docs)
        hits = []
        for doc_id, doc in docs.items():
            found = [t for t in weights if t in doc]
            if not found:
                continue
            length = self._k1 * (1 - self._b + self._b * doc.total() / average)
            score = sum(weights[t] * doc[t] * (self._k1 + 1) / (doc[t] + length) for t in found)
            hits.append(LexicalHit(doc_id, score, sum(weights[t] for t in found) / total))
        return sorted(hits, key=lambda h: (-h.score, h.assertion_id))
