"""Meaning-based search in Qdrant. The embedding model is injected, so models can be compared."""

from collections.abc import Callable
from dataclasses import dataclass

from qdrant_client import QdrantClient, models

from nilothea.evidence.models import LANGUAGES, Assertion

Embed = Callable[[list[str]], list[list[float]]]


@dataclass(frozen=True)
class DenseHit:
    assertion_id: str
    similarity: float


class DenseIndex:
    COLLECTION = "evidence"

    def __init__(self, client: QdrantClient, embed: Embed, min_similarity: float):
        self._client, self._embed = client, embed
        self.min_similarity = min_similarity  # calibrate per model on the dev questions

    def rebuild(self, assertions: list[Assertion]) -> None:
        rows = [(a.id, lang, a.text[lang]) for a in assertions for lang in LANGUAGES]
        vectors = self._embed([text for *_, text in rows])
        if self._client.collection_exists(self.COLLECTION):
            self._client.delete_collection(self.COLLECTION)
        self._client.create_collection(
            self.COLLECTION,
            vectors_config=models.VectorParams(size=len(vectors[0]), distance=models.Distance.COSINE),
        )
        self._client.upsert(
            self.COLLECTION,
            points=[
                models.PointStruct(id=i, vector=v, payload={"assertion_id": aid, "lang": lang})
                for i, ((aid, lang, _), v) in enumerate(zip(rows, vectors, strict=True))
            ],
        )

    def search(self, question: str, limit: int = 10) -> list[DenseHit]:
        """Search every language, then keep the best-matching language version of each assertion."""
        groups = self._client.query_points_groups(
            self.COLLECTION, query=self._embed([question])[0], group_by="assertion_id", limit=limit, group_size=1
        ).groups
        return [DenseHit(str(g.id), g.hits[0].score) for g in groups]
