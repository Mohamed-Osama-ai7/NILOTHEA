# 3. Hosted PostgreSQL on Neon's free plan

**Status:** proposed, 25 December 2026. The owner must create the account.

**Options, read from the providers' pages on 25 December 2026**

| Option | For | Against |
|---|---|---|
| **Neon Free** | 1 GB per project, no card, PostGIS and pgvector, Frankfurt | Sleeps after 5 minutes idle; 5 GB transfer a month |
| Supabase Free | 500 MB, both extensions | Paused after one week without use |
| Render Free PostgreSQL | Simple | Expires after 30 days, before the event |
| PostgreSQL on this computer | Works offline | Needs an install and disk space; pgvector is harder to add on Windows |

**Decision.** Neon Free, Frankfurt region, PostgreSQL 18. Only public pilot records go there: no visitor data, no unpublished sites.

**Why.** It needs no install, survives until February, and nothing ties us to it: the database is rebuilt from files.

**Cost.** Needs internet. The first request after a pause is slower. The free limits can change.

**Demo safety.** Wake the database before presenting, and carry a saved copy of the pilot answers that works offline.

Sources: [Neon plans](https://neon.com/docs/introduction/plans), [Neon extensions](https://neon.com/docs/extensions/pg-extensions), [Neon regions](https://neon.com/docs/introduction/regions), [Supabase pricing](https://supabase.com/pricing), [Render free services](https://render.com/docs/free).
