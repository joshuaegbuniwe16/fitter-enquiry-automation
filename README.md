# Fitter Enquiry Follow-up Automation

An automated follow-up system for kitchen and bathroom fitters. It replies to every new enquiry within a minute, chases people who go quiet, follows up on quotes, and asks happy customers for Google reviews.

> **Demo project with simulated data.** It uses a fictional brand, *Fernwood Kitchens & Bathrooms*, and 300 fake enquiries. No real customers, and no messages are actually sent. It's a working model of a system I'm building for trades businesses through my company, Niqence.

## The problem

Fitters are on site all day. Enquiries come in through their website, Google, Checkatrade, Facebook and phone, often in the evening, and many wait hours or days for a reply. By then the customer has called someone else. Quotes go out and are never followed up, and finished jobs rarely turn into reviews.

## How it works

```mermaid
flowchart LR
    A[New enquiry] -->|within 1 min| B[Instant SMS + email reply]
    B -->|no survey after 2 days| C[Survey chase SMS]
    B --> D[Survey booked]
    C --> D
    D --> E[Quote sent]
    E -->|day 2, 5, 10 if no answer| F[Quote follow-ups]
    E --> G[Job won]
    F --> G
    G --> H[Job completed]
    H -->|day 1 and 7| I[Review request + reminder]
```

The follow-up rules live in one file (`src/rules.py`). Each rule says *which stage*, *how long to wait* and *which channel*. If the customer moves forward (books a survey, accepts a quote), the remaining messages for that stage are **cancelled automatically**, so nobody gets chased after they've said yes.

## What's in the repo

| File | What it does |
|---|---|
| `sql/schema.sql` | Tables for enquiries, status, outbox and an audit trail of events. Runs on SQLite locally and on PostgreSQL / Supabase |
| `src/rules.py` | The follow-up rules and out-of-hours logic |
| `src/templates.py` | SMS and email message templates |
| `src/simulate.py` | Generates 90 days of fake enquiries and runs them through the rules |
| `src/report.py` | SQL reports on what the automation did |
| `tests/test_rules.py` | Tests that the rules behave correctly |

## Sample output (simulated)

```
=== Out-of-hours enquiries answered instantly ===
 out_of_hours_enquiries  answered_within_1_min
                    195                    195

=== Messages sent vs skipped by rule ===
             rule  sent  skipped_customer_already_moved_on
    instant_reply   600                                  0
     survey_chase   148                                152
quote_follow_up_1   196                                 14
quote_follow_up_2   158                                 52
quote_follow_up_3   133                                 77
   review_request    94                                  0
  review_reminder    94                                  0

=== Lead source performance ===
      source  enquiries  wins  win_rate_pct
       phone         52    24          46.2
website_form         57    18          31.6
```

In this simulation, 65% of enquiries arrived outside working hours, and every one got a reply within a minute. The "skipped" column shows the system cancelling follow-ups once the customer had already moved forward.

## Tests

The tests check the rules a real business would care about:

- Every enquiry gets an instant reply
- No quote follow-up is ever sent after the customer has accepted
- Review requests only go to completed jobs
- No personal data (names, phone numbers, emails) is stored in the database
- Out-of-hours detection works (evenings and Sundays)

## Run it yourself

```bash
pip install -r requirements.txt
python src/simulate.py     # builds data/fitter_demo.db
python src/report.py       # prints the SQL reports
python -m pytest -q        # runs the tests
```

## In production

The live version swaps the simulation for real inputs and outputs:

- Enquiries arrive by webhook from the fitter's website form into **Supabase (PostgreSQL)**
- Messages go out through **Twilio** (SMS) and an email service
- A scheduled job checks the outbox every few minutes and sends anything due

## Tech

Python, SQL (SQLite / PostgreSQL), window functions, rules-based automation, pytest, GitHub Actions CI.
