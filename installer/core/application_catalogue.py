"""Load and validate the Lumen OS application catalogue from CSV."""
import csv
from pathlib import Path
from typing import TypedDict

CATALOGUE_PATH = Path(__file__).resolve().parents[2] / "data" / "applications.csv"
REQUIRED_COLUMNS = {"widget_id", "config_id", "label", "default_selected"}

class ApplicationRecord(TypedDict):
    widget_id: str
    config_id: str
    label: str
    default_selected: bool

def load_application_catalogue(path: Path | str = CATALOGUE_PATH) -> list[ApplicationRecord]:
    """Load validated application records; raise ValueError for malformed data."""
    with Path(path).open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError("applications.csv is missing required columns: " + ", ".join(sorted(missing)))

        applications: list[ApplicationRecord] = []
        seen_widget_ids: set[str] = set()
        seen_config_ids: set[str] = set()

        for line_number, row in enumerate(reader, start=2):
            widget_id = (row.get("widget_id") or "").strip()
            config_id = (row.get("config_id") or "").strip()
            label = (row.get("label") or "").strip()
            default_text = (row.get("default_selected") or "").strip().lower()

            if not widget_id or not config_id or not label:
                raise ValueError(f"Missing widget_id, config_id, or label on CSV line {line_number}")
            if widget_id in seen_widget_ids:
                raise ValueError(f"Duplicate widget_id {widget_id!r} on CSV line {line_number}")
            if config_id in seen_config_ids:
                raise ValueError(f"Duplicate config_id {config_id!r} on CSV line {line_number}")
            if default_text not in {"true", "false"}:
                raise ValueError(f"Invalid default_selected on CSV line {line_number}: expected true or false")

            seen_widget_ids.add(widget_id)
            seen_config_ids.add(config_id)
            applications.append({
                "widget_id": widget_id,
                "config_id": config_id,
                "label": label,
                "default_selected": default_text == "true",
            })

    if not applications:
        raise ValueError("applications.csv contains no applications")
    return applications
