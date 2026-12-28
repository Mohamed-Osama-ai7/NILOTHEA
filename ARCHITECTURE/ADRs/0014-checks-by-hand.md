# 14. Checks are run by hand until version control exists

**Status:** ended 28 December 2026. The project is on GitHub, and `.github/workflows/check.yml` runs the tests, `ruff`, `pip-audit` and `npm audit` on every push

**Context.** Automatic checks need a repository, which is not approved.

**Decision.** Before each candidate, run the tests, `ruff` and `pip-audit`, and record date and result.

**Alternatives.** A scheduled local script would hide failures more easily than it would catch them.

**Cost.** Someone can forget. Only the evaluation is enforced by the release gate.

**Reconsider when** version control is approved. Then run all three on each change.
