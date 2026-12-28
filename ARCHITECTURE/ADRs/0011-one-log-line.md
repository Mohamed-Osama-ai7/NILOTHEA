# 11. One log line per question, no tracing platform

**Status:** proposed, 28 December 2026

**Context.** No language model runs. Langfuse and MLflow follow models, prompts and cost.

**Decision.** Write one line per question: outcome, claim ids, versions, time. Never the question or the address. Refuse to start if LangSmith tracing is switched on.

**Alternatives.** Langfuse needs several services when self-hosted. MLflow is lighter, but has nothing to follow yet.

**Cost.** We cannot see which questions visitors ask, only how many failed. Better coverage must come from testers who agree to share theirs.

**Reconsider when** a language model is added. Then choose one tool. Details: `../ai_operations.md`.
