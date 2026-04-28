from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Any

from models import Profile, MealEntry, WaterEntry, WorkoutEntry
from recipes import RECIPE_CATALOG
from storage import DataStore

DEFAULT_PROFILE: Dict[str, Any] = {
    "name": "User",
    "age": 20,
    "height_cm": 170,
    "weight_kg": 70,
    "goal": "maintain",
    "calorie_target": 2200,
    "water_target_l": 2.5,
    "workout_target_min": 30,
}


class FitTracker:
    def __init__(self, store: DataStore) -> None:
        self.store = store
        self.data = self.store.load()
        self._ensure_multi_user_structure()
        self.save()

    @staticmethod
    def _today_key() -> str:
        return datetime.now().strftime("%Y-%m-%d")

    @staticmethod
    def _date_key(timestamp: str) -> str:
        return timestamp[:10]

    def save(self) -> None:
        self.store.save(self.data)

    def _ensure_multi_user_structure(self) -> None:
        # Migration path for old single-user files.
        if "users" not in self.data:
            profile = self.data.get("profile", DEFAULT_PROFILE.copy())
            logs = self.data.get("logs", {})
            self.data = {
                "active_user_id": "user_1",
                "users": {
                    "user_1": {
                        "profile": profile,
                        "logs": logs,
                    }
                },
            }
        if not self.data.get("users"):
            self.data["users"] = {
                "user_1": {"profile": DEFAULT_PROFILE.copy(), "logs": {}}
            }
        if "active_user_id" not in self.data or self.data["active_user_id"] not in self.data["users"]:
            self.data["active_user_id"] = next(iter(self.data["users"]))

    def _active_user_id(self) -> str:
        return self.data["active_user_id"]

    def _active_user(self) -> Dict[str, Any]:
        return self.data["users"][self._active_user_id()]

    def _active_logs(self) -> Dict[str, Any]:
        user = self._active_user()
        if "logs" not in user:
            user["logs"] = {}
        return user["logs"]

    def get_profile(self) -> Profile:
        return Profile.from_dict(self._active_user()["profile"])

    def update_profile(self, profile_data: Dict[str, Any]) -> None:
        self._active_user()["profile"].update(profile_data)
        self.save()

    def list_users(self) -> List[Dict[str, str]]:
        users: List[Dict[str, str]] = []
        for user_id, user_data in self.data["users"].items():
            users.append(
                {
                    "user_id": user_id,
                    "name": user_data.get("profile", {}).get("name", user_id),
                }
            )
        users.sort(key=lambda u: u["user_id"])
        return users

    def get_active_user_id(self) -> str:
        return self._active_user_id()

    def create_user(self, name: str) -> str:
        idx = 1
        while f"user_{idx}" in self.data["users"]:
            idx += 1
        user_id = f"user_{idx}"
        profile = DEFAULT_PROFILE.copy()
        profile["name"] = name.strip() or f"User {idx}"
        self.data["users"][user_id] = {"profile": profile, "logs": {}}
        self.data["active_user_id"] = user_id
        self.save()
        return user_id

    def switch_user(self, user_id: str) -> None:
        if user_id in self.data["users"]:
            self.data["active_user_id"] = user_id
            self.save()

    def reset_current_user_data(self) -> None:
        user = self._active_user()
        current_name = user.get("profile", {}).get("name", "User")
        user["profile"] = DEFAULT_PROFILE.copy()
        user["profile"]["name"] = current_name
        user["logs"] = {}
        self.save()

    def _ensure_day(self, day: str) -> None:
        logs = self._active_logs()
        if day not in logs:
            logs[day] = {"meals": [], "water": [], "workouts": []}

    def add_meal(self, meal_name: str, calories: int, source: str = "manual") -> None:
        day = self._today_key()
        self._ensure_day(day)
        entry = MealEntry.create(meal_name=meal_name, calories=calories, source=source)
        self._active_logs()[day]["meals"].append(entry.to_dict())
        self.save()

    def add_water(self, amount_ml: int) -> None:
        day = self._today_key()
        self._ensure_day(day)
        entry = WaterEntry.create(amount_ml=amount_ml)
        self._active_logs()[day]["water"].append(entry.to_dict())
        self.save()

    def add_workout(self, workout_type: str, duration_min: int) -> None:
        day = self._today_key()
        self._ensure_day(day)
        entry = WorkoutEntry.create(workout_type=workout_type, duration_min=duration_min)
        self._active_logs()[day]["workouts"].append(entry.to_dict())
        self.save()

    def get_day_summary(self, day: str | None = None) -> Dict[str, int]:
        day = day or self._today_key()
        logs = self._active_logs().get(day, {"meals": [], "water": [], "workouts": []})
        calories = sum(item.get("calories", 0) for item in logs["meals"])
        water_ml = sum(item["amount_ml"] for item in logs["water"])
        workout_min = sum(item["duration_min"] for item in logs["workouts"])
        return {"calories": calories, "water_ml": water_ml, "workout_min": workout_min}

    def get_dashboard_metrics(self) -> Dict[str, Any]:
        profile = self.get_profile()
        day = self.get_day_summary()
        water_l = day["water_ml"] / 1000
        goals_met = (
            day["calories"] <= profile.calorie_target
            and water_l >= profile.water_target_l
            and day["workout_min"] >= profile.workout_target_min
        )
        return {
            "profile": profile,
            "day": day,
            "water_l": water_l,
            "goals_met": goals_met,
            "bmi": self.get_bmi(),
            "bmi_category": self.get_bmi_category(),
            "recommendations": self.get_goal_recommendations(),
            "progress": {
                "calories": self._safe_ratio(day["calories"], profile.calorie_target),
                "water": self._safe_ratio(water_l, profile.water_target_l),
                "workout": self._safe_ratio(day["workout_min"], profile.workout_target_min),
            },
        }

    @staticmethod
    def _safe_ratio(current: float, target: float) -> float:
        if target <= 0:
            return 0.0
        return max(0.0, min(current / target, 1.0))

    def get_bmi(self) -> float:
        profile = self.get_profile()
        height_m = profile.height_cm / 100
        if height_m <= 0:
            return 0.0
        return round(profile.weight_kg / (height_m ** 2), 1)

    def get_bmi_category(self) -> str:
        bmi = self.get_bmi()
        if bmi < 18.5:
            return "Underweight"
        if bmi < 25:
            return "Healthy range"
        if bmi < 30:
            return "Overweight"
        return "Obesity range"

    def get_goal_recommendations(self) -> List[str]:
        profile = self.get_profile()
        day = self.get_day_summary()
        water_l = day["water_ml"] / 1000
        bmi = self.get_bmi()
        recs: List[str] = []

        if profile.goal.lower() == "lose":
            recs.append("Focus on a moderate calorie deficit and daily consistency.")
        elif profile.goal.lower() == "gain":
            recs.append("Prioritize strength workouts and enough calories/protein.")
        else:
            recs.append("Aim to maintain balanced nutrition and stable routines.")

        if day["calories"] > profile.calorie_target:
            recs.append("You are above today's calorie target. Consider a lighter final meal.")
        elif day["calories"] < profile.calorie_target * 0.7:
            recs.append("You are far below today's calorie target. Ensure enough energy intake.")

        if water_l < profile.water_target_l:
            remaining = round(profile.water_target_l - water_l, 2)
            recs.append(f"Drink about {remaining} L more water to reach your hydration target.")

        if day["workout_min"] < profile.workout_target_min:
            missing = profile.workout_target_min - day["workout_min"]
            recs.append(f"Add ~{missing} min activity to complete your workout target.")

        if bmi < 18.5:
            recs.append("BMI is low; monitor nutrition quality and sufficient intake.")
        elif bmi >= 25:
            recs.append("BMI is elevated; combine steady activity with balanced nutrition.")
        else:
            recs.append("BMI is in a healthy range; keep your current habits consistent.")

        return recs[:4]

    def get_weekly_summary(self) -> Dict[str, Any]:
        profile = self.get_profile()
        today = datetime.now().date()
        week_days = [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]

        totals = defaultdict(float)
        daily_rows: List[Dict[str, Any]] = []
        days_all_goals_met = 0

        for day_key in week_days:
            day = self.get_day_summary(day_key)
            water_l = day["water_ml"] / 1000
            all_met = (
                day["calories"] <= profile.calorie_target
                and water_l >= profile.water_target_l
                and day["workout_min"] >= profile.workout_target_min
            )
            if all_met:
                days_all_goals_met += 1
            totals["calories"] += day["calories"]
            totals["water_l"] += water_l
            totals["workout_min"] += day["workout_min"]
            daily_rows.append(
                {
                    "date": day_key,
                    "calories": day["calories"],
                    "water_l": round(water_l, 2),
                    "workout_min": day["workout_min"],
                    "all_goals_met": all_met,
                }
            )

        return {
            "average_calories": round(totals["calories"] / 7, 1),
            "average_water_l": round(totals["water_l"] / 7, 2),
            "total_workout_min": int(totals["workout_min"]),
            "days_all_goals_met": days_all_goals_met,
            "rows": daily_rows,
        }

    def find_recipes(self, available_ingredients: set[str]) -> List[Dict[str, Any]]:
        if not available_ingredients:
            return []

        matches: List[Dict[str, Any]] = []
        for recipe in RECIPE_CATALOG:
            required = recipe["ingredients"]
            have = len(required.intersection(available_ingredients))
            missing_set = required.difference(available_ingredients)
            score = have / len(required)
            if available_ingredients.issubset(required):
                matches.append(
                    {
                        "name": recipe["name"],
                        "score": round(score * 100, 1),
                        "missing": sorted(missing_set),
                        "steps": recipe["steps"],
                        "calories": recipe.get("calories", 0),
                    }
                )

        matches.sort(key=lambda item: item["score"], reverse=True)
        return matches[:8]

    def get_today_recipe_history(self) -> List[Dict[str, Any]]:
        day = self._today_key()
        logs = self._active_logs().get(day, {"meals": []})
        rows: List[Dict[str, Any]] = []
        for meal in logs.get("meals", []):
            if meal.get("source", "manual") == "recipe":
                rows.append(
                    {
                        "meal_name": meal.get("meal_name", ""),
                        "calories": meal.get("calories", 0),
                        "timestamp": meal.get("timestamp", ""),
                    }
                )
        rows.sort(key=lambda item: item["timestamp"], reverse=True)
        return rows[:12]
