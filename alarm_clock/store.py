import json
import uuid
from datetime import datetime
from pathlib import Path

STORE_PATH = Path.home() / ".alarm_clock" / "alarms.json"


def _load() -> list[dict]:
    if not STORE_PATH.exists():
        return []
    with STORE_PATH.open() as f:
        return json.load(f)


def _save(alarms: list[dict]) -> None:
    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with STORE_PATH.open("w") as f:
        json.dump(alarms, f, indent=2)


def add_alarm(time_str: str, label: str, repeat: str | None) -> dict:
    alarms = _load()
    alarm = {
        "id": str(uuid.uuid4())[:8],
        "time": time_str,
        "label": label,
        "repeat": repeat,
        "enabled": True,
        "created": datetime.now().isoformat(),
    }
    alarms.append(alarm)
    _save(alarms)
    return alarm


def list_alarms() -> list[dict]:
    return _load()


def get_alarm(alarm_id: str) -> dict | None:
    return next((a for a in _load() if a["id"] == alarm_id), None)


def delete_alarm(alarm_id: str) -> bool:
    alarms = _load()
    new = [a for a in alarms if a["id"] != alarm_id]
    if len(new) == len(alarms):
        return False
    _save(new)
    return True


def toggle_alarm(alarm_id: str) -> dict | None:
    alarms = _load()
    for alarm in alarms:
        if alarm["id"] == alarm_id:
            alarm["enabled"] = not alarm["enabled"]
            _save(alarms)
            return alarm
    return None


def edit_alarm(alarm_id: str, time_str: str | None, label: str | None, repeat: str | None) -> dict | None:
    alarms = _load()
    for alarm in alarms:
        if alarm["id"] == alarm_id:
            if time_str is not None:
                alarm["time"] = time_str
            if label is not None:
                alarm["label"] = label
            if repeat is not None:
                alarm["repeat"] = None if repeat == "none" else repeat
            _save(alarms)
            return alarm
    return None


def clear_alarms() -> int:
    alarms = _load()
    count = len(alarms)
    _save([])
    return count
