"""
Daily limits per owner (guest or user), so nobody can use eCards to flood
storage or people's inboxes. Counted from the database over a rolling 24
hours, so they work the same on SQLite and D1 with no extra store.
"""
from datetime import timedelta

from wiltech_labs_rest import to_db_datetime, utc_now

MAX_UPLOADS_PER_DAY = 60
MAX_CARDS_PER_DAY = 100
MAX_ORDERS_PER_DAY = 10
MAX_RECIPIENTS_PER_DAY = 100


def day_ago() -> str:
    """The start of the rolling window, in the stored timestamp format."""
    return to_db_datetime(utc_now() - timedelta(hours=24))
