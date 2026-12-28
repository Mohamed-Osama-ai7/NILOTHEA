# 13. Data files are the source of truth for now

**Status:** proposed, 28 December 2026

**Context.** ADR 1 chooses PostgreSQL, but no account or budget is approved. The pilot has 16 records.

**Decision.** Keep YAML files, checked as a whole at import. Move to PostgreSQL once the owner approves the account and a restore has been tried.

**Alternatives.** A local database needs an installation the owner has not approved.

**Cost.** One editor at a time, no search by meaning or map, no separate accounts.

**Reconsider when** a second person edits data, or a second collection arrives.
