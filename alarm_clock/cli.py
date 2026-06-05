import sys
from datetime import datetime

import click

from .store import add_alarm, list_alarms, delete_alarm, toggle_alarm, clear_alarms, get_alarm, edit_alarm
from .alert import ring

REPEAT_CHOICES = click.Choice(["daily", "weekdays", "weekends", "hourly"])

COLORS = {
    "header": "\033[1;36m",
    "ok":     "\033[1;32m",
    "warn":   "\033[1;33m",
    "err":    "\033[1;31m",
    "dim":    "\033[2m",
    "reset":  "\033[0m",
}


def _c(color: str, text: str) -> str:
    return f"{COLORS[color]}{text}{COLORS['reset']}"


def _parse_time(time_str: str) -> str:
    for fmt in ("%H:%M", "%I:%M%p", "%I:%M %p", "%H%M"):
        try:
            return datetime.strptime(time_str.strip(), fmt).strftime("%H:%M")
        except ValueError:
            pass
    raise click.BadParameter(f"Cannot parse time '{time_str}'. Use HH:MM (24h) or 12:00AM/PM.")


def _format_alarm(alarm: dict, idx: int) -> str:
    enabled = _c("ok", "ON ") if alarm["enabled"] else _c("err", "OFF")
    repeat = alarm.get("repeat") or "once"
    label = alarm["label"]
    time_str = alarm["time"]
    alarm_id = _c("dim", alarm["id"])
    return (
        f"  {idx:>2}. [{enabled}] {_c('header', time_str)}  "
        f"{label:<25} {_c('dim', repeat):<12} id:{alarm_id}"
    )


@click.group()
def cli():
    """Alarm Clock — manage and run timed alarms from the terminal."""


@cli.command("add")
@click.argument("time")
@click.option("-l", "--label", default="Alarm", show_default=True, help="Alarm label")
@click.option("-r", "--repeat", type=REPEAT_CHOICES, default=None, help="Repeat schedule")
def add(time: str, label: str, repeat: str | None):
    """Add a new alarm at TIME (HH:MM or 12:00AM/PM)."""
    time_str = _parse_time(time)
    alarm = add_alarm(time_str, label, repeat)
    repeat_label = repeat or "once"
    click.echo(
        _c("ok", f"✓ Alarm added: [{alarm['id']}] {label!r} at {time_str} ({repeat_label})")
    )
    click.echo(_c("dim", "  Run `alarm start` to activate alarms."))


@cli.command("list")
def list_cmd():
    """List all alarms."""
    alarms = list_alarms()
    if not alarms:
        click.echo(_c("warn", "No alarms set. Add one: alarm add HH:MM"))
        return

    click.echo(_c("header", f"\n  {'#':>3}  {'ST':3}  {'TIME':6}  {'LABEL':<25} {'REPEAT':<10}  ID"))
    click.echo("  " + "-" * 65)
    for i, alarm in enumerate(alarms, 1):
        click.echo(_format_alarm(alarm, i))
    click.echo()


@cli.command("delete")
@click.argument("alarm_id")
def delete(alarm_id: str):
    """Delete alarm by ID (or prefix)."""
    alarms = list_alarms()
    matched = [a for a in alarms if a["id"].startswith(alarm_id)]
    if not matched:
        click.echo(_c("err", f"No alarm found with id starting with '{alarm_id}'."))
        sys.exit(1)
    if len(matched) > 1:
        click.echo(_c("err", f"Ambiguous id '{alarm_id}' matches {len(matched)} alarms. Be more specific."))
        sys.exit(1)
    alarm = matched[0]
    if delete_alarm(alarm["id"]):
        click.echo(_c("ok", f"✓ Deleted alarm [{alarm['id']}] {alarm['label']!r} at {alarm['time']}"))
    else:
        click.echo(_c("err", "Delete failed."))


@cli.command("edit")
@click.argument("alarm_id")
@click.option("-t", "--time", "time", default=None, help="New time (HH:MM or 9:00AM)")
@click.option("-l", "--label", default=None, help="New label")
@click.option("-r", "--repeat", default=None, help="New repeat: daily/weekdays/weekends/hourly/none")
def edit(alarm_id: str, time: str | None, label: str | None, repeat: str | None):
    """Edit an existing alarm's time, label, or repeat."""
    alarms = list_alarms()
    matched = [a for a in alarms if a["id"].startswith(alarm_id)]
    if not matched:
        click.echo(_c("err", f"No alarm found with id starting with '{alarm_id}'."))
        return
    if len(matched) > 1:
        click.echo(_c("err", f"Ambiguous id '{alarm_id}' matches {len(matched)} alarms."))
        return

    time_str = _parse_time(time) if time else None
    updated = edit_alarm(matched[0]["id"], time_str, label, repeat)
    if updated:
        repeat_label = updated["repeat"] or "once"
        click.echo(_c("ok", f"✓ Updated [{updated['id']}] '{updated['label']}' at {updated['time']} ({repeat_label})"))
    else:
        click.echo(_c("err", "Edit failed."))


@cli.command("toggle")
@click.argument("alarm_id")
def toggle(alarm_id: str):
    """Enable or disable an alarm by ID."""
    alarms = list_alarms()
    matched = [a for a in alarms if a["id"].startswith(alarm_id)]
    if not matched:
        click.echo(_c("err", f"No alarm found with id starting with '{alarm_id}'."))
        sys.exit(1)
    alarm = toggle_alarm(matched[0]["id"])
    state = _c("ok", "enabled") if alarm["enabled"] else _c("err", "disabled")
    click.echo(f"Alarm [{alarm['id']}] {alarm['label']!r} is now {state}.")


@cli.command("clear")
@click.confirmation_option(prompt="Delete ALL alarms?")
def clear():
    """Remove all alarms."""
    count = clear_alarms()
    click.echo(_c("ok", f"✓ Cleared {count} alarm(s)."))


@cli.command("start")
@click.option("-v", "--verbose", is_flag=True, help="Show scheduled alarm details on start")
def start(verbose: bool):
    """Start the alarm daemon (blocks until Ctrl+C)."""
    from .runner import run_daemon
    run_daemon(verbose=verbose)


@cli.command("test")
@click.option("-l", "--label", default="Test Alarm", show_default=True)
def test(label: str):
    """Ring an alarm immediately (for testing)."""
    click.echo(_c("warn", f"Ringing test alarm: {label!r}"))
    ring(label)


@cli.command("next")
def next_cmd():
    """Show the next alarm that will fire."""
    from datetime import timedelta
    now = datetime.now()
    alarms = [a for a in list_alarms() if a["enabled"]]
    if not alarms:
        click.echo(_c("warn", "No enabled alarms."))
        return

    def seconds_until(time_str: str) -> float:
        t = datetime.strptime(time_str, "%H:%M").replace(
            year=now.year, month=now.month, day=now.day
        )
        if t <= now:
            t += timedelta(days=1)
        return (t - now).total_seconds()

    soonest = min(alarms, key=lambda a: seconds_until(a["time"]))
    secs = seconds_until(soonest["time"])
    hours, rem = divmod(int(secs), 3600)
    mins = rem // 60
    click.echo(
        f"Next alarm: {_c('header', soonest['time'])}  {soonest['label']!r}  "
        f"(in {_c('ok', f'{hours}h {mins}m')})"
    )


@cli.command("clock")
def clock():
    """Show a live animated clock in the terminal."""
    from .clock_display import run_clock
    import os
    os.system("cls" if os.name == "nt" else "clear")
    run_clock()


@cli.command("menu")
def menu():
    """Interactive menu — browse and manage all alarms."""
    from .menu import run_menu
    run_menu()


def main():
    if len(__import__("sys").argv) == 1:
        from .menu import run_menu
        run_menu()
    else:
        cli()
