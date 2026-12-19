# mfa-lost

**Use when:** the customer can't get past the MFA step on their own dashboard account.

**Check before sending**
- Is it their dashboard account, or their app's users? App users with MFA problems go to `technical_auth`.
- Never remove MFA because an email asks. The identity check in the knowledge base article comes first. If you're unsure, ask a teammate before acting.

---

Hi {first_name},

Sorry, being locked out is stressful. If you saved your recovery codes when you turned on MFA, you can use one of them at the MFA step. Each code works once, so cross it off after you use it.

If you don't have the codes, we'll need to confirm the account is yours before we can help with MFA. The steps are here: https://supabase.com/kb/troubleshooting/lost-accessforgot-the-mfa-device-nAPT-7

Once you're back in, it's worth adding a second authenticator app on another device and saving the new recovery codes somewhere safe, like a password manager.

{agent_name}

---
Source: https://supabase.com/docs/guides/platform/multi-factor-authentication
