import sys
import time
import signal
from datetime import datetime

# Big digit segments using 3-row ASCII art (5 wide each)
DIGITS = {
    "0": ["┌─┐", "│ │", "└─┘"],
    "1": [" ╷ ", " │ ", " ╵ "],
    "2": ["╶─┐", "┌─┘", "└─╴"],
    "3": ["╶─┐", "╶─┤", "╶─┘"],
    "4": ["╷ ╷", "└─┤", "  ╵"],
    "5": ["┌─╴", "└─┐", "╶─┘"],
    "6": ["┌─╴", "├─┐", "└─┘"],
    "7": ["╶─┐", "  │", "  ╵"],
    "8": ["┌─┐", "├─┤", "└─┘"],
    "9": ["┌─┐", "└─┤", "╶─┘"],
    ":": [" ", "●", " "],
    " ": ["   ", "   ", "   "],
}

_COLORS = {
    "clock":  "\033[1;36m",
    "colon":  "\033[1;33m",
    "date":   "\033[2;37m",
    "alarm":  "\033[1;32m",
    "header": "\033[1;35m",
    "reset":  "\033[0m",
    "clear":  "\033[2J\033[H",
    "hide":   "\033[?25l",
    "show":   "\033[?25h",
}


def render_digits(text: str) -> list[str]:
    rows = ["", "", ""]
    for ch in text:
        seg = DIGITS.get(ch, DIGITS[" "])
        for i in range(3):
            color = _COLORS["colon"] if ch == ":" else _COLORS["clock"]
            rows[i] += f"{color}{seg[i]}{_COLORS['reset']} "
    return rows


# keep old name working internally
_render_digits = render_digits


def _next_alarm_str() -> str:
    try:
        from .store import list_alarms
        from datetime import timedelta
        now = datetime.now()
        alarms = [a for a in list_alarms() if a["enabled"]]
        if not alarms:
            return ""

        def secs(t: str) -> float:
            dt = datetime.strptime(t, "%H:%M").replace(
                year=now.year, month=now.month, day=now.day
            )
            if dt <= now:
                dt += timedelta(days=1)
            return (dt - now).total_seconds()

        nxt = min(alarms, key=lambda a: secs(a["time"]))
        s = int(secs(nxt["time"]))
        h, r = divmod(s, 3600)
        m = r // 60
        return f"{_COLORS['alarm']}  Next alarm: {nxt['time']}  \"{nxt['label']}\"  (in {h}h {m:02d}m){_COLORS['reset']}"
    except Exception:
        return ""


def run_clock() -> None:
    signal.signal(signal.SIGINT, lambda *_: _exit())

    def _exit():
        sys.stdout.write(_COLORS["show"])
        sys.stdout.write("\033[?25h\n")
        sys.stdout.flush()
        sys.exit(0)

    sys.stdout.write(_COLORS["hide"])
    sys.stdout.flush()

    tick = 0
    try:
        while True:
            now = datetime.now()
            time_str = now.strftime("%H:%M:%S") if tick % 2 == 0 else now.strftime("%H %M %S")
            date_str = now.strftime("%A, %B %d %Y")
            rows = _render_digits(time_str)

            # Build frame
            lines = []
            lines.append("")
            lines.append(f"  {_COLORS['header']}━━━ ALARM CLOCK ━━━{_COLORS['reset']}")
            lines.append("")
            for row in rows:
                lines.append(f"  {row}")
            lines.append("")
            lines.append(f"  {_COLORS['date']}{date_str}{_COLORS['reset']}")
            nxt = _next_alarm_str()
            if nxt:
                lines.append("")
                lines.append(nxt)
            lines.append("")
            lines.append(f"  {_COLORS['date']}Press Ctrl+C to exit{_COLORS['reset']}")
            lines.append("")

            # Redraw
            sys.stdout.write("\033[H")  # move to top-left
            sys.stdout.write("\n".join(lines))
            sys.stdout.write(_COLORS["reset"])
            sys.stdout.flush()

            tick += 1
            time.sleep(0.5)
    except (KeyboardInterrupt, SystemExit):
        _exit()
