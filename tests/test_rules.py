import sqlite3
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import simulate  # noqa: E402
from rules import is_out_of_hours  # noqa: E402
from templates import render  # noqa: E402


def setup_module(module):
    simulate.run()


def q(sql):
    with sqlite3.connect(simulate.DB_PATH) as conn:
        return conn.execute(sql).fetchone()[0]


def test_every_enquiry_gets_an_instant_reply():
    missing = q("""
        SELECT COUNT(*) FROM enquiries e
        WHERE NOT EXISTS (SELECT 1 FROM outbox o WHERE o.enquiry_id = e.enquiry_id
                          AND o.rule = 'instant_reply' AND o.status = 'sent')
    """)
    assert missing == 0


def test_no_quote_chasers_after_a_customer_wins():
    # A follow-up must never be sent after the customer has already accepted
    bad = q("""
        SELECT COUNT(*) FROM outbox o
        JOIN events ev ON ev.enquiry_id = o.enquiry_id AND ev.event_type = 'won'
        WHERE o.rule LIKE 'quote_follow_up%' AND o.status = 'sent'
          AND o.scheduled_for > ev.occurred_at
    """)
    assert bad == 0


def test_review_requests_only_for_completed_jobs():
    bad = q("""
        SELECT COUNT(*) FROM outbox o JOIN enquiry_status s USING (enquiry_id)
        WHERE o.rule LIKE 'review%' AND o.status = 'sent' AND s.stage != 'completed'
    """)
    assert bad == 0


def test_no_personal_data_stored():
    with sqlite3.connect(simulate.DB_PATH) as conn:
        cols = {c[1] for t in ["enquiries", "outbox", "events", "enquiry_status"]
                for c in conn.execute(f"PRAGMA table_info({t})")}
    assert not cols & {"name", "phone", "email", "address"}


def test_out_of_hours():
    assert is_out_of_hours(datetime(2026, 9, 6, 12, 0))      # Sunday
    assert is_out_of_hours(datetime(2026, 9, 7, 21, 0))      # Monday 9pm
    assert not is_out_of_hours(datetime(2026, 9, 7, 10, 0))  # Monday 10am


def test_templates_fill_in():
    text = render("instant_reply", "kitchen")
    assert "kitchen" in text and "{" not in text
