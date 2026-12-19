"""First-pass triage for incoming support tickets.

Rules, not a model: every decision can be traced to the words that caused
it, the rules live in one table that anyone on the team can edit, and the
tests show exactly which tickets each change affects. A support agent still
reads every ticket. This only puts it in the right queue with the right
first questions, so the agent starts from a draft instead of a blank page.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

# category -> (queue, saved reply id, patterns). Order breaks ties: earlier wins.
RULES: list[tuple[str, str, str, list[str]]] = [
    ("account_access", "Associate", "mfa-lost", [
        r"\bmfa\b", r"\b2fa\b", r"two[- ]factor", r"authenticator", r"recovery codes?",
        r"locked out", r"(log ?in|sign ?in) to (the |my )?dashboard", r"lost access to my (supabase )?account",
    ]),
    ("project_paused", "Associate", "project-paused", [
        r"\bpaused\b", r"\bpausing\b", r"restore (my |the )?project", r"\binactiv(e|ity)\b",
    ]),
    ("free_project_limit", "Associate", "free-project-limit", [
        r"free project limit", r"\b(two|2) free projects\b", r"(can'?t|cannot|unable to) create (a |another |new )*project",
        r"project limit",
    ]),
    ("restrictions_quota", "Associate", "exceeded-quota", [
        r"\brestrict(ed|ion|ions)\b", r"\bquota\b", r"\bexceed(ed|ing)?\b", r"\begress\b", r"\b402\b",
        r"grace period", r"fair use", r"usage limit", r"over (the|my) (plan )?limits?",
    ]),
    ("billing", "Associate", "billing-question", [
        r"\binvoices?\b", r"\brefund", r"\bcharged?\b", r"credit card", r"\bpayment", r"\breceipt",
        r"\bvat\b", r"tax id", r"spend cap", r"\bupgrade", r"\bdowngrade", r"\bbilling\b", r"\bsubscription (plan|fee)",
    ]),
    ("org_admin", "Associate", "transfer-project", [
        r"\btransfer", r"\bownership\b", r"\binvit(e|ation)", r"\bmembers?\b", r"\borgani[sz]ation\b",
        r"\brole\b", r"remove (a )?user from (the |my )?(org|team)",
    ]),
    ("technical_database", "Engineering", "technical-handoff", [
        r"too many connections", r"connection (refused|timed? ?out|limit|pool)", r"\btimeouts?\b", r"slow quer",
        r"\bpostgres", r"\bsql\b", r"\bmigrations?\b", r"\bindex(es)?\b", r"\brls\b", r"row level security",
        r"database size", r"\bpooler\b", r"supavisor", r"\bdeadlock", r"statement timeout",
        r"\btables?\b", r"\bbackups?\b", r"\bpitr\b", r"point[- ]in[- ]time",
    ]),
    ("technical_auth", "Engineering", "technical-handoff", [
        r"\bmy users\b", r"\bsign ?ups?\b", r"magic link", r"auth\.users", r"\bjwt\b", r"\boauth\b",
        r"confirmation email", r"reset password email", r"\bsso\b",
    ]),
    ("technical_storage", "Engineering", "technical-handoff", [
        r"\bstorage\b", r"\bbuckets?\b", r"\bupload(s|ing)?\b", r"signed url",
    ]),
    ("technical_edge_functions", "Engineering", "technical-handoff", [
        r"edge functions?", r"\bdeno\b", r"function logs", r"cold start",
    ]),
    ("technical_realtime", "Engineering", "technical-handoff", [
        r"\brealtime\b", r"websocket", r"\bchannels?\b", r"broadcast",
    ]),
]

URGENT = [
    r"production (is )?down", r"(site|app|api) is down", r"\boutage\b", r"\ball (of )?(our|my) users\b",
    r"data loss", r"deleted (my|our|the) (data|table|database|project)", r"\burgent\b", r"\bemergency\b",
]
PAID_PLANS = {"pro", "team", "enterprise"}
NEEDS_PROJECT_REF = {"project_paused", "restrictions_quota"} | {r[0] for r in RULES if r[1] == "Engineering"}
NEEDS_ORG = {"billing", "restrictions_quota", "free_project_limit", "org_admin"}

# Project refs are the 20 lowercase letters in a project's URL. Org slugs vary,
# so the check for those only looks for an explicit "org" mention.
PROJECT_REF = re.compile(r"\b[a-z]{20}\b")
ORG_SLUG = re.compile(r"\borg(?:anization)?(?: slug)?\s*[:=]\s*[a-z0-9-]{3,}|\borg slug\s+[a-z0-9-]{3,}|/org/[a-z0-9-]{3,}")

_COMPILED = [(cat, q, reply, [re.compile(p) for p in pats]) for cat, q, reply, pats in RULES]
_URGENT = [re.compile(p) for p in URGENT]


@dataclass
class Triage:
    category: str
    queue: str
    priority: str
    reply_id: str
    matched: list[str]
    project_ref: str | None
    ask_for: list[str] = field(default_factory=list)


def classify(subject: str, body: str, plan: str = "") -> Triage:
    text = f"{subject}\n{body}".lower()
    plan = (plan or "").strip().lower()

    best: tuple[int, int] | None = None
    best_rule = None
    best_hits: list[str] = []
    for order, (cat, queue, reply, pats) in enumerate(_COMPILED):
        hits = [m.group(0) for p in pats if (m := p.search(text))]
        if hits:
            score = (len(hits), -order)
            if best is None or score > best:
                best, best_rule, best_hits = score, (cat, queue, reply), hits
    if best_rule is None:
        best_rule, best_hits = ("other", "Associate", "needs-human"), []
    category, queue, reply_id = best_rule
    if category == "org_admin" and not any(h.startswith(("transfer", "ownership")) for h in best_hits):
        reply_id = "org-members"

    urgent = any(p.search(text) for p in _URGENT)
    if urgent and plan in PAID_PLANS:
        priority = "P1"
    elif urgent or (category == "restrictions_quota" and plan in PAID_PLANS):
        priority = "P2"
    else:
        priority = "P3"

    ref_match = PROJECT_REF.search(text)
    project_ref = ref_match.group(0) if ref_match else None
    ask_for: list[str] = []
    transfer = category == "org_admin" and reply_id == "transfer-project"
    if (category in NEEDS_PROJECT_REF or transfer) and not project_ref:
        ask_for.append("project ref (from the project URL)")
    if category in NEEDS_ORG and not ORG_SLUG.search(text):
        ask_for.append("organization slug")
    if queue == "Engineering":
        ask_for.append("exact error message and when it started")

    return Triage(category, queue, priority, reply_id, best_hits, project_ref, ask_for)
