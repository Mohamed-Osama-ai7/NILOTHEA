# When something goes wrong

Based on NIST SP 800-61 Rev. 3. The service is not online, so these steps have not been used. The owner is the only contact for now.

## First hour

1. **Stop the harm.** Wrong or disputed content: set the source to `quarantined` in `data/sources.yaml` and restart. Leak or intrusion: take the service offline.
2. **Keep the evidence.** Copy the log and the current data and release files before changing anything.
3. **Write down** what happened, when, who noticed, and which release was running.
4. **Tell the owner.**

| Case | What to do next |
|---|---|
| Wrong answer | Add the question to the evaluation file, repair the cause, run the gate |
| Material shown without permission | Hide it, correct the registry, answer the rights holder |
| Exact place of a vulnerable site shown | Hide it, tell the responsible authority; the owner decides |
| Key or password leaked | Cancel it at the provider, make a new one, look for misuse |
| Personal data leaked | Get legal help at once: law firms report a 72-hour limit in Egypt |
| Dependency with a vulnerability | Update, test, new release record |
| Too much traffic | Lower the limit or go offline; show the saved demo |

Afterwards, write half a page: cause, effect, and which test now catches it.

## Recovery

| | Goal, not promised | Today |
|---|---|---|
| Time until it works again | 4 hours | See the rehearsal |
| Work lost at most | 1 day | Everything since the last manual copy |

**Rehearsal:** on 25 December 2026, 88 files were restored from a copy into another folder. All matched, and all 324 tests passed. It took 12 seconds, using the Python packages already on this computer. A new computer, or a database, has not been tried.

The zip copies are on the same disk as the project. A private GitHub repository holds everything except the proposal PDFs, the saved pages, the zip copies, the 30 MB download and the meaning model. The last two can be downloaded again; **the owner should keep the others in a second place.**
