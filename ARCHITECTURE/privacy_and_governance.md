# Privacy, governance and readiness for institutions

This is not legal advice. Points marked **lawyer** need one before the service goes online.

## Data classes

| Class | Example | Where it may go |
|---|---|---|
| `public` | Claims from sources we may cite | Everywhere |
| `internal` | Unreviewed records | The team |
| `confidential` | Interview notes, a museum's unpublished files | Named people. Never to an outside model |
| `restricted` | Exact place of a vulnerable site, material under a ban | Named people, by the owner's decision |

Sources and records carry a class in the data files. Everything except `public` is withheld at import (TESTED). A new source or record counts as public unless marked otherwise, so **the class must be checked when it is added**; citation rights still have to be granted explicitly. Whoever can read this folder can read withheld records, so confidential material does not belong in it yet.

## Personal data

| Data | Kept? |
|---|---|
| Question text | No |
| Network address | Only in memory, for the limit |
| Accounts, cookies, location | None |
| Trace: language, property, claim ids, time | Yes, in the program's log. **Automatic deletion after 30 days is planned, not built** |
| Reviewer and approver names | Only with their agreement |
| Interview notes | Outside this folder, without names where possible, deleted after the hackathon |

## Egyptian law

Law 151 of 2020 and its Executive Regulations (Decree 816 of 2025, issued 1 November 2025) have been fully enforceable since 1 November 2026, according to the law firms [A&O Shearman](https://www.aoshearman.com/en/insights/ao-shearman-on-data/egypt-personal-data-protection-law-grace-period-ends-and-full-compliance-is-required) and [Clyde & Co](https://www.clydeco.com/en/insights/2026/01/egypt-regulatory-update-on-data-privacy). We have not read the official Arabic text. They report:

- Controllers and processors need a licence or permit from the Personal Data Protection Centre. Smaller databases benefit from fee exemptions.
- Sending personal data abroad needs its own licence or permit, among other conditions.
- According to proposal v5.0, which cites the ministry, a registered data protection officer may also be needed. We have not opened that document.
- A breach is reported within 72 hours, and to the people affected within three working days.

**What this means for us:** collect no personal data, which is how the service works today. Hosting abroad, visitor accounts, stored questions and recorded interviews would each change that.

**Lawyer:** does a network address held briefly in memory or in a foreign host's own log count? Do student interviews need a permit? Who is the controller, the owner or the university?

## Who decides

| Role | Decides | Now |
|---|---|---|
| Product owner | Scope, releases, spending | Mohamed Osama |
| Subject expert | Whether a claim is right | **Nobody yet** |
| Language reviewers, Arabic and German | Whether wording is right | **Nobody yet** |
| Rights | Whether something may be shown | Mohamed Osama, from the registry |
| Question authors and checker | The hidden test | **Nobody yet** |
| Security and privacy contact | Incidents, removal requests | **Not named** |

A program or model may prepare. It never approves a claim, a right, a link between objects or a release. All 67 claims are still `DRAFT`.

Someone who asks for a correction or removal should get an answer from a named person. Until it is settled, set the source to `quarantined`, which hides everything resting on it.

## What an institution would ask

| Question | Honest answer today |
|---|---|
| Can we see where each statement comes from? | Yes |
| Can we keep some records private? | Hidden from the public, yes. Separate accounts, no |
| Can we take our data out? | Yes, as text files. No standard museum format yet |
| Who approves changes? | A person, by name. No sign-in behind it yet |
| Is it certified or independently tested? | No |
| Is there a contract, support or guaranteed uptime? | No |
| Which museums work with you? | None. We use their published material |

**Ready for a demonstration, not for an institution's private data.** Before that: sign-in and roles, hosting with backup, an outside security test, legal advice and a written agreement.
