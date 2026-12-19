"""Queue health and per-agent numbers, for daily queue checks and 1:1 prep.

Input is a ticket history export with one row per ticket. Times are ISO 8601
in UTC. Blank first_response_at or resolved_at means "not yet".
"""
from __future__ import annotations

import csv
import statistics
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

REQUIRED = ["ticket_id", "created_at", "first_response_at", "resolved_at", "category", "agent", "plan", "csat"]

# Example first-response targets in hours, by plan. These are placeholders for
# the team's own targets, not a published SLA.
FIRST_RESPONSE_TARGET_H = {"enterprise": 1, "team": 4, "pro": 12, "free": 24}
TECHNICAL_PREFIX = "technical_"


class HistoryError(Exception):
    pass


@dataclass
class Ticket:
    ticket_id: str
    created: datetime
    first_response: datetime | None
    resolved: datetime | None
    category: str
    agent: str
    plan: str
    csat: int | None

    @property
    def first_response_h(self) -> float | None:
        return None if self.first_response is None else (self.first_response - self.created).total_seconds() / 3600

    @property
    def resolution_h(self) -> float | None:
        return None if self.resolved is None else (self.resolved - self.created).total_seconds() / 3600

    @property
    def breached(self) -> bool:
        target = FIRST_RESPONSE_TARGET_H.get(self.plan.lower())
        return target is not None and self.first_response_h is not None and self.first_response_h > target


def _ts(value: str) -> datetime | None:
    value = (value or "").strip()
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def load_history(path: str | Path) -> list[Ticket]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            raise HistoryError(f"{Path(path).name} is missing column(s): {', '.join(missing)}")
        out = []
        for line, row in enumerate(reader, start=2):
            try:
                if not row["created_at"].strip():
                    raise ValueError("created_at is blank")
                out.append(Ticket(
                    ticket_id=row["ticket_id"],
                    created=_ts(row["created_at"]),
                    first_response=_ts(row["first_response_at"]),
                    resolved=_ts(row["resolved_at"]),
                    category=row["category"],
                    agent=row["agent"],
                    plan=row["plan"],
                    csat=int(row["csat"]) if row["csat"].strip() else None,
                ))
            except ValueError as err:
                raise HistoryError(f"{Path(path).name} line {line}: {err}") from err
    return out


def _p90(values: list[float]) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(round(0.9 * (len(ordered) - 1))))]


def _r(v: float | None, n: int = 1) -> float | None:
    return None if v is None else round(v, n)


def agent_week(tickets: list[Ticket], end: datetime, days: int = 7) -> list[dict]:
    """One row per agent for tickets created in the `days` before `end`."""
    start = end - timedelta(days=days)
    window = [t for t in tickets if start <= t.created < end]
    rows = []
    for agent in sorted({t.agent for t in window}):
        mine = [t for t in window if t.agent == agent]
        firsts = [t.first_response_h for t in mine if t.first_response_h is not None]
        resolutions = [t.resolution_h for t in mine if t.resolution_h is not None]
        csats = [t.csat for t in mine if t.csat is not None]
        technical = sum(t.category.startswith(TECHNICAL_PREFIX) for t in mine)
        rows.append({
            "agent": agent,
            "tickets": len(mine),
            "tickets_per_day": round(len(mine) / days, 1),
            "median_first_response_h": _r(statistics.median(firsts)) if firsts else None,
            "p90_first_response_h": _r(_p90(firsts)),
            "median_resolution_h": _r(statistics.median(resolutions)) if resolutions else None,
            "first_response_breaches": sum(t.breached for t in mine),
            "csat_avg": _r(statistics.mean(csats), 2) if csats else None,
            "csat_responses": len(csats),
            "technical_share_pct": round(100 * technical / len(mine)),
        })
    return rows


def backlog(tickets: list[Ticket], now: datetime) -> dict:
    open_ = [t for t in tickets if t.resolved is None and t.created <= now]
    buckets = {"under 1 day": 0, "1 to 3 days": 0, "over 3 days": 0}
    for t in open_:
        age = (now - t.created).total_seconds() / 86400
        key = "under 1 day" if age < 1 else "1 to 3 days" if age <= 3 else "over 3 days"
        buckets[key] += 1
    no_reply = sum(t.first_response is None for t in open_)
    return {"open": len(open_), "no_first_response": no_reply, **buckets}


def category_mix(tickets: list[Ticket], end: datetime, days: int = 7) -> list[dict]:
    start = end - timedelta(days=days)
    window = [t for t in tickets if start <= t.created < end]
    counts: dict[str, int] = {}
    for t in window:
        counts[t.category] = counts.get(t.category, 0) + 1
    total = len(window) or 1
    return [
        {"category": c, "tickets": n, "share_pct": round(100 * n / total)}
        for c, n in sorted(counts.items(), key=lambda kv: -kv[1])
    ]
