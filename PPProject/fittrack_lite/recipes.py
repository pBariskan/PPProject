from typing import List, Dict, Any, Set


RECIPE_CATALOG: List[Dict[str, Any]] = [
    {
        "name": "Omelette",
        "ingredients": {"egg", "milk", "salt", "pepper", "olive oil"},
        "steps": "Beat eggs with milk, season, and cook in a pan with oil.",
        "calories": 260,
    },
    {
        "name": "Tomato Pasta",
        "ingredients": {"pasta", "tomato", "garlic", "olive oil", "salt"},
        "steps": "Boil pasta. Saute garlic and tomato, then combine with pasta.",
        "calories": 430,
    },
    {
        "name": "Tuna Sandwich",
        "ingredients": {"bread", "tuna", "mayonnaise", "salt", "pepper"},
        "steps": "Mix tuna with mayo and seasoning, then serve in bread.",
        "calories": 360,
    },
    {
        "name": "Chicken Rice Bowl",
        "ingredients": {"chicken", "rice", "onion", "garlic", "olive oil", "salt"},
        "steps": "Cook rice. Pan-cook onion/garlic/chicken and serve over rice.",
        "calories": 520,
    },
    {
        "name": "Yogurt Oat Bowl",
        "ingredients": {"yogurt", "oats", "banana", "honey"},
        "steps": "Mix oats and yogurt, top with sliced banana and honey.",
        "calories": 340,
    },
    {
        "name": "Lentil Soup",
        "ingredients": {"lentil", "onion", "carrot", "tomato", "salt", "olive oil"},
        "steps": "Saute onion/carrot, add lentils and tomato, simmer until soft.",
        "calories": 280,
    },
    {
        "name": "Simple Salad",
        "ingredients": {"lettuce", "tomato", "cucumber", "olive oil", "salt"},
        "steps": "Chop ingredients, season with olive oil and salt.",
        "calories": 170,
    },
    {
        "name": "Pancakes",
        "ingredients": {"flour", "egg", "milk", "sugar", "butter"},
        "steps": "Mix batter and cook small rounds on a buttered pan.",
        "calories": 410,
    },
]


INGREDIENT_ALIASES: Dict[str, str] = {
    # English alias normalization
    "oliveoil": "olive oil",
    "bell pepper": "pepper",
    "black pepper": "pepper",
}


def normalize_ingredient_name(name: str) -> str:
    token = name.strip().lower()
    if not token:
        return ""
    return INGREDIENT_ALIASES.get(token, token)


def normalize_ingredients(raw_text: str) -> Set[str]:
    parts = [normalize_ingredient_name(p) for p in raw_text.split(",")]
    return {p for p in parts if p}


def get_all_available_ingredients() -> List[str]:
    ingredients: Set[str] = set()
    for recipe in RECIPE_CATALOG:
        ingredients.update(recipe["ingredients"])
    return sorted(ingredients)

