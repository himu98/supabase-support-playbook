# From Support Associate to Support Engineer

A learning path the associate owns, with checkpoints a manager can see. It
runs alongside a full queue, so each step is small enough to do in a few hours
a week.

## Stage 1: the non-technical queue (months 1 to 2)

Goal: handle billing, account access, limits and organization tickets alone.

- Know every saved reply in `replies/` and the docs page behind it.
- Learn the plan limits well enough to explain the grace period without looking it up.
- Shadow two technical tickets a week. Write down the first question the engineer asked.

**Checkpoint:** 20+ tickets a day, first reply within target, a QA score of 4 or more (see `TICKET_QA_RUBRIC.md`).

## Stage 2: first-line technical triage (months 3 to 4)

Goal: collect everything an engineer needs before handing over.

- Set up a local Postgres and run every query in `sql/` against the practice database.
- Read the Postgres docs on `pg_stat_activity`, locks and `EXPLAIN`.
- For each technical ticket, write your own guess of the cause in the internal note before handing over. Compare it with what the engineer found.

**Checkpoint:** engineers stop asking customers a first question on your handovers.

## Stage 3: solving simple technical tickets (months 5 to 6)

Goal: close common database, Auth and Storage tickets without a handover.

- Pick one area to own first. Database connections are a good start: the errors are clear and the queries in `sql/01_connections.sql` answer most of them.
- Write or update one knowledge article a month from a ticket you solved.

**Checkpoint:** a set share of closed tickets are technical, and the knowledge articles are reviewed by an engineer.

## How the manager tracks it

`python -m supportkit metrics` reports each associate's technical share
each week. It should rise from close to 0% in month 1. It is a signal to talk
about, not a target to hit: an associate who closes few technical tickets but
writes excellent handovers is still growing.
