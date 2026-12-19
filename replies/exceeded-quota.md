# exceeded-quota

**Use when:** an organization went over its plan's usage (egress, database size, and so on) and is warned, in a grace period, or restricted.

**Check before sending**
- Which plan, and is the spend cap on? The answer differs.
- Is the grace period already used? If they went over before and the notice never cleared, the next time restricts right away.
- Production down on a paid plan is P1. Tag a senior and don't wait on the customer's reply to start looking.

---

Hi {first_name},

Thanks for the details. Your organization went over the {plan} plan's included usage for {resource}, so it's now {state}.

{if_pro_spend_cap}On Pro with the spend cap on, usage beyond the plan stops instead of being billed. You can turn the spend cap off in billing settings so the extra usage is charged and the restriction lifts: https://supabase.com/dashboard/org/_/billing

{if_free}On the Free Plan, the fix is to bring usage back under the limits or upgrade. The usage page shows which resource went over: https://supabase.com/docs/guides/platform/manage-your-usage

One thing to know: after a grace period ends, the dashboard keeps a notice even once usage drops, and going over again means restrictions start without a new grace period. The notice clears after a few billing cycles under the limits.

{agent_name}

---
Source: https://supabase.com/docs/guides/platform/billing-faq
