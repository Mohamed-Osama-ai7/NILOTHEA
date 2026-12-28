# 12. A release file and a gate, no model registry

**Status:** proposed, 28 December 2026

**Context.** Quality depends on data, rules and code. There is no trained model.

**Decision.** Each candidate gets a file with checksums and evaluation results. Wrong answers block it, and so do fewer right answers on the same questions. Only a named person approves.

**Alternatives.** An MLflow registry would keep models we do not have.

**Cost.** The gate uses questions by one author, so passing it does not prove quality.

**Reconsider when** a trained or downloaded model is used.
