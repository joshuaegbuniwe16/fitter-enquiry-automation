"""Message templates for the fictional demo brand Fernwood Kitchens & Bathrooms."""

BUSINESS = "Fernwood Kitchens & Bathrooms"

TEMPLATES = {
    "instant_reply": (
        "Hi, thanks for your {job_type} enquiry with " + BUSINESS + ". "
        "We've got it and will call you within 1 working day. "
        "Book a free home survey any time here: {booking_link}"
    ),
    "survey_chase": (
        "Hi, just checking in about your {job_type} project. "
        "Our free surveys are filling up for next week. Grab a slot here: {booking_link}"
    ),
    "quote_follow_up_1": (
        "Hi, your {job_type} quote from " + BUSINESS + " is in your inbox. "
        "Any questions at all, just reply to this message."
    ),
    "quote_follow_up_2": (
        "Hi, following up on your {job_type} quote. Happy to talk through options "
        "or adjust anything to fit your budget. Reply CALL and we'll ring you."
    ),
    "quote_follow_up_3": (
        "Hi, last check-in on your {job_type} quote. If now isn't the right time, "
        "no problem. Reply LATER and we'll get in touch in a few months."
    ),
    "review_request": (
        "Hi, we hope you're loving your new {job_type}! "
        "Would you mind leaving us a quick Google review? {review_link}"
    ),
    "review_reminder": (
        "Hi, a quick reminder: a Google review really helps a small business like ours. "
        "It takes 30 seconds: {review_link}"
    ),
}


def render(rule: str, job_type: str) -> str:
    return TEMPLATES[rule].format(
        job_type=job_type,
        booking_link="https://example.com/book",
        review_link="https://example.com/review",
    )
