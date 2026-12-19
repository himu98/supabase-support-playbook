# Triage guide

What to do in the first two minutes with a new ticket.

## 1. Whose problem is it?

| The customer says | It's about | Queue |
|---|---|---|
| "I can't log in to the dashboard", "lost my authenticator" | Their own Supabase account | Associate |
| "My users can't sign in", "magic link not arriving" | Their app's Auth | Engineering |
| "Invoice", "charged", "refund", "spend cap" | Billing for the organization | Associate |
| "Paused", "restricted", "exceeded", "402" | Plan limits and usage | Associate, P2 if paid and in production |
| "Too many connections", "slow query", "timeout" | The database | Engineering, after collecting details |

The same words can mean two different things. "Can't log in" is the classic one:
the dashboard is our side, the app's users are theirs.

## 2. How urgent is it?

- **P1**: production down, data loss or a deleted table on a paid plan. Tag a senior straight away and start looking before the customer replies.
- **P2**: urgent words on the Free Plan, or a paid organization that is restricted.
- **P3**: everything else, answered in order.

`supportkit` suggests these, but a person decides. A Free Plan user saying
"urgent" about a weekend project and a Free Plan startup whose launch is down
are both "urgent" in text and very different in fact.

## 3. What's missing?

Ask for everything in one message. Two rounds of questions double the time to fix.

- Project ref: anything tied to one project (pausing, usage, every technical ticket).
- Organization slug: billing, plan limits, members.
- Exact error text and when it started: every technical ticket.

## 4. Draft, read, send

The draft in `out/drafts/` is a start. Read the ticket again, delete the parts
that don't apply (the `{if_...}` blocks), and write the first line yourself.
A reply that answers their exact words reads like a person wrote it, because one did.
