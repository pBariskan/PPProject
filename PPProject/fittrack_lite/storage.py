import json
from pathlib import Path
from typing import Dict, Any


DEFAULT_DATA = {
    "active_user_id": "user_1",
    "users": {
        "user_1": {
            "profile": {
                "name": "User",
                "age": 20,
                "height_cm": 170,
                "weight_kg": 70,
                "goal": "maintain",
                "calorie_target": 2200,
                "water_target_l": 2.5,
                "workout_target_min": 30,
            },
            "logs": {},
        }
    },
}


class DataStore:
    def __init__(self, path: str = "data/fittrack_data.json") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.save(DEFAULT_DATA)

    def load(self) -> Dict[str, Any]:
        try:
            with self.path.open("r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            self.save(DEFAULT_DATA)
            return DEFAULT_DATA.copy()

    def save(self, data: Dict[str, Any]) -> None:
        with self.path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
