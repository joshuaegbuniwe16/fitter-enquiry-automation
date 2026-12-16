"""
The follow-up rules. This is the core logic of the system.

Each rule says: when an enquiry is in a certain stage, and a certain amount of time
has passed without the customer moving forward, send a message. If the customer
moves forward (books a survey, accepts a quote) the remaining messages for that
stage are cancelled automatically.
"""
from dataclasses import dataclass
from datetime import timedelta


@dataclass(frozen=True)
class Rule:
    name: str
    stage: str            # enquiry must still be in this stage when the message is due
    delay: timedelta      # time after the stage started
    channels: tuple       # which channels to send on


RULES = [
    # Reply to every new enquiry within a minute, day or night
    Rule("instant_reply", "new", timedelta(seconds=45), ("sms", "email")),
    # No survey booked after 2 days: nudge
    Rule("survey_chase", "acknowledged", timedelta(days=2), ("sms",)),
    # Quote sent but no answer: three spaced follow-ups
    Rule("quote_follow_up_1", "quoted", timedelta(days=2), ("email",)),
    Rule("quote_follow_up_2", "quoted", timedelta(days=5), ("sms",)),
    Rule("quote_follow_up_3", "quoted", timedelta(days=10), ("sms",)),
    # Job finished: ask for a review, remind once
    Rule("review_request", "completed", timedelta(days=1), ("sms",)),
    Rule("review_reminder", "completed", timedelta(days=7), ("sms",)),
]


def is_out_of_hours(ts) -> bool:
    """Outside 8am-6pm, or on a Sunday."""
    return ts.weekday() == 6 or ts.hour < 8 or ts.hour >= 18
