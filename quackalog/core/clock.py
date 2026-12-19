from datetime import date, datetime, time, timedelta, timezone


# Every saved time is UTC text like this, so comparing the text compares the times.
def as_text(moment):
    return moment.astimezone(timezone.utc).isoformat(timespec="microseconds")


def now():
    return as_text(datetime.now(timezone.utc))


def monday(weeks_ago=0):
    today = date.today()
    return today - timedelta(days=today.weekday(), weeks=weeks_ago)


# Midnight on this laptop's clock, as saved time text.
def week_start(weeks_ago=0):
    return as_text(datetime.combine(monday(weeks_ago), time.min))
