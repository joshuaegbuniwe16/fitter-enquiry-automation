-- Schema for the enquiry follow-up system.
-- Written to run on both SQLite (local demo) and PostgreSQL / Supabase (production).

CREATE TABLE IF NOT EXISTS enquiries (
    enquiry_id      TEXT PRIMARY KEY,
    received_at     TEXT NOT NULL,          -- ISO timestamp
    source          TEXT NOT NULL,          -- website_form, google, checkatrade, facebook, phone
    job_type        TEXT NOT NULL,          -- kitchen, bathroom, both
    budget_band     TEXT,                   -- under_10k, 10k_20k, 20k_plus, unknown
    out_of_hours    INTEGER NOT NULL,       -- 1 if received outside 8am-6pm Mon-Sat
    contact_ref     TEXT NOT NULL           -- fake reference only, no names or numbers
);

CREATE TABLE IF NOT EXISTS enquiry_status (
    enquiry_id      TEXT PRIMARY KEY REFERENCES enquiries(enquiry_id),
    stage           TEXT NOT NULL,          -- new, acknowledged, survey_booked, quoted, won, lost, completed
    updated_at      TEXT NOT NULL
);

-- Every message the system sends. In demo mode nothing leaves the machine.
CREATE TABLE IF NOT EXISTS outbox (
    message_id      INTEGER PRIMARY KEY,
    enquiry_id      TEXT NOT NULL REFERENCES enquiries(enquiry_id),
    rule            TEXT NOT NULL,          -- instant_reply, survey_chase, quote_follow_up_1, ...
    channel         TEXT NOT NULL,          -- sms, email
    scheduled_for   TEXT NOT NULL,
    body            TEXT NOT NULL,
    status          TEXT NOT NULL           -- sent, skipped
);

-- Audit trail of everything that happened to an enquiry
CREATE TABLE IF NOT EXISTS events (
    event_id        INTEGER PRIMARY KEY,
    enquiry_id      TEXT NOT NULL REFERENCES enquiries(enquiry_id),
    event_type      TEXT NOT NULL,
    occurred_at     TEXT NOT NULL
);
