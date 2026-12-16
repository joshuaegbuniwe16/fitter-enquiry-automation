"""
Simulate 90 days of enquiries for a fictional fitter and run them through the
follow-up rules. Customer behaviour is random but realistic (some book a survey
straight away, some go quiet, some accept quotes after a nudge).

Nothing is sent anywhere: every message goes into the outbox table so you can
inspect exactly what the system would have done.

Run:  python src/simulate.py
"""
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from rules import RULES, is_out_of_hours
from templates import render

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "fitter_demo.db"
SEED = 7
N_ENQUIRIES = 300

SOURCES = ["website_form", "google", "checkatrade", "facebook", "phone"]
JOB_TYPES = ["kitchen", "bathroom", "kitchen", "bathroom", "both"]
BUDGETS = ["under_10k", "10k_20k", "20k_plus", "unknown"]


def init_db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.executescript((ROOT / "sql" / "schema.sql").read_text())
    return conn


def customer_journey(rng: random.Random, received: datetime) -> list[tuple[str, datetime]]:
    """
    Decide what this (fake) customer does and when.
    Returns stage changes as (new_stage, when). The automation reacts to these.
    """
    events = [("acknowledged", received + timedelta(seconds=45))]
    t = received

    # Does the customer book a survey? Some need the chase message first.
    r = rng.random()
    if r < 0.45:
        t += timedelta(hours=rng.randint(1, 40))           # books before the chase
    elif r < 0.70:
        t += timedelta(days=2, hours=rng.randint(1, 30))   # books after the chase
    else:
        events.append(("lost", t + timedelta(days=14)))    # never books
        return events
    events.append(("survey_booked", t))

    t += timedelta(days=rng.randint(3, 9))
    events.append(("quoted", t))

    # Does the customer accept the quote? Follow-ups win some back.
    r = rng.random()
    if r < 0.25:
        t += timedelta(days=rng.randint(1, 2))             # accepts quickly
    elif r < 0.45:
        t += timedelta(days=rng.randint(3, 12))            # accepts after follow-ups
    else:
        events.append(("lost", t + timedelta(days=21)))
        return events
    events.append(("won", t))

    t += timedelta(days=rng.randint(14, 35))
    events.append(("completed", t))
    return events


def run() -> None:
    rng = random.Random(SEED)
    conn = init_db()
    start = datetime(2026, 9, 1, 0, 0)

    for i in range(1, N_ENQUIRIES + 1):
        enquiry_id = f"E{i:04d}"
        received = start + timedelta(minutes=rng.randint(0, 90 * 24 * 60))
        job_type = rng.choice(JOB_TYPES)
        conn.execute(
            "INSERT INTO enquiries VALUES (?,?,?,?,?,?,?)",
            (enquiry_id, received.isoformat(), rng.choice(SOURCES), job_type,
             rng.choice(BUDGETS), int(is_out_of_hours(received)), f"C-{rng.randint(10000, 99999)}"),
        )

        journey = [("new", received)] + customer_journey(rng, received)
        for stage, when in journey:
            conn.execute("INSERT INTO events (enquiry_id, event_type, occurred_at) VALUES (?,?,?)",
                         (enquiry_id, stage, when.isoformat()))

        # Work out which follow-up messages fire. A message is sent only if the
        # enquiry is still in that rule's stage when the message is due.
        for idx, (stage, entered) in enumerate(journey):
            left = journey[idx + 1][1] if idx + 1 < len(journey) else datetime.max
            for rule in (r for r in RULES if r.stage == stage):
                due = entered + rule.delay
                status = "sent" if due <= left else "skipped"
                for channel in rule.channels:
                    conn.execute(
                        "INSERT INTO outbox (enquiry_id, rule, channel, scheduled_for, body, status) "
                        "VALUES (?,?,?,?,?,?)",
                        (enquiry_id, rule.name, channel, due.isoformat(), render(rule.name, job_type), status),
                    )

        final_stage, final_time = journey[-1]
        conn.execute("INSERT INTO enquiry_status VALUES (?,?,?)",
                     (enquiry_id, final_stage, final_time.isoformat()))

    conn.commit()
    conn.close()
    print(f"Simulated {N_ENQUIRIES} enquiries into {DB_PATH}")


if __name__ == "__main__":
    run()
