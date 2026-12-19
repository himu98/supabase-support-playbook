"""Write data/ticket_history.csv: two weeks of invented tickets for 4 associates.

Deterministic (fixed seed) so the tests and the README numbers stay the same.
Run:  python scripts/make_history.py
"""
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "ticket_history.csv"
START = datetime(2026, 12, 1, tzinfo=timezone.utc)
DAYS = 14

AGENTS = {
    # name: (tickets per weekday, first response hours mean, share of technical tickets, csat mean)
    "Amara": (24, 2.0, 0.25, 4.6),
    "Bilal": (21, 3.5, 0.10, 4.4),
    "Chen": (26, 1.5, 0.35, 4.7),
    "Dana": (14, 9.0, 0.05, 3.9),   # new starter, slow first replies: a 1:1 topic
}
NON_TECH = ["billing", "account_access", "restrictions_quota", "org_admin", "project_paused", "free_project_limit"]
TECH = ["technical_database", "technical_auth", "technical_storage", "technical_edge_functions"]
PLANS = ["free"] * 6 + ["pro"] * 3 + ["team"]


def iso(d):
    return d.strftime("%Y-%m-%dT%H:%M:%SZ") if d else ""


def main():
    rng = random.Random(42)
    rows, n = [], 1
    for day in range(DAYS):
        date = START + timedelta(days=day)
        weekend = date.weekday() >= 5
        for agent, (per_day, fr_mean, tech_share, csat_mean) in AGENTS.items():
            count = per_day // 3 if weekend else per_day
            for _ in range(count):
                created = date + timedelta(minutes=rng.randint(0, 24 * 60 - 1))
                plan = rng.choice(PLANS)
                category = rng.choice(TECH) if rng.random() < tech_share else rng.choice(NON_TECH)
                first = created + timedelta(hours=max(0.1, rng.expovariate(1 / fr_mean)))
                resolved = first + timedelta(hours=rng.expovariate(1 / (6 if category in NON_TECH else 20)))
                end = START + timedelta(days=DAYS)
                if first >= end:
                    first, resolved = None, None
                elif resolved >= end:
                    resolved = None
                csat = ""
                if resolved and rng.random() < 0.3:
                    csat = max(1, min(5, round(rng.gauss(csat_mean, 0.7))))
                rows.append([f"H{n:05d}", iso(created), iso(first), iso(resolved), category, agent, plan, csat])
                n += 1
    # Three tickets that got stuck waiting on someone, so the backlog has an old tail.
    for created, cat, agent in [("2026-12-09T10:15:00Z", "technical_database", "Dana"),
                                ("2026-12-11T16:40:00Z", "billing", "Dana"),
                                ("2026-12-13T08:05:00Z", "restrictions_quota", "Bilal")]:
        rows.append([f"H{n:05d}", created, created.replace(":15:00", ":55:00").replace(":40:00", ":59:00").replace(":05:00", ":45:00"),
                     "", cat, agent, "pro", ""])
        n += 1
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ticket_id", "created_at", "first_response_at", "resolved_at", "category", "agent", "plan", "csat"])
        w.writerows(rows)
    print(f"wrote {OUT.name} with {len(rows)} tickets")


if __name__ == "__main__":
    main()
