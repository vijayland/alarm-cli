import json
from pathlib import Path

_PATH = Path.home() / ".alarm_clock" / "settings.json"


def _load() -> dict:
    if not _PATH.exists():
        return {}
    with _PATH.open() as f:
        return json.load(f)


def _save(data: dict) -> None:
    _PATH.parent.mkdir(parents=True, exist_ok=True)
    with _PATH.open("w") as f:
        json.dump(data, f, indent=2)


def get(key: str, default=None):
    return _load().get(key, default)


def set(key: str, value) -> None:
    data = _load()
    data[key] = value
    _save(data)
