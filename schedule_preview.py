"""Expand a fictional, fixed UTC window without registering jobs."""

from datetime import date, datetime, time, timedelta, timezone
import re

DEFAULT_START = "2032-04-12"


def valid(value):
    if not value:
        raise ValueError("Invalid example schedule")


def preview(config, start=DEFAULT_START):
    """Simulate a fresh activation at 00:00 UTC for seven days, showing at most eight rows."""
    valid(type(start) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", start))
    day = date.fromisoformat(start)
    valid(day <= date.max - timedelta(days=8))
    valid(type(config) is dict and config.get("zone") == "UTC")
    kind = config.get("kind")
    valid(kind in ("event", "calendar", "interval"))
    common = {"zone", "kind", "max_runs"}
    fields = {
        "event": {"event", "window_minutes", "delay_minutes"},
        "calendar": {"at", "days", "alternative_event", "prerequisite", "lookback_days"},
        "interval": {"at", "minutes", "alternative_event"},
    }
    valid(set(config) <= common | fields[kind])
    for key in ("max_runs", "window_minutes", "delay_minutes", "minutes", "lookback_days"):
        if key in config:
            valid(type(config[key]) is int and 0 < config[key] <= 10080)
    for key in ("event", "alternative_event", "prerequisite"):
        if key in config:
            valid(type(config[key]) is str and re.fullmatch(r"[a-z][a-z0-9-]{0,39}", config[key]))
    if kind == "event":
        valid("event" in config)
        return {"example": config, "mode": "await_event", "occurrences": None, "first_eight": []}

    clock = config.get("at")
    valid(type(clock) is str and re.fullmatch(r"[0-9]{2}:[0-9]{2}", clock))
    at = time.fromisoformat(clock)
    end = datetime.combine(day + timedelta(days=7), time.min, timezone.utc)
    current = datetime.combine(day, at, timezone.utc)
    if kind == "calendar":
        days = config.get("days")
        valid(type(days) is str and re.fullmatch(r"[1-7]+", days) and len(set(days)) == len(days))
        step = timedelta(days=1)
    else:
        valid("minutes" in config)
        step = timedelta(minutes=config["minutes"])
    count, examples = 0, []
    while current < end and count < config.get("max_runs", 10080):
        if kind == "interval" or str(current.isoweekday()) in days:
            count += 1
            if len(examples) < 8:
                examples.append(current.strftime("%Y-%m-%dT%H:%MZ"))
        current += step
    return {"example": config, "mode": "time_preview", "start_day": start,
            "end_exclusive": end.date().isoformat(), "occurrences": count, "first_eight": examples}
