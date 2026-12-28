"""Project the evidence dataset into Neo4j statements.

PostgreSQL holds the record of truth; the graph is rebuilt from it. Every edge keeps the id and
status of the assertion behind it, so a path in the graph can always be traced to its sources.
"""

from nilothea.evidence.models import CIDOC_CLASS
from nilothea.ingestion.loader import Dataset

Statement = tuple[str, dict]


def to_cypher(data: Dataset) -> list[Statement]:
    statements: list[Statement] = [
        ("CREATE CONSTRAINT entity_id IF NOT EXISTS FOR (e:Entity) REQUIRE e.id IS UNIQUE", {})
    ]
    for e in data.entities.values():
        labels = {f"label_{lang}": text for lang, text in e.labels.items()}
        ids = {f"id_{scheme}": value for scheme, value in e.identifiers.items()}
        # Class and relation names come from our own enums, never from input text.
        statements.append(
            (
                f"MERGE (e:Entity {{id: $id}}) SET e:`{CIDOC_CLASS[e.type]}`, e += $props",
                {"id": e.id, "props": {**labels, **ids, "latitude": e.latitude, "longitude": e.longitude}},
            )
        )
    for r in data.relations:
        statements.append(
            (
                (
                    "MATCH (s:Entity {id: $subject}), (o:Entity {id: $object}) "
                    f"MERGE (s)-[r:`{r.predicate}`]->(o) SET r.assertion = $assertion, r.status = $status"
                ),
                {
                    "subject": r.subject,
                    "object": r.object,
                    "assertion": r.assertion,
                    "status": data.assertions[r.assertion].status.value,
                },
            )
        )
    return statements
