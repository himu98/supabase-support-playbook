"""Command line.

    python -m supportkit triage data/incoming_tickets.csv
    python -m supportkit metrics data/ticket_history.csv --end 2026-12-15
"""
from __future__ import annotations

import argparse
import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

from .classify import classify
from .metrics import HistoryError, agent_week, backlog, category_mix, load_history

ROOT = Path(__file__).resolve().parent.parent
REPLIES = ROOT / "replies"


def triage(path: Path, out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    drafts = out / "drafts"
    drafts.mkdir(exist_ok=True)
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            t = classify(r.get("subject", ""), r.get("body", ""), r.get("plan", ""))
            rows.append({
                "ticket_id": r["ticket_id"], "plan": r.get("plan", ""), "subject": r.get("subject", ""),
                "category": t.category, "queue": t.queue, "priority": t.priority, "reply": t.reply_id,
                "project_ref": t.project_ref or "", "ask_for": "; ".join(t.ask_for), "matched": "; ".join(t.matched),
            })
            reply_file = REPLIES / f"{t.reply_id}.md"
            body = reply_file.read_text(encoding="utf-8") if reply_file.exists() else "(no saved reply: write this one by hand)\n"
            note = [f"# Draft for {r['ticket_id']}: {r.get('subject', '')}", "",
                    f"- Category: {t.category} ({', '.join(t.matched) or 'no rule matched'})",
                    f"- Queue: {t.queue}, priority {t.priority}"]
            if t.ask_for:
                note.append(f"- Still need: {'; '.join(t.ask_for)}")
            note += ["", "Read the ticket again before sending. This is a starting point.", "", "---", "", body]
            (drafts / f"{r['ticket_id']}.md").write_text("\n".join(note), encoding="utf-8")

    with open(out / "triaged.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    order = {"P1": 0, "P2": 1, "P3": 2}
    print(f"Triaged {len(rows)} tickets into {out / 'triaged.csv'}")
    for r in sorted(rows, key=lambda r: (order[r["priority"]], r["queue"])):
        ask = f"  ask: {r['ask_for']}" if r["ask_for"] else ""
        print(f"  {r['priority']}  {r['queue']:<11} {r['category']:<24} {r['ticket_id']}  {r['subject'][:40]}{ask}")
    print(f"Draft replies in {drafts}")
    return 0


def metrics(path: Path, out: Path, end_text: str | None) -> int:
    try:
        tickets = load_history(path)
    except HistoryError as err:
        print(f"Data problem: {err}", file=sys.stderr)
        return 2
    end = datetime.fromisoformat(end_text).replace(tzinfo=timezone.utc) if end_text else datetime.now(timezone.utc)
    agents = agent_week(tickets, end)
    queue = backlog(tickets, end)
    mix = category_mix(tickets, end)

    out.mkdir(parents=True, exist_ok=True)
    with open(out / "agent_week.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(agents[0].keys()))
        w.writeheader()
        w.writerows(agents)

    lines = [f"# Queue report, week ending {end.date().isoformat()}", "",
             f"Open tickets: {queue['open']} ({queue['no_first_response']} with no first reply yet). "
             f"Age: {queue['under 1 day']} under 1 day, {queue['1 to 3 days']} 1 to 3 days, {queue['over 3 days']} over 3 days.", "",
             "| Agent | Tickets/day | Median first reply (h) | P90 first reply (h) | Breaches | CSAT | Technical share |",
             "|---|---|---|---|---|---|---|"]
    for a in agents:
        lines.append(f"| {a['agent']} | {a['tickets_per_day']} | {a['median_first_response_h']} | {a['p90_first_response_h']} | "
                     f"{a['first_response_breaches']} | {a['csat_avg']} ({a['csat_responses']}) | {a['technical_share_pct']}% |")
    lines += ["", "Ticket mix this week: " + ", ".join(f"{m['category']} {m['share_pct']}%" for m in mix), "",
              "Use these numbers to start a 1:1 conversation, not to end one. See docs/ONE_ON_ONE_TEMPLATE.md."]
    (out / "queue_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="supportkit")
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("triage", help="sort incoming tickets and draft replies")
    t.add_argument("csv", type=Path)
    t.add_argument("--out", type=Path, default=Path("out"))
    m = sub.add_parser("metrics", help="queue health and per-agent numbers")
    m.add_argument("csv", type=Path)
    m.add_argument("--out", type=Path, default=Path("out"))
    m.add_argument("--end", help="end of the 7-day window, YYYY-MM-DD (default: now)")
    a = ap.parse_args(argv)
    return triage(a.csv, a.out) if a.cmd == "triage" else metrics(a.csv, a.out, a.end)


if __name__ == "__main__":
    sys.exit(main())
