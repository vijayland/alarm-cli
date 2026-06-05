import os
import sys
import time
import threading

try:
    import winsound
    _HAS_WINSOUND = True
except ImportError:
    _HAS_WINSOUND = False

_R      = "\033[0m"
_RED    = "\033[1;31m"
_YELLOW = "\033[1;33m"
_GREEN  = "\033[1;32m"
_CYAN   = "\033[1;36m"
_BOLD   = "\033[1m"
_DIM    = "\033[2m"
_HIDE   = "\033[?25l"
_SHOW   = "\033[?25h"
_HOME   = "\033[H"

# Bell animation frames — alternates left/right tilt to simulate ringing
_BELL_FRAMES = [
    [
        r"   .-. ",
        r"  /   \ ",
        r" | o o | ",
        r"  \___/ ",
        r"  _|_|_ ",
        r" (     )",
        r"  `---' ",
        r"   | |  ",
        r"  _\_/_ ",
    ],
    [
        r"  .-. ",
        r" /   \  ",
        r"| o o |  ",
        r" \___/   ",
        r" _|_|_   ",
        r"(     )  ",
        r" `---'   ",
        r"  | |    ",
        r" _\_/_   ",
    ],
]

# Compact single bell (used for the ringing display)
_BELL_A = [
    "   ╔══╗   ",
    "  ╔╝  ╚╗  ",
    " ╔╝    ╚╗ ",
    " ║  ()  ║ ",
    " ╚══════╝ ",
    "    ║║    ",
    "   ═╩╩═  ",
]

_BELL_B = [
    "  ╔══╗    ",
    " ╔╝  ╚╗   ",
    "╔╝    ╚╗  ",
    "║  ()  ║  ",
    "╚══════╝  ",
    "   ║║     ",
    "  ═╩╩═   ",
]

_STARS_A = ["✦  ", " ✦ ", "  ✦"]
_STARS_B = [" ✦ ", "  ✦", "✦  "]


def _beep_loop(stop_event: threading.Event) -> None:
    from .sounds import get_pattern
    from .settings import get as get_setting
    from .sounds import DEFAULT_SOUND

    sound_name = get_setting("ring_sound", DEFAULT_SOUND)
    pattern = get_pattern(sound_name)

    while not stop_event.is_set():
        if _HAS_WINSOUND:
            for wav_bytes, gap_ms in pattern:
                if stop_event.is_set():
                    return
                winsound.PlaySound(wav_bytes, winsound.SND_MEMORY)
                if stop_event.is_set():
                    return
                time.sleep(gap_ms / 1000)
        else:
            sys.stdout.write("\a")
            sys.stdout.flush()
            time.sleep(1)


def _clear():
    os.system("cls" if os.name == "nt" else "clear")


def _render_frame(label: str, frame: int) -> list[str]:
    bell = _BELL_A if frame % 2 == 0 else _BELL_B
    stars = _STARS_A if frame % 2 == 0 else _STARS_B

    lines = []
    lines.append("")
    lines.append(f"  {_RED}{'🔔' * 5}{_R}")
    lines.append(f"  {_RED}{'━' * 34}{_R}")
    lines.append("")

    # Bell with ringing stars on each side
    for i, row in enumerate(bell):
        star = stars[i % len(stars)] if frame % 2 == 0 else stars[i % len(stars)][::-1]
        if i < 3:
            lines.append(f"  {_YELLOW}{star}{_R}  {_RED}{_BOLD}{row}{_R}  {_YELLOW}{star}{_R}")
        else:
            lines.append(f"       {_RED}{_BOLD}{row}{_R}")

    lines.append("")
    lines.append(f"  {_RED}{'━' * 34}{_R}")
    lines.append(f"  {_BOLD}  ⏰  ALARM  —  {label}{_R}")
    lines.append(f"  {_RED}{'━' * 34}{_R}")
    lines.append("")

    # Blinking instruction
    if frame % 2 == 0:
        lines.append(f"  {_YELLOW}{_BOLD}  ▶  Press  ENTER  to  stop  ◀  {_R}")
    else:
        lines.append(f"  {_DIM}  ▶  Press  ENTER  to  stop  ◀  {_R}")

    lines.append("")
    return lines


def ring(label: str) -> None:
    stop = threading.Event()
    dismissed = threading.Event()

    beep_thread = threading.Thread(target=_beep_loop, args=(stop,), daemon=True)
    beep_thread.start()

    sys.stdout.write(_HIDE)
    sys.stdout.flush()

    frame = 0
    _clear()

    def _animate():
        nonlocal frame
        while not dismissed.is_set():
            lines = _render_frame(label, frame)
            sys.stdout.write(_HOME)
            sys.stdout.write("\n".join(lines))
            sys.stdout.write(_R)
            sys.stdout.flush()
            frame += 1
            time.sleep(0.5)

    anim_thread = threading.Thread(target=_animate, daemon=True)
    anim_thread.start()

    try:
        input()
    except (KeyboardInterrupt, EOFError):
        pass

    dismissed.set()
    stop.set()
    beep_thread.join(timeout=1)
    anim_thread.join(timeout=1)

    sys.stdout.write(_SHOW)
    _clear()
    print(f"\n  {_GREEN}✓  Alarm dismissed — {label}{_R}\n")
    time.sleep(0.8)
