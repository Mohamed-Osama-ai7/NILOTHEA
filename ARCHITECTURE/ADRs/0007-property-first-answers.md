# 7. Decide what is asked before searching

**Status:** proposed, 25 December 2026

**Context.** In the audit, 7 of 26 new questions got a true statement that did not answer them. Tracing them showed five different faults. Some confused who and where. One joined "king" and "Chicago" from two records, and would pass a check of the answer type.

**Decision.** Identify **both** the record and the property first, then read claims that match both. Free search only offers related information. Keep LangGraph for the steps, as it already runs them. Use no language model in the first slice.

**Why.** An unanswered question becomes a clear "not established" instead of a wrong answer. Results can be repeated and tested.

**Cost.** Hand-written rules in three languages will miss unusual phrasing. Coverage may fall at first; report it openly.

**Reconsider when** the blind test shows many missed questions. A small language model could then suggest the property, while the claims still come only from the database.
