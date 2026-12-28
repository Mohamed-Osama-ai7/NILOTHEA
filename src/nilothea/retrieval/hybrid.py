"""Fuse keyword and meaning-based results, and decide whether the evidence is strong enough."""

from dataclasses import dataclass

from nilothea.evidence.models import Language
from nilothea.retrieval.dense import DenseIndex
from nilothea.retrieval.lexical import LexicalIndex

RRF_K = 60


@dataclass(frozen=True)
class Candidate:
    assertion_id: str
    score: float
    supported: bool  # strong enough to answer from


class HybridRetriever:
    def __init__(self, lexical: LexicalIndex, dense: DenseIndex | None = None, min_coverage: float = 0.5):
        self._lexical, self._dense, self._min_coverage = lexical, dense, min_coverage

    @property
    def mode(self) -> str:
        return "hybrid" if self._dense else "keyword"

    def search(self, question: str, lang: Language, limit: int = 5) -> list[Candidate]:
        scores: dict[str, float] = {}
        supported: set[str] = set()
        for rank, hit in enumerate(self._lexical.search(question, lang), start=1):
            scores[hit.assertion_id] = 1 / (RRF_K + rank)
            if hit.coverage >= self._min_coverage:
                supported.add(hit.assertion_id)
        if self._dense:
            for rank, near in enumerate(self._dense.search(question), start=1):
                scores[near.assertion_id] = scores.get(near.assertion_id, 0) + 1 / (RRF_K + rank)
                if near.similarity >= self._dense.min_similarity:
                    supported.add(near.assertion_id)
        ranked = sorted(scores, key=lambda i: (-scores[i], i))[:limit]
        return [Candidate(i, scores[i], i in supported) for i in ranked]
