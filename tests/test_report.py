import json
from datetime import datetime, timedelta, timezone

from mailsweep import report
from mailsweep.store import Ledger


def record(ledger, msg_id, start, category="interview_scheduled"):
    ledger.record({"msg_id": msg_id, "thread_id": msg_id, "internal_ts": 1_700_000_000, "folder": "INBOX",
                   "from_name": "Org", "from_email": "o@x.com", "subject": "Invite", "from_me": 0,
                   "is_reply": 0, "category": category, "needs_action": 1, "action": "attend",
                   "deadline": "", "company": "X", "summary": "meeting", "classifier": "t",
                   "meeting_links": [], "excerpt": "", "truncated": 0, "run_id": 1,
                   "events": [{"method": "REQUEST", "summary": msg_id, "organizer": "o@x.com",
                               "start_utc": start, "end_utc": start, "location": ""}]})


def test_past_meetings_drop_out_of_needs_you(tmp_path):
    ledger = Ledger(tmp_path / "l.sqlite")
    now = datetime.now(timezone.utc)
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    record(ledger, "past", (now - timedelta(days=2)).strftime(fmt))
    record(ledger, "future", (now + timedelta(days=2)).strftime(fmt))
    stats = {"window_from": 0, "window_to": 1, "listed": 2, "already": 0, "new": 2, "failed": 0, "failed_ids": []}
    text = report.render(ledger, 1, stats, "UTC")
    needs = text.split("## Needs you")[1].split("## Calendar")[0]
    assert "`future`" in needs and "`past`" not in needs
    assert "Calendar invitations ahead (1)" in text


def test_classifier_backlog_is_announced_first(tmp_path):
    ledger = Ledger(tmp_path / "l.sqlite")
    ledger.record({"msg_id": "u1", "thread_id": "u1", "internal_ts": 1_700_000_000, "folder": "INBOX",
                   "from_name": "Org", "from_email": "o@x.com", "subject": "Hello", "from_me": 0,
                   "is_reply": 0, "category": "unclassified", "needs_action": 1, "action": "",
                   "deadline": "", "company": "", "classifier": "fallback",
                   "summary": "Hello (RuntimeError: claude exited 1: Failed to authenticate: OAuth session expired)",
                   "meeting_links": [], "excerpt": "", "truncated": 0, "run_id": 1, "events": []})
    stats = {"window_from": 0, "window_to": 1, "listed": 1, "already": 0, "new": 1, "failed": 0, "failed_ids": []}
    text = report.render(ledger, 1, stats, "UTC")
    assert text.index("CLASSIFIER DOWN") < text.index("## Coverage")
    assert "could not sign in for 1" in text


def test_no_banner_when_everything_is_judged(tmp_path):
    ledger = Ledger(tmp_path / "l.sqlite")
    stats = {"window_from": 0, "window_to": 1, "listed": 0, "already": 0, "new": 0, "failed": 0, "failed_ids": []}
    assert "CLASSIFIER DOWN" not in report.render(ledger, 1, stats, "UTC")
