from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Dict, Any


@dataclass
class Profile:
    name: str
    age: int
    height_cm: float
    weight_kg: float
    goal: str
    calorie_target: int
    water_target_l: float
    workout_target_min: int

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Profile":
        return cls(
            name=data.get("name", "User"),
            age=int(data.get("age", 20)),
            height_cm=float(data.get("height_cm", 170)),
            weight_kg=float(data.get("weight_kg", 70)),
            goal=data.get("goal", "maintain"),
            calorie_target=int(data.get("calorie_target", 2200)),
            water_target_l=float(data.get("water_target_l", 2.5)),
            workout_target_min=int(data.get("workout_target_min", 30)),
        )


@dataclass
class MealEntry:
    meal_name: str
    calories: int
    timestamp: str
    source: str

    @classmethod
    def create(cls, meal_name: str, calories: int, source: str = "manual") -> "MealEntry":
        return cls(
            meal_name=meal_name,
            calories=calories,
            timestamp=datetime.now().isoformat(),
            source=source,
        )

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class WaterEntry:
    amount_ml: int
    timestamp: str

    @classmethod
    def create(cls, amount_ml: int) -> "WaterEntry":
        return cls(amount_ml=amount_ml, timestamp=datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class WorkoutEntry:
    workout_type: str
    duration_min: int
    timestamp: str

    @classmethod
    def create(cls, workout_type: str, duration_min: int) -> "WorkoutEntry":
        return cls(
            workout_type=workout_type,
            duration_min=duration_min,
            timestamp=datetime.now().isoformat(),
        )

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
