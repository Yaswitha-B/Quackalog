from datetime import date, datetime, time, timedelta, timezone


# Every saved time is UTC text like this, so comparing the text compares the times.
def as_text(moment):
    return moment.astimezone(timezone.utc).isoformat(timespec="microseconds")


def now():
    return as_text(datetime.now(timezone.utc))


def monday(weeks_ago=0):
    today = date.today()
    return today - timedelta(days=today.weekday(), weeks=weeks_ago)


# As people here read it, such as "19 Dec 16:30".
def local_text(time):
    return datetime.fromisoformat(time).astimezone().strftime("%d %b %H:%M")


# Midnight on this laptop's clock, as saved time text.
def week_start(weeks_ago=0):
    return as_text(datetime.combine(monday(weeks_ago), time.min))
