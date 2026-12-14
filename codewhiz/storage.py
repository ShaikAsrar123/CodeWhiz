"""File/Database Storage module for CodeWhiz – Coding Habit Monitor.

Handles persistent JSON storage for coding habit sessions and goals,
as well as exporting formatted TXT reports.
"""

import json
from pathlib import Path
from typing import Any, Dict

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEFAULT_JSON_FILE = DEFAULT_DATA_DIR / "codewhiz_data.json"
DEFAULT_TXT_REPORT = DEFAULT_DATA_DIR / "habit_report.txt"


def create_empty_store() -> Dict[str, Any]:
    """Return a fresh empty data store structure."""
    return {
        "next_session_id": 1,
        "next_goal_id": 1,
        "sessions": [],
        "goals": [],
    }


def load_data(file_path: Path = DEFAULT_JSON_FILE) -> Dict[str, Any]:
    """Load habit sessions and goals from a JSON file.

    Creates a new store if the file does not exist or is empty.
    """
    path = Path(file_path)
    if not path.exists():
        return create_empty_store()

    content = path.read_text(encoding="utf-8").strip()
    if not content:
        return create_empty_store()

    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Corrupted JSON data file at {path}: {exc}") from exc

    store = create_empty_store()
    if isinstance(data, dict):
        store["sessions"] = list(data.get("sessions", []))
        store["goals"] = list(data.get("goals", []))
        store["next_session_id"] = int(
            data.get("next_session_id")
            or (max((s.get("id", 0) for s in store["sessions"]), default=0) + 1)
        )
        store["next_goal_id"] = int(
            data.get("next_goal_id")
            or (max((g.get("id", 0) for g in store["goals"]), default=0) + 1)
        )
    return store


def save_data(data: Dict[str, Any], file_path: Path = DEFAULT_JSON_FILE) -> Path:
    """Persist habit sessions and goals to a JSON file."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".tmp")
    with tmp_path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
    tmp_path.replace(path)
    return path


def export_text_report(report_text: str, file_path: Path = DEFAULT_TXT_REPORT) -> Path:
    """Write a human-readable coding habit summary report to a TXT file."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        handle.write(report_text)
        if not report_text.endswith("\n"):
            handle.write("\n")
    return path
