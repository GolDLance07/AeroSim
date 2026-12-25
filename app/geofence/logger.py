"""Event logging for AeroSim geofence monitoring."""

import json
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parents[2] / "logs"
LOG_FILE = LOG_DIR / "geofence_events.jsonl"


def log_event(state, distance_m, latitude, longitude):
    """Append a geofence state event to a JSON Lines log."""

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "state": state,
        "distance_m": round(distance_m, 3),
        "latitude": latitude,
        "longitude": longitude,
    }

    with LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(event) + "\n")

    return event
