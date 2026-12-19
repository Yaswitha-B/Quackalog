from datetime import datetime, timedelta, timezone


# Every saved time is UTC text like this, so comparing the text compares the times.
def as_text(moment):
    return moment.astimezone(timezone.utc).isoformat(timespec="microseconds")


def now():
    return as_text(datetime.now(timezone.utc))


# Monday 00:00 on this laptop's clock: this week's, or an earlier one's.
def week_start(weeks_ago=0):
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    return as_text(today - timedelta(days=today.weekday(), weeks=weeks_ago))
