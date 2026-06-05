# ⏰ Alarm Clock CLI

A fully-featured terminal alarm clock built with Python. Set alarms, watch a live animated clock, get audio alerts with animated bell — all from the command line. No web UI, no database, no dependencies beyond `click` and `schedule`.

---

## Table of Contents

- [Requirements](#requirements)
- [Setup](#setup)
- [Quick Start](#quick-start)
- [Interactive Menu](#interactive-menu)
- [All CLI Commands](#all-cli-commands)
- [Ring Sounds](#ring-sounds)
- [Alarm Alert Screen](#alarm-alert-screen)
- [Live Clock](#live-clock)
- [How Alarms Work](#how-alarms-work)
- [Repeat Options](#repeat-options)
- [File Storage](#file-storage)
- [Project Structure](#project-structure)
- [Dependencies](#dependencies)

---

## Requirements

- Python 3.14+
- [UV](https://docs.astral.sh/uv/) package manager (Windows / Mac / Linux)

---

## Setup

### 1. Install UV

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Navigate to the project

```powershell
cd C:\Users\<you>\Desktop\alarm-clock
```

### 3. Create virtual environment

```powershell
uv venv .venv
```

### 4. Activate virtual environment

**Windows (PowerShell):**
```powershell
.venv\Scripts\activate
```

**Mac / Linux:**
```bash
source .venv/bin/activate
```

### 5. Install dependencies

```powershell
uv pip install -e .
```

The `alarm` command is now available in your terminal.

---

## Quick Start

Just run:

```powershell
alarm
```

Running `alarm` with no arguments opens the **interactive menu** — the easiest way to use everything. The clock auto-refreshes every second and alarms fire automatically while the menu is open.

---

## Interactive Menu

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ⏰  ALARM CLOCK

  Current Time
  ┌─────────────────────┐
  │  1 5 : 3 0 : 0 0   │
  └─────────────────────┘

  Friday, June 05 2026

  ⏳ Next — Wake up
  ┌──────────────────┐
  │  1 6 : 0 0 : 0 0 │
  └──────────────────┘
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Alarms (1 total):
  1. [ON ] 07:30  Wake up              daily       in 16h 00m  #a1b2c3d4

  ────────────────────────────────────────────────
  1. Add alarm          5. Toggle on/off
  2. Delete alarm       6. Show live clock
  3. List alarms        7. Change ring sound
  4. Start daemon       8. Clear all alarms
  9. Edit alarm
    Ring: classic (Classic)
  ────────────────────────────────────────────────
  0. Exit
  ────────────────────────────────────────────────
  Select option [0-9]:
```

### Navigation

- Press a **single key** (`0`–`9`) — no Enter needed
- The screen **auto-refreshes every second** — the clock and countdown tick live
- **Alarms fire automatically** while the menu is open — no need to run a separate daemon

### Menu Options

| Key | Action |
|-----|--------|
| `1` | Add a new alarm — prompts for time, label, repeat |
| `2` | Delete an alarm — pick by number or ID prefix |
| `3` | List all alarms with full details |
| `4` | Start the background daemon (for use without the menu) |
| `5` | Toggle an alarm on or off |
| `6` | Open the live animated clock display |
| `7` | Change ring sound — preview before selecting |
| `8` | Clear all alarms (with confirmation) |
| `9` | Edit an existing alarm's time, label, or repeat |
| `0` | Exit |

---

## All CLI Commands

Every feature is also available as a direct command — useful for scripts, shortcuts, or quick one-liners.

---

### `alarm add`

Add a new alarm.

```
alarm add TIME [OPTIONS]
```

| Option | Description |
|--------|-------------|
| `-l`, `--label TEXT` | Alarm label (default: `Alarm`) |
| `-r`, `--repeat` | `daily` / `weekdays` / `weekends` / `hourly` |

**Accepted time formats:** `07:30` · `9:00AM` · `9:00PM` · `0730`

```powershell
alarm add 07:30
alarm add 07:30 -l "Wake up" -r daily
alarm add "9:00PM" -l "Evening wind-down"
alarm add 1200 -l "Lunch" -r weekdays
```

---

### `alarm list`

Show all alarms with status, time, label, repeat, countdown, and ID.

```powershell
alarm list
```

```
   #  ST   TIME    LABEL                     REPEAT      ID
  -----------------------------------------------------------------
   1. [ON ] 07:30  Wake up                   daily       id:a1b2c3d4
   2. [OFF] 12:00  Lunch break               weekdays    id:e5f6g7h8
```

---

### `alarm edit`

Edit an existing alarm. Only the flags you pass are changed — the rest stay as-is.

```
alarm edit ID [OPTIONS]
```

| Option | Description |
|--------|-------------|
| `-t`, `--time TEXT` | New time |
| `-l`, `--label TEXT` | New label |
| `-r`, `--repeat TEXT` | New repeat (`daily` / `weekdays` / `weekends` / `hourly` / `none`) |

```powershell
alarm edit a1b2 -t 08:00
alarm edit a1b2 -l "Early bird" -r weekdays
alarm edit a1b2 -t 09:00 -l "New label" -r none
```

ID prefix matching — you don't need the full ID, just enough to be unique.

---

### `alarm toggle`

Enable or disable an alarm by ID prefix.

```powershell
alarm toggle a1b2
```

---

### `alarm delete`

Delete an alarm by ID prefix.

```powershell
alarm delete a1b2
```

---

### `alarm next`

Show which alarm fires next and how long until it does.

```powershell
alarm next
```

```
Next alarm: 07:30  'Wake up'  (in 6h 02m)
```

---

### `alarm start`

Start the background daemon. Watches all enabled alarms and fires them at their scheduled times. Blocks until `Ctrl+C`.

```powershell
alarm start          # quiet mode
alarm start -v       # verbose: shows each scheduled alarm on startup
```

> You only need this if you want alarms to fire **without** the interactive menu open. The menu already fires alarms automatically.

---

### `alarm clock`

Open the live animated clock — updates every 0.5 seconds, colon blinks, shows date and next alarm countdown. Press `Ctrl+C` to return.

```powershell
alarm clock
```

```
  ━━━ ALARM CLOCK ━━━

  ┌─╴  ╷    ╶─┐  ┌─┐
  └─┐  │    ┌─┘  └─┤
  ╶─┘  ╵    └─╴  ╶─┘

  Friday, June 05 2026

  Next alarm: 07:30  "Wake up"  (in 6h 02m)

  Press Ctrl+C to exit
```

---

### `alarm test`

Ring an alarm immediately — to check audio is working.

```powershell
alarm test
alarm test -l "My Label"
```

Press `Enter` to dismiss.

---

### `alarm clear`

Delete all alarms. Prompts for confirmation.

```powershell
alarm clear
```

---

### `alarm menu`

Open the interactive menu explicitly (same as running `alarm` with no arguments).

```powershell
alarm menu
```

---

## Ring Sounds

Press **7** in the menu to open the sound selector. Each sound previews before you confirm.

| Name | Description |
|------|-------------|
| `classic` | Alternating two-tone beep (880 Hz / 1100 Hz) |
| `pulse` | Three rapid beeps at 1000 Hz |
| `siren` | Sweeping frequency wail (600→1400→600 Hz) |
| `gentle` | Soft bell chord — C, E, G with natural decay |
| `urgent` | Five rapid high-pitched beeps at 1500 Hz |
| `melody` | Ascending do-re-mi scale (C4 → C5) |

All sounds are **real sine-wave audio** rendered in memory and played through `winsound.PlaySound` — routed through your actual audio device (headphones, speakers), not the old PC speaker.

The selected sound is saved to `~/.alarm_clock/settings.json` and persists between sessions.

---

## Alarm Alert Screen

When an alarm fires the screen switches to a full-screen animated alert:

```
  🔔🔔🔔🔔🔔
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ✦    ╔══╗       ╔══╗      ✦
   ✦  ╔╝  ╚╗    ╔╝  ╚╗    ✦
    ✦ ╔╝    ╚╗  ╔╝    ╚╗  ✦
       ║  ()  ║  ║  ()  ║
       ╚══════╝  ╚══════╝
          ║║        ║║
         ═╩╩═      ═╩╩═

  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    ⏰  ALARM  —  Wake up
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ▶  Press  ENTER  to  stop  ◀
```

- Bell **tilts left ↔ right** every 0.5 seconds
- `✦` stars shift sides each frame
- Selected ring tone plays in a loop
- "Press ENTER to stop" **blinks** bright/dim
- Press **Enter** → sound stops, screen clears, returns to menu

---

## How Alarms Work

1. **Add** alarms with `alarm add` or option `1` in the menu
2. **Keep the menu open** (`alarm`) — alarms fire automatically
3. Or run `alarm start` in a separate terminal as a background daemon
4. When an alarm fires:
   - The alert screen appears with animated bell
   - The ring tone plays on loop
   - Press **Enter** to dismiss
   - One-shot alarms auto-delete after firing
   - Repeating alarms stay and fire again next cycle

---

## Repeat Options

| Value | Fires |
|-------|-------|
| *(none)* | Once only, then auto-deleted |
| `daily` | Every day at the set time |
| `weekdays` | Monday – Friday |
| `weekends` | Saturday – Sunday |
| `hourly` | Every hour at the set minute |

---

## File Storage

All data lives in `~/.alarm_clock/` (your home directory):

| File | Contents |
|------|----------|
| `alarms.json` | All alarms (time, label, repeat, enabled, id) |
| `settings.json` | User preferences (selected ring sound) |

Alarms and settings persist across sessions and reboots. Just run `alarm` again.

**Example `alarms.json`:**
```json
[
  {
    "id": "a1b2c3d4",
    "time": "07:30",
    "label": "Wake up",
    "repeat": "daily",
    "enabled": true,
    "created": "2026-06-05T10:00:00"
  }
]
```

**Example `settings.json`:**
```json
{
  "ring_sound": "siren"
}
```

---

## Project Structure

```
alarm-clock/
├── alarm_clock/
│   ├── __init__.py
│   ├── cli.py            — Click commands & entry point
│   ├── menu.py           — Interactive menu (auto-refresh, alarm firing)
│   ├── store.py          — Alarm persistence (JSON read/write)
│   ├── settings.py       — User settings (ring sound preference)
│   ├── runner.py         — Background daemon (schedule library)
│   ├── alert.py          — Animated bell alert + audio playback
│   ├── sounds.py         — 6 ring tone generators (sine wave WAV)
│   ├── clock_display.py  — Live animated ASCII digit clock
│   └── analog_clock.py   — ASCII analog clock face (unused in menu)
├── pyproject.toml
└── README.md
```

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `click` | CLI command parsing and help |
| `schedule` | Cron-style alarm scheduling in daemon mode |
| `winsound` | Windows built-in audio — plays WAV through real audio device |

`winsound` is part of the Python standard library on Windows — no extra install needed.

---

## Common Workflows

**Daily morning alarm:**
```powershell
alarm add 07:00 -l "Wake up" -r daily
alarm
```

**Weekday work reminder:**
```powershell
alarm add 09:00 -l "Standup" -r weekdays
alarm add 17:30 -l "End of day" -r weekdays
alarm
```

**Quick one-off reminder:**
```powershell
alarm add 14:30 -l "Call dentist"
alarm
```

**Check what's coming:**
```powershell
alarm next
```

**Change the ring tone:**
```powershell
alarm          # press 7 in the menu
```

**Run as background daemon (no menu):**
```powershell
alarm start -v
```

**Test your audio:**
```powershell
alarm test -l "Hello"
```

# alarm-cli-
