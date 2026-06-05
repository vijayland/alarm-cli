import os
import sys
import time
from datetime import datetime, timedelta

from .store import list_alarms, add_alarm, delete_alarm, toggle_alarm, clear_alarms, edit_alarm
from .alert import ring, _HAS_WINSOUND
from .clock_display import run_clock, render_digits

# Track which alarms already fired this minute to avoid re-triggering every second
_fired_this_minute: set[str] = set()
_last_minute: str = ""


def _check_and_fire_alarms() -> bool:
    """Fire any alarm whose time matches now. Returns True if one fired."""
    global _fired_this_minute, _last_minute
    now = datetime.now()
    hhmm = now.strftime("%H:%M")

    if hhmm != _last_minute:
        _fired_this_minute.clear()
        _last_minute = hhmm

    for alarm in list_alarms():
        if alarm["enabled"] and alarm["time"] == hhmm and alarm["id"] not in _fired_this_minute:
            _fired_this_minute.add(alarm["id"])
            if not alarm.get("repeat"):
                delete_alarm(alarm["id"])
            ring(alarm["label"])
            return True
    return False

_R = "\033[0m"
_BOLD = "\033[1m"
_CYAN = "\033[1;36m"
_GREEN = "\033[1;32m"
_YELLOW = "\033[1;33m"
_RED = "\033[1;31m"
_DIM = "\033[2m"
_MAGENTA = "\033[1;35m"
_BLUE = "\033[1;34m"


def _clear():
    os.system("cls" if os.name == "nt" else "clear")


def _status_badge(enabled: bool) -> str:
    return f"{_GREEN}ON {_R}" if enabled else f"{_RED}OFF{_R}"


def _secs_until(time_str: str) -> float:
    now = datetime.now()
    t = datetime.strptime(time_str, "%H:%M").replace(
        year=now.year, month=now.month, day=now.day
    )
    if t <= now:
        t += timedelta(days=1)
    return (t - now).total_seconds()


def _countdown(time_str: str) -> str:
    s = int(_secs_until(time_str))
    h, r = divmod(s, 3600)
    m = r // 60
    return f"{h}h {m:02d}m"


def _next_alarm_countdown() -> tuple[str, str] | None:
    alarms = [a for a in list_alarms() if a["enabled"]]
    if not alarms:
        return None
    nxt = min(alarms, key=lambda a: _secs_until(a["time"]))
    s = int(_secs_until(nxt["time"]))
    h, r = divmod(s, 3600)
    m, sec = divmod(r, 60)
    # No leading zero on hours: "5:52:30" not "05:52:30"
    return nxt["label"], f"{h}:{m:02d}:{sec:02d}"


def _time_box(label: str, value: str, color: str) -> None:
    """Print a bold boxed time display."""
    # Space out digits for visual weight: "15:21:30" → "1 5 : 2 1 : 3 0"
    spaced = " ".join(value)
    inner = f"  {spaced}  "
    width = len(inner)
    border = "─" * width
    print(f"  {_DIM}{label}{_R}")
    print(f"  {_DIM}┌{border}┐{_R}")
    print(f"  {_DIM}│{_R}{color}{_BOLD}{inner}{_R}{_DIM}│{_R}")
    print(f"  {_DIM}└{border}┘{_R}")


def _draw_header():
    now = datetime.now()
    sep = ":" if now.second % 2 == 0 else " "
    time_str = now.strftime(f"%H{sep}%M{sep}%S")
    date_str = now.strftime("%A, %B %d %Y")

    print(f"{_CYAN}{'━' * 52}{_R}")
    print(f"  {_MAGENTA}⏰  ALARM CLOCK{_R}")
    print()
    _time_box("Current Time", time_str, _CYAN)
    print()
    print(f"  {_DIM}{date_str}{_R}")

    countdown = _next_alarm_countdown()
    if countdown:
        label, cd_str = countdown
        print()
        _time_box(f"⏳ Next — {label}", cd_str, _YELLOW)

    print(f"{_CYAN}{'━' * 52}{_R}")


def _draw_alarms():
    alarms = list_alarms()
    print(f"\n{_BOLD}  Alarms ({len(alarms)} total):{_R}")
    if not alarms:
        print(f"  {_DIM}No alarms set.{_R}")
    else:
        for i, a in enumerate(alarms, 1):
            badge = _status_badge(a["enabled"])
            repeat = a.get("repeat") or "once"
            eta = _countdown(a["time"]) if a["enabled"] else "  --  "
            print(
                f"  {_DIM}{i}.{_R} [{badge}] {_CYAN}{a['time']}{_R}  "
                f"{a['label']:<22} {_DIM}{repeat:<10}{_R}  in {_GREEN}{eta}{_R}  "
                f"{_DIM}#{a['id']}{_R}"
            )
    print()


def _current_sound_name() -> str:
    from .settings import get as get_setting
    from .sounds import DEFAULT_SOUND, SOUNDS
    name = get_setting("ring_sound", DEFAULT_SOUND)
    label = SOUNDS.get(name, SOUNDS[DEFAULT_SOUND])[0].split("—")[0].strip()
    return f"{name} ({label})"


def _draw_menu():
    sound = _current_sound_name()
    print(f"  {_MAGENTA}{'─' * 48}{_R}")
    print(f"  {_BOLD}1.{_R} Add alarm          {_BOLD}5.{_R} Toggle on/off")
    print(f"  {_BOLD}2.{_R} Delete alarm        {_BOLD}6.{_R} Show live clock")
    print(f"  {_BOLD}3.{_R} List alarms         {_BOLD}7.{_R} Change ring sound")
    print(f"  {_BOLD}4.{_R} Start daemon        {_BOLD}8.{_R} Clear all alarms")
    print(f"  {_BOLD}9.{_R} Edit alarm")
    print(f"  {_DIM}  Ring: {sound}{_R}")
    print(f"  {_MAGENTA}{'─' * 48}{_R}")
    print(f"  {_BOLD}0.{_R} {_RED}Exit{_R}")
    print(f"  {_MAGENTA}{'─' * 48}{_R}")


def _wait_key() -> str:
    """Show prompt and wait up to 1 second for a single keypress (no Enter needed)."""
    sys.stdout.write(f"  {_YELLOW}Select option [0-9]: {_R}")
    sys.stdout.flush()
    deadline = time.time() + 1.0
    try:
        import msvcrt
        while time.time() < deadline:
            if _check_and_fire_alarms():
                return ''   # alarm fired — redraw menu
            if msvcrt.kbhit():
                ch = msvcrt.getwch()
                if ch in ('\x00', '\xe0'):   # special key — consume extra byte
                    msvcrt.getwch()
                    continue
                if ch == '\r':
                    ch = ''
                sys.stdout.write(ch + '\n')
                sys.stdout.flush()
                return ch
            time.sleep(0.05)
        return ''   # timeout → redraw clock
    except ImportError:
        # Non-Windows fallback: blocking input, no auto-refresh
        try:
            return input().strip()[:1]
        except (KeyboardInterrupt, EOFError):
            return '0'


def _prompt(msg: str) -> str:
    try:
        return input(f"  {_YELLOW}{msg}{_R} ").strip()
    except (KeyboardInterrupt, EOFError):
        print()
        return ""


def _pause():
    _prompt("Press Enter to continue...")


def _action_add():
    print(f"\n  {_BOLD}Add Alarm{_R}")
    time_str = _prompt("Time (HH:MM or 9:00AM):")
    if not time_str:
        return

    for fmt in ("%H:%M", "%I:%M%p", "%I:%M %p", "%H%M"):
        try:
            time_str = datetime.strptime(time_str.strip(), fmt).strftime("%H:%M")
            break
        except ValueError:
            pass
    else:
        print(f"  {_RED}Could not parse time. Use HH:MM or 9:00AM.{_R}")
        _pause()
        return

    label = _prompt("Label (or Enter for 'Alarm'):")
    if not label:
        label = "Alarm"

    print(f"  Repeat: {_DIM}1{_R}=none  {_DIM}2{_R}=daily  {_DIM}3{_R}=weekdays  {_DIM}4{_R}=weekends  {_DIM}5{_R}=hourly")
    choice = _prompt("Repeat option [1-5]:")

    if choice == "2":
        repeat = "daily"
    elif choice == "3":
        repeat = "weekdays"
    elif choice == "4":
        repeat = "weekends"
    elif choice == "5":
        repeat = "hourly"
    else:
        repeat = None

    alarm = add_alarm(time_str, label, repeat)
    repeat_label = repeat or "once"
    print(f"  {_GREEN}✓ Added [{alarm['id']}] '{label}' at {time_str} ({repeat_label}){_R}")
    _pause()


def _action_delete():
    alarms = list_alarms()
    if not alarms:
        print(f"  {_YELLOW}No alarms to delete.{_R}")
        _pause()
        return

    print(f"\n  {_BOLD}Delete Alarm{_R}")
    for i, a in enumerate(alarms, 1):
        print(f"  {i}. {_CYAN}{a['time']}{_R}  {a['label']}  {_DIM}#{a['id']}{_R}")

    sel = _prompt("Enter number or ID prefix (or Enter to cancel):")
    if not sel:
        return

    target = None
    if sel.isdigit():
        idx = int(sel) - 1
        if 0 <= idx < len(alarms):
            target = alarms[idx]
    else:
        matched = [a for a in alarms if a["id"].startswith(sel)]
        if len(matched) == 1:
            target = matched[0]
        elif len(matched) > 1:
            print(f"  {_RED}Ambiguous ID — matches {len(matched)} alarms.{_R}")
            _pause()
            return

    if target is None:
        print(f"  {_RED}Not found.{_R}")
        _pause()
        return

    delete_alarm(target["id"])
    print(f"  {_GREEN}✓ Deleted [{target['id']}] '{target['label']}'{_R}")
    _pause()


def _action_toggle():
    alarms = list_alarms()
    if not alarms:
        print(f"  {_YELLOW}No alarms.{_R}")
        _pause()
        return

    print(f"\n  {_BOLD}Toggle Alarm{_R}")
    for i, a in enumerate(alarms, 1):
        badge = _status_badge(a["enabled"])
        print(f"  {i}. [{badge}] {_CYAN}{a['time']}{_R}  {a['label']}  {_DIM}#{a['id']}{_R}")

    sel = _prompt("Enter number or ID prefix (or Enter to cancel):")
    if not sel:
        return

    target = None
    if sel.isdigit():
        idx = int(sel) - 1
        if 0 <= idx < len(alarms):
            target = alarms[idx]
    else:
        matched = [a for a in alarms if a["id"].startswith(sel)]
        if len(matched) == 1:
            target = matched[0]

    if target is None:
        print(f"  {_RED}Not found.{_R}")
        _pause()
        return

    updated = toggle_alarm(target["id"])
    state = f"{_GREEN}enabled{_R}" if updated["enabled"] else f"{_RED}disabled{_R}"
    print(f"  [{updated['id']}] '{updated['label']}' is now {state}.")
    _pause()


def _action_start_daemon():
    print(f"\n  {_BOLD}Starting alarm daemon...{_R}  {_DIM}(Ctrl+C to stop and return to menu){_R}\n")
    try:
        from .runner import run_daemon
        run_daemon(verbose=True)
    except (KeyboardInterrupt, SystemExit):
        print(f"\n  {_YELLOW}Daemon stopped.{_R}")
        _pause()


def _action_sound():
    from .sounds import SOUNDS, get_pattern, DEFAULT_SOUND
    from .settings import get as get_setting, set as save_setting

    current = get_setting("ring_sound", DEFAULT_SOUND)
    keys = list(SOUNDS.keys())

    print(f"\n  {_BOLD}Change Ring Sound{_R}  {_DIM}(current: {current}){_R}\n")
    for i, key in enumerate(keys, 1):
        desc = SOUNDS[key][0]
        marker = f" {_GREEN}←{_R}" if key == current else ""
        print(f"  {_BOLD}{i}.{_R} {_CYAN}{key:<10}{_R} {_DIM}{desc}{_R}{marker}")

    print()
    sel = _prompt("Pick number to preview & select (or Enter to cancel):")
    if not sel or not sel.isdigit():
        return

    idx = int(sel) - 1
    if not (0 <= idx < len(keys)):
        print(f"  {_RED}Invalid choice.{_R}")
        _pause()
        return

    chosen = keys[idx]
    print(f"\n  {_YELLOW}Playing preview: {chosen}...{_R}")

    if _HAS_WINSOUND:
        import winsound
        pattern = get_pattern(chosen)
        for wav_bytes, gap_ms in pattern:
            winsound.PlaySound(wav_bytes, winsound.SND_MEMORY)
            time.sleep(gap_ms / 1000)
    else:
        print("\a")

    confirm = _prompt(f"Set '{chosen}' as ring sound? [Y/n]:")
    if confirm.lower() != "n":
        save_setting("ring_sound", chosen)
        print(f"  {_GREEN}✓ Ring sound set to '{chosen}'.{_R}")
    else:
        print(f"  {_DIM}Cancelled.{_R}")
    _pause()


def _action_test():
    label = _prompt("Label for test alarm (or Enter for default):")
    if not label:
        label = "Test Alarm"
    ring(label)


def _action_edit():
    alarms = list_alarms()
    if not alarms:
        print(f"  {_YELLOW}No alarms to edit.{_R}")
        _pause()
        return

    print(f"\n  {_BOLD}Edit Alarm{_R}")
    for i, a in enumerate(alarms, 1):
        repeat = a.get("repeat") or "once"
        print(f"  {i}. {_CYAN}{a['time']}{_R}  {a['label']}  {_DIM}{repeat}  #{a['id']}{_R}")

    sel = _prompt("Enter number or ID prefix (or Enter to cancel):")
    if not sel:
        return

    target = None
    if sel.isdigit():
        idx = int(sel) - 1
        if 0 <= idx < len(alarms):
            target = alarms[idx]
    else:
        matched = [a for a in alarms if a["id"].startswith(sel)]
        if len(matched) == 1:
            target = matched[0]

    if target is None:
        print(f"  {_RED}Not found.{_R}")
        _pause()
        return

    print(f"\n  Editing [{target['id']}]  Press Enter to keep current value.")

    new_time_raw = _prompt(f"Time [{target['time']}]:")
    new_time = None
    if new_time_raw:
        for fmt in ("%H:%M", "%I:%M%p", "%I:%M %p", "%H%M"):
            try:
                new_time = datetime.strptime(new_time_raw.strip(), fmt).strftime("%H:%M")
                break
            except ValueError:
                pass
        if new_time is None:
            print(f"  {_RED}Invalid time format — keeping original.{_R}")

    new_label_raw = _prompt(f"Label [{target['label']}]:")
    new_label = new_label_raw if new_label_raw else None

    current_repeat = target.get("repeat") or "none"
    print(f"  Repeat options: none / daily / weekdays / weekends / hourly")
    new_repeat_raw = _prompt(f"Repeat [{current_repeat}]:")
    new_repeat = new_repeat_raw.strip().lower() if new_repeat_raw else None
    if new_repeat and new_repeat not in ("none", "daily", "weekdays", "weekends", "hourly"):
        print(f"  {_RED}Invalid repeat — keeping original.{_R}")
        new_repeat = None

    if new_time is None and new_label is None and new_repeat is None:
        print(f"  {_DIM}No changes made.{_R}")
        _pause()
        return

    updated = edit_alarm(target["id"], new_time, new_label, new_repeat)
    if updated:
        repeat_label = updated["repeat"] or "once"
        print(f"  {_GREEN}✓ Updated [{updated['id']}] '{updated['label']}' at {updated['time']} ({repeat_label}){_R}")
    _pause()


def _action_clear():
    alarms = list_alarms()
    if not alarms:
        print(f"  {_YELLOW}No alarms to clear.{_R}")
        _pause()
        return

    confirm = _prompt(f"Delete all {len(alarms)} alarm(s)? [y/N]:")
    if confirm.lower() == "y":
        count = clear_alarms()
        print(f"  {_GREEN}✓ Cleared {count} alarm(s).{_R}")
    else:
        print(f"  {_DIM}Cancelled.{_R}")
    _pause()


def run_menu():
    while True:
        _clear()
        _draw_header()
        _draw_alarms()
        _draw_menu()

        choice = _wait_key()   # single keypress, auto-redraws every second on timeout

        if choice == '0':
            _clear()
            print(f"  {_DIM}Goodbye.{_R}\n")
            sys.exit(0)

        elif choice == '1':
            _action_add()

        elif choice == '2':
            _action_delete()

        elif choice == '3':
            _clear()
            _draw_header()
            _draw_alarms()
            _pause()

        elif choice == '4':
            _action_start_daemon()

        elif choice == '5':
            _action_toggle()

        elif choice == '6':
            _clear()
            run_clock()

        elif choice == '7':
            _action_sound()

        elif choice == '8':
            _action_clear()

        elif choice == '9':
            _action_edit()

        elif choice == '':
            continue   # timeout — loop redraws automatically

        else:
            print(f"  {_RED}Invalid option. Enter a number 0–9.{_R}")
            time.sleep(0.8)
