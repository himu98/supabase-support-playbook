import csv
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from supportkit.classify import classify
from supportkit.metrics import HistoryError, Ticket, agent_week, backlog, load_history
from supportkit.__main__ import main

ROOT = Path(__file__).resolve().parent.parent
END = datetime(2026, 12, 15, tzinfo=timezone.utc)


def utc(s):
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


class ClassifyTest(unittest.TestCase):
    def test_every_sample_ticket_lands_in_the_expected_category(self):
        with open(ROOT / "data" / "incoming_tickets.csv", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                with self.subTest(ticket=row["ticket_id"]):
                    t = classify(row["subject"], row["body"], row["plan"])
                    self.assertEqual(t.category, row["expected_category"])

    def test_dashboard_login_and_app_login_go_to_different_queues(self):
        mine = classify("Locked out", "I can't log in to the dashboard, lost my authenticator")
        theirs = classify("Login broken", "My users can't sign up, the magic link never arrives")
        self.assertEqual((mine.category, mine.queue), ("account_access", "Associate"))
        self.assertEqual((theirs.category, theirs.queue), ("technical_auth", "Engineering"))

    def test_priority_depends_on_plan(self):
        text = "Production is down, too many connections"
        self.assertEqual(classify("x", text, "pro").priority, "P1")
        self.assertEqual(classify("x", text, "free").priority, "P2")
        self.assertEqual(classify("x", "Too many connections on my side project", "pro").priority, "P3")

    def test_project_ref_is_found_or_asked_for(self):
        with_ref = classify("Paused", "Project abcdefghijklmnopqrst is paused")
        without = classify("Paused", "My project is paused")
        self.assertEqual(with_ref.project_ref, "abcdefghijklmnopqrst")
        self.assertEqual(with_ref.ask_for, [])
        self.assertIn("project ref (from the project URL)", without.ask_for)

    def test_invites_and_transfers_get_different_replies(self):
        self.assertEqual(classify("Invite", "invite a member to our organization").reply_id, "org-members")
        self.assertEqual(classify("Move", "transfer this project to another organization").reply_id, "transfer-project")

    def test_every_reply_the_rules_can_suggest_exists(self):
        from supportkit.classify import RULES
        ids = {r[2] for r in RULES} | {"org-members"}
        for reply_id in ids:
            self.assertTrue((ROOT / "replies" / f"{reply_id}.md").exists(), reply_id)

    def test_nothing_matched_goes_to_a_human(self):
        t = classify("Thanks", "Great docs, no question")
        self.assertEqual((t.category, t.reply_id), ("other", "needs-human"))


class MetricsTest(unittest.TestCase):
    def ticket(self, created, first, resolved=None, plan="pro", category="billing", agent="A", csat=None):
        return Ticket("t", utc(created), utc(first) if first else None, utc(resolved) if resolved else None,
                      category, agent, plan, csat)

    def test_first_response_breach_uses_the_plan_target(self):
        self.assertTrue(self.ticket("2026-12-10T00:00", "2026-12-10T13:00", plan="pro").breached)   # 13h > 12h
        self.assertFalse(self.ticket("2026-12-10T00:00", "2026-12-10T13:00", plan="free").breached)  # 13h < 24h
        self.assertFalse(self.ticket("2026-12-10T00:00", None).breached)

    def test_agent_week_matches_a_hand_count(self):
        tickets = [
            self.ticket("2026-12-10T00:00", "2026-12-10T01:00", "2026-12-10T05:00", csat=5),
            self.ticket("2026-12-11T00:00", "2026-12-11T03:00", "2026-12-11T04:00", category="technical_database", csat=3),
            self.ticket("2026-12-12T00:00", "2026-12-12T13:00", plan="pro"),
            self.ticket("2026-12-01T00:00", "2026-12-01T01:00"),  # outside the 7-day window
        ]
        row = agent_week(tickets, END)[0]
        self.assertEqual(row["tickets"], 3)
        self.assertEqual(row["median_first_response_h"], 3.0)
        self.assertEqual(row["median_resolution_h"], 4.5)
        self.assertEqual(row["first_response_breaches"], 1)
        self.assertEqual(row["csat_avg"], 4.0)
        self.assertEqual(row["technical_share_pct"], 33)

    def test_backlog_buckets_by_age(self):
        tickets = [
            self.ticket("2026-12-14T20:00", None),
            self.ticket("2026-12-13T00:00", "2026-12-13T01:00"),
            self.ticket("2026-12-09T00:00", "2026-12-09T01:00"),
            self.ticket("2026-12-09T00:00", "2026-12-09T01:00", "2026-12-09T02:00"),
        ]
        self.assertEqual(backlog(tickets, END),
                         {"open": 3, "no_first_response": 1, "under 1 day": 1, "1 to 3 days": 1, "over 3 days": 1})

    def test_sample_history_shows_the_new_starter_struggling(self):
        rows = {r["agent"]: r for r in agent_week(load_history(ROOT / "data" / "ticket_history.csv"), END)}
        self.assertEqual(set(rows), {"Amara", "Bilal", "Chen", "Dana"})
        slowest = max(rows.values(), key=lambda r: r["median_first_response_h"])
        self.assertEqual(slowest["agent"], "Dana")

    def test_missing_column_and_bad_dates_give_clear_errors(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "h.csv"
            p.write_text("ticket_id,created_at\nx,2026-12-01\n", encoding="utf-8")
            with self.assertRaisesRegex(HistoryError, "missing column"):
                load_history(p)
            p.write_text("ticket_id,created_at,first_response_at,resolved_at,category,agent,plan,csat\n"
                         "x,not-a-date,,,billing,A,pro,\n", encoding="utf-8")
            with self.assertRaisesRegex(HistoryError, "line 2"):
                load_history(p)


class CliTest(unittest.TestCase):
    def test_triage_writes_csv_and_drafts(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(main(["triage", str(ROOT / "data" / "incoming_tickets.csv"), "--out", d]), 0)
            self.assertTrue((Path(d) / "triaged.csv").exists())
            draft = (Path(d) / "drafts" / "T1001.md").read_text(encoding="utf-8")
            self.assertIn("recovery codes", draft)

    def test_metrics_writes_report(self):
        with tempfile.TemporaryDirectory() as d:
            code = main(["metrics", str(ROOT / "data" / "ticket_history.csv"), "--out", d, "--end", "2026-12-15"])
            self.assertEqual(code, 0)
            self.assertIn("| Dana |", (Path(d) / "queue_report.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
