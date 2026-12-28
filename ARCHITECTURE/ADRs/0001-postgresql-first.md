# 1. PostgreSQL holds everything first

**Status:** proposed, 25 December 2026

**Context.** Proposal v1 named four databases. Directive v2.0 asks for PostgreSQL first and extra databases only when benchmarks justify them. The computer has about 2 to 3 GB free on each drive.

**Decision.** Use PostgreSQL with PostGIS, pgvector and full-text search for records, relations, places and search. Do not run Neo4j, Qdrant or OpenSearch. After approval, remove the unused Qdrant code and Neo4j statement generator.

**Why.** The pilot has 11 records. A path across four records was found with one ordinary query in the trial.

**Cost.** Built-in word handling misses Arabic plurals and irregular forms, so we need a list of term variants or search by meaning.

**Reconsider when** a measured need appears: relation queries too slow, search by meaning too slow, or full-text search clearly worse on the blind test than a dedicated engine.
