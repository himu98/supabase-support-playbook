# Supabase support playbook

A working kit for a support queue on a Postgres platform. It covers both sides
of a Support Associate team: the associate who answers 20+ tickets a day, and
the manager who coaches them towards Support Engineer.

Personal project to practise the work. Not affiliated with Supabase. The
saved replies are based on Supabase's public docs, linked in each file.

## What's inside

| Part | For | What it does |
|---|---|---|
| `supportkit triage` | Associate | Sorts incoming tickets by category, queue and priority, lists what's missing (project ref, org slug, error text) and writes a draft reply per ticket |
| `replies/` | Associate | 8 saved replies for MFA lockouts, paused projects, the free project limit, usage restrictions and the spend cap, billing, project transfers, members and roles, and technical handovers. Each starts with "check before sending" |
| `sql/` | Associate on the way to Engineer | Postgres triage queries: connections, long-running queries, locks, slow queries, table sizes, index health. Tested on Postgres 16 |
| `supportkit metrics` | Manager | Per-agent first reply times, missed targets, CSAT and technical share, plus backlog age, from a ticket history export |
| `docs/` | Both | Triage guide, learning path from Associate to Engineer, 1:1 template, ticket QA rubric |

## Try it (Windows, macOS or Linux)

Python 3.10 or newer, nothing to install.

```
git clone https://github.com/himu98/supabase-support-playbook.git
cd supabase-support-playbook
python -m supportkit triage data/incoming_tickets.csv
python -m supportkit metrics data/ticket_history.csv --end 2026-12-15
python -m unittest discover -s tests -t .
```

Triage output for the 18 sample tickets (shortened):

```
P1  Engineering technical_database   T1007  Too many connections error
P1  Engineering technical_database   T1016  URGENT deleted table
P2  Associate   restrictions_quota   T1003  Restricted after egress spike  ask: project ref
P3  Associate   account_access       T1001  Lost my authenticator app
...
```

Drafts land in `out/drafts/`. The weekly queue report:

```
| Agent | Tickets/day | Median first reply (h) | P90 first reply (h) | Breaches | CSAT | Technical share |
| Amara | 19.4 | 1.4 | 4.3 | 3  | 4.42 (36) | 24% |
| Bilal | 17.1 | 2.4 | 6.9 | 2  | 4.34 (35) | 9%  |
| Chen  | 20.9 | 0.9 | 2.8 | 2  | 4.5 (28)  | 39% |
| Dana  | 11.4 | 5.7 | 23.2 | 15 | 3.91 (22) | 2%  |
```

Dana is a new starter in the invented data. `docs/ONE_ON_ONE_TEMPLATE.md`
shows how I'd open that conversation: questions first, because slow replies
from someone stuck on hard tickets need a different fix from slow replies
from someone unsure when to ask for help.

Tickets per day counts weekends, when volume is lower, so a weekday is
higher than the weekly average shown.

## The SQL, on a practice database

```
psql -h localhost -U postgres -f sql/seed_practice_db.sql
psql -h localhost -U postgres -f sql/04_slow_queries.sql
```

The seed builds a table with a missing index and an unused one, so
`06_index_health.sql` and `04_slow_queries.sql` have something to find.
Run the queries on a throwaway database, never on a customer's project.
`04_slow_queries.sql` needs the `pg_stat_statements` extension.

## How triage decides

Rules in one table (`supportkit/classify.py`), not a model, so every decision
shows the words that caused it and a change to the rules is a reviewed pull
request with tests. The tricky cases it handles:

- "Can't log in" to the dashboard (our side, account access) versus "my users
  can't sign in" (their app, Auth, an engineering ticket).
- "Urgent" on a paid plan in production is P1. The same words on the Free Plan are P2.
- Invites and role questions get a different reply from project transfers,
  because transfers have a list of blockers the customer should check first.

An agent still reads every ticket and writes the first line of every reply.

## Tests

14 tests: every sample ticket lands in its expected category, priority by
plan, project refs found or asked for, every suggested reply exists, metrics
match hand counts, and bad CSVs give clear errors. CI also runs every SQL file
against Postgres 16.

## Author

Shakib Hasan Himu · [LinkedIn](https://linkedin.com/in/shakib-hasan-himu) · [GitHub](https://github.com/himu98)
