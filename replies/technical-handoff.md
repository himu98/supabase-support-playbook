# technical-handoff

**Use when:** a technical ticket that will go to a Support Engineer. The aim is that the engineer never has to ask the customer a first question.

**Before handing over, collect:** project ref, exact error text, when it started, what changed just before (deploy, migration, traffic spike), and how many users are affected. For database tickets, run the matching query in `sql/` on a practice database first, so you know what to ask for.

---

Hi {first_name},

Thanks for the report. I'm passing this to one of our engineers, and to save you a round of questions, could you send:

- the project ref (the 20 letters in your project's URL)
- the exact error message, copied as text
- roughly when it started, and whether anything changed just before (a deploy, a migration, more traffic)
- whether it affects every request or only some

{agent_name}
