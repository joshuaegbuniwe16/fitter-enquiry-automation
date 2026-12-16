"""
Report on what the automation did, straight from the database with SQL.

Run:  python src/report.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "fitter_demo.db"

QUERIES = {
    "Pipeline: where enquiries ended up": """
        SELECT stage, COUNT(*) AS enquiries,
               ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
        FROM enquiry_status GROUP BY stage ORDER BY enquiries DESC
    """,
    "Out-of-hours enquiries answered instantly": """
        SELECT SUM(e.out_of_hours) AS out_of_hours_enquiries,
               SUM(CASE WHEN e.out_of_hours = 1 AND o.status = 'sent' THEN 1 ELSE 0 END) AS answered_within_1_min
        FROM enquiries e
        JOIN outbox o ON o.enquiry_id = e.enquiry_id AND o.rule = 'instant_reply' AND o.channel = 'sms'
    """,
    "Messages sent vs skipped by rule": """
        SELECT rule,
               SUM(status = 'sent')    AS sent,
               SUM(status = 'skipped') AS skipped_customer_already_moved_on
        FROM outbox GROUP BY rule
        ORDER BY MIN(scheduled_for)
    """,
    "Wins that came after at least one follow-up": """
        WITH won AS (SELECT enquiry_id FROM enquiry_status WHERE stage IN ('won', 'completed')),
             followed AS (
                SELECT DISTINCT enquiry_id FROM outbox
                WHERE status = 'sent' AND rule IN ('survey_chase', 'quote_follow_up_1',
                                                  'quote_follow_up_2', 'quote_follow_up_3'))
        SELECT COUNT(*) AS total_wins,
               SUM(enquiry_id IN (SELECT enquiry_id FROM followed)) AS wins_after_a_follow_up
        FROM won
    """,
    "Lead source performance": """
        SELECT e.source,
               COUNT(*) AS enquiries,
               SUM(s.stage IN ('won', 'completed')) AS wins,
               ROUND(100.0 * SUM(s.stage IN ('won', 'completed')) / COUNT(*), 1) AS win_rate_pct
        FROM enquiries e JOIN enquiry_status s USING (enquiry_id)
        GROUP BY e.source ORDER BY win_rate_pct DESC
    """,
}


def main() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        for title, sql in QUERIES.items():
            print(f"\n=== {title} ===")
            print(pd.read_sql(sql, conn).to_string(index=False))
    print("\n(All figures come from simulated data, not a real business.)")


if __name__ == "__main__":
    main()
