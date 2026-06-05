"""Background daemon that fires alarms at their scheduled times."""

import time
import signal
import sys
from datetime import datetime, timedelta

import schedule

from .store import list_alarms, delete_alarm
from .alert import ring

_REPEAT_MAP = {
    "daily": schedule.every().day,
    "weekdays": None,   # handled manually
    "weekends": None,   # handled manually
    "hourly": schedule.every().hour,
}

_DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def _next_occurrence(time_str: str) -> timedelta:
    now = datetime.now()
    target = datetime.strptime(time_str, "%H:%M").replace(
        year=now.year, month=now.month, day=now.day
    )
    if target <= now:
        target += timedelta(days=1)
    return target - now


def _schedule_alarm(alarm: dict) -> None:
    label = alarm["label"]
    time_str = alarm["time"]
    alarm_id = alarm["id"]
    repeat = alarm["repeat"]

    def fire():
        if repeat is None:
            delete_alarm(alarm_id)
        ring(label)

    hour, minute = time_str.split(":")

    if repeat == "daily":
        schedule.every().day.at(time_str).do(fire).tag(alarm_id)
    elif repeat == "hourly":
        schedule.every().hour.at(f":{minute}").do(fire).tag(alarm_id)
    elif repeat == "weekdays":
        for day in ["monday", "tuesday", "wednesday", "thursday", "friday"]:
            getattr(schedule.every(), day).at(time_str).do(fire).tag(alarm_id)
    elif repeat == "weekends":
        for day in ["saturday", "sunday"]:
            getattr(schedule.every(), day).at(time_str).do(fire).tag(alarm_id)
    else:
        schedule.every().day.at(time_str).do(fire).tag(alarm_id)


def run_daemon(verbose: bool = False) -> None:
    signal.signal(signal.SIGINT, lambda *_: sys.exit(0))

    alarms = [a for a in list_alarms() if a["enabled"]]
    if not alarms:
        print("No enabled alarms. Add one with: alarm add HH:MM")
        return

    for alarm in alarms:
        _schedule_alarm(alarm)
        if verbose:
            repeat_label = alarm["repeat"] or "once"
            print(f"  Scheduled [{alarm['id']}] {alarm['label']!r} at {alarm['time']} ({repeat_label})")

    print(f"Watching {len(alarms)} alarm(s). Press Ctrl+C to stop.\n")

    while True:
        schedule.run_pending()
        time.sleep(10)
