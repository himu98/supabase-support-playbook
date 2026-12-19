# transfer-project

**Use when:** moving a project to another organization (a client, a new company org).

**Check before sending**
- Is the person asking an Owner of the source organization? An Administrator can't transfer.
- Run through the blockers below before they try, so they don't hit them one at a time.

---

Hi {first_name},

You can move {project_ref} to the other organization yourself. Before you start, these need to be true:

- You're an Owner of the current organization. Administrators can't transfer projects.
- You're a member of the target organization with an organization-wide role (Owner, Administrator or Developer).
- You use the same account in both organizations. An SSO login and a normal login with the same email count as two different accounts.
- The project has no GitHub connection. Disconnect it and reconnect after the move.
- There are no overdue invoices, and nobody has a project-scoped role on the project.

One warning: moving a project into a Free Plan organization removes its add-ons and can't be undone.

The full list of requirements is here: https://supabase.com/docs/guides/platform/project-transfer/requirements

{agent_name}

---
Source: https://supabase.com/docs/guides/platform/project-transfer
