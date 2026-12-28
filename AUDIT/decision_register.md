# Decision register

28 December 2026. Only Mohamed Osama can change a state to "approved".

## Waiting for the owner

| Decision | State | What is ready |
|---|---|---|
| Second member and registration, **by 31 December** | Owner's action | `NILOTHEA_Registration_Form_Answers.md`, `NILOTHEA_Idea_File_v3.docx` |
| Neon and PostgreSQL | Not approved | `schema_draft.sql`. Files stay the source of truth |
| Two authors, a checker and a keeper for the hidden test | Needs people | `RESEARCH/blind_benchmark_spec.md`, template, and a program that runs it without showing the questions |
| Egyptologist and language reviewers | Needs people | `RESEARCH/claims_for_review.csv`: 67 claims with empty columns |
| Lawyer | Needs a person | Questions in `ARCHITECTURE/privacy_and_governance.md` |
| Putting the page itself online | Not approved | |
| Ten earlier and four new design decisions | Proposed | `ARCHITECTURE/ADRs/` |

## Closed

| Question | Answer |
|---|---|
| May the project go to GitHub? | **Yes**, Mohamed Osama, 28 December 2026. It started private. He asked for it to be public the same night. This does not cover putting the page online |
| May a language model be prepared? | **Yes, switched off**, Mohamed Osama, 28 December 2026. It needs the owner's own key |
| May the meaning model be downloaded? | **Yes, if it helps**, Mohamed Osama, 28 December 2026. It suggests and never answers: `meaning_reader.md` |
| May the El Messiri font be installed? | **Yes**, Mohamed Osama, 28 December 2026 |
| May the 3D packages be installed? | **Yes**, Mohamed Osama, 28 December 2026. They took 51 MB instead of about 160, because Drei was left out. The figure includes tools that prepare the model |
| May Next.js be installed? | **Yes**, Mohamed Osama, 28 December 2026. Installed without the 3D packages: 397 MB, plus about 32 MB of build files |
| May we use the 3D model of the Swansea cast? | **Yes, with credit.** v5.0 lists this as blocked, but it was settled on 25 December: the model's own page says CC Attribution, and its public record links to CC BY 4.0. Proof in `RESEARCH/evidence/sketchfab_w302/`. Check again on the day of download |
| Where are the 78 missing results? | Rightly refused; see `evaluation_reconciliation_235.md` |

## Next.js: size

Added up from the package registry on 28 December 2026, for 64-bit Windows.

| Choice | Packages | Unpacked |
|---|---|---|
| Next.js, React, TypeScript | 31 | 403 MB |
| The same with Three.js, React Three Fiber and Drei | 92 | 561 MB |

- Five small packages publish no size and are not counted.
- **Not measured:** the download cache on C: and the build files on D:. Allow a few hundred MB more.
- Free after installing everything: D: 1.3 GB, C: 2.5 GB.
- Licences are mostly MIT and Apache 2.0. The image library `sharp` includes a part under LGPL 3.0.

## Version control: the plan

1. `git init` in this folder. Nothing is deleted or uploaded.
2. Look through the first list of files together. `.gitignore` already leaves out `.env` and the program folder.
3. Leave out the proposal PDFs, which are marked confidential, the saved Sketchfab pages, which we may not publish, and the zip copies.
4. First commit, on this computer only.
5. **Separate yes:** a private GitHub repository, or an encrypted copy on an external drive. An external drive keeps everything off other companies' servers.
6. Restore from that copy once, to prove that it works.
