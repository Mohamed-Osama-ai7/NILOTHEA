# Security controls

What exists, with its proof, and what does not. Threats are in `security_threat_model.md`. The frameworks named here are guides. NILOTHEA is **not certified** against any of them, and no outsider has tested it.

## In place

| Control | Proof |
|---|---|
| Unusable or non-public claims are removed before the answer engine sees them | `test_an_unusable_source_hides_every_claim_resting_on_it` |
| A restricted record gets the same reply as one that does not exist | `test_a_hidden_record_looks_like_a_missing_one` |
| Unreleased coordinates are hidden | `test_coordinates_stay_hidden_until_released` |
| Instructions inside a question change nothing | `test_instructions_in_a_question_change_nothing` |
| Shown sentences must match an approved claim about what was asked | `test_altered_invented_or_misplaced_sentences_fail_the_check` |
| Questions up to 500 characters, requests up to 4 KB, no extra fields | `test_bad_requests_get_one_shape_and_no_internals` |
| 30 questions a minute per address. Live on 25 December: 30 of 36 accepted, 6 refused | `test_too_many_questions_are_stopped` |
| Failures reveal no internals | `test_an_internal_failure_reveals_nothing` |
| Security headers, no access from other websites | `test_security_headers_are_always_there` |
| Log without question text or address | `test_the_log_never_holds_the_question_or_the_address` |
| No outside tracing | `test_the_engine_refuses_to_run_with_outside_tracing` |
| Files from outside are checked | `test_files_are_checked_before_use` |
| No keys in project files (simple pattern search) | `test_no_secret_in_project_files` |

Tests are in `tests/`. **For the demo:** mark a test record as restricted and show that search, relations and answers no longer mention it.

## Dependencies, checked 25 December 2026

| Check | Result |
|---|---|
| Known vulnerabilities (`pip-audit`, 59 pinned packages) | None found |
| Licences as declared by the installed packages | MIT, BSD, Apache and similar. `certifi` and `meteorjson` use MPL 2.0, which asks for changes to their own files to be shared; we change none |
| Component list | `AUDIT/supply_chain/2026-12-25_sbom.cdx.json`, and `2026-12-28_additions.md` for what came later |
| Code checks (`ruff`, including security rules) | One notice, a false alarm: a variable called `token` |

Repeat before every release. `nilothea` itself has no licence yet; the owner decides.

## The page

| Control | Label | Proof |
|---|---|---|
| Only the page's own scripts run (content policy with a one-time code) | TESTED | `web/test/page.test.mjs` |
| No fonts, images, scripts or statistics from other companies | TESTED | Same file |
| Questions are sent in the request body, never in an address | TESTED | Same file |
| The model file is served only while its licence allows it and its checksum matches | TESTED | `web/test/viewer.test.mjs` |
| Next.js usage reports switched off | IMPLEMENTED | `web/scripts/next.mjs` |
| Known faults in the page's packages | None on 28 December 2026 | `npm audit` |

## Missing

| Control | Label | Needed when |
|---|---|---|
| Sign-in, second factor, roles | PLANNED | Someone besides the owner edits data |
| Separate database accounts, encryption at rest, backup | PLANNED | The hosted database exists |
| HTTPS | PLANNED | The service goes online |
| Rate limit shared by several servers | PLANNED | Hosting. The page now passes each visitor's address to the engine, so visitors have separate limits. **The hosting proxy must overwrite `X-Forwarded-For`**, or a visitor could invent addresses and avoid the limit |
| Virus scan, isolated file opening | PLANNED | Other people upload files |
| Full secret scan of each change | PLANNED | A tool is chosen. A search by hand before the first commit found nothing |
| Alerts, on-call contact | PLANNED | The service goes online |
| Protection between institutions | PLANNED | A second institution joins |
| Outside security test | BLOCKED | Needs hosting, an independent tester and consent |

## Against known guides

| Guide | Used for |
|---|---|
| NIST CSF 2.0 | The headings below |
| OWASP ASVS 5.0.0 | Checklist before going online. Chapter by chapter comparison not done |
| OWASP Top 10 for LLM Applications 2026 | The table below. Read through a Cloud Security Alliance summary of 21 October 2026, not the original |
| NIST SP 800-61 Rev. 3, April 2025 | `incident_and_recovery.md` |
| NIST SP 800-218 (SSDF) | Version 1.1 is the final one we could confirm. 1.2 was still listed as a draft |

| CSF function | We have | Largest gap |
|---|---|---|
| Govern | Decisions, risk register, this list | One person holds every role |
| Identify | Source registry, component list, data classes | |
| Protect | Rights filter, limits | Sign-in, HTTPS |
| Detect | A log line per question | Nobody is alerted |
| Respond | Written steps | Never practised |
| Recover | Restoring from a copy, practised once locally | No copy outside this computer |

| LLM risk, 2026 | Now, without a model |
|---|---|
| 1 Prompt injection | Nothing to inject into. Tested |
| 2 Sensitive information disclosure | Only public claims are loaded |
| 3 Excessive agency | No tools |
| 4 Supply chain | Locked versions, vulnerability check |
| 5 Data and model poisoning | Files reviewed by a person; import refuses errors |
| 6 Unbounded consumption | Rate and size limits |
| 7 Misinformation | **Main risk.** A true sentence can still miss the question; see `../AUDIT/answer_engine_v2.md` |
| 8 Hidden context exposure | No prompt |
| 9 Vector and embedding weaknesses | Not used in answers |
| 10 Improper output handling | Fixed sentences only. The future page must still escape text |
