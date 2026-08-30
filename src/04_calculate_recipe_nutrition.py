import os
import re
import pandas as pd

# ================================================================
# STEP 4 - FINAL IMPROVED RECIPE NUTRITION CALCULATOR
# ================================================================

print("=" * 75)
print("       FINAL IMPROVED RECIPE NUTRITION CALCULATOR")
print("=" * 75)

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

RECIPE_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "recipes_categorized.csv"
)

NUTRITION_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "ingredient_nutrition_master_complete_9059.csv"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "final_recipe_nutrition.csv"
)

# ================================================================
# LOAD FILES
# ================================================================

if not os.path.exists(RECIPE_FILE):
    print("ERROR: recipes_categorized.csv not found")
    print(RECIPE_FILE)
    raise SystemExit(1)

if not os.path.exists(NUTRITION_FILE):
    print("ERROR: ingredient nutrition database not found")
    print(NUTRITION_FILE)
    raise SystemExit(1)

print("\nLoading recipes...")

recipes = pd.read_csv(
    RECIPE_FILE,
    encoding="utf-8-sig"
)

print("Recipes:", len(recipes))

print("\nLoading nutrition database...")

nutrition = pd.read_csv(
    NUTRITION_FILE,
    encoding="utf-8-sig"
)

print("Nutrition foods:", len(nutrition))

# ================================================================
# COLUMN FINDER
# ================================================================

def find_column(df, names):

    lookup = {
        str(c).strip().lower(): c
        for c in df.columns
    }

    for name in names:

        if name.lower() in lookup:
            return lookup[name.lower()]

    return None


recipe_ingredient_col = find_column(
    recipes,
    [
        "Ingredients",
        "ingredients",
        "TranslatedIngredients",
        "translatedingredients"
    ]
)

recipe_name_col = find_column(
    recipes,
    [
        "RecipeName",
        "recipe_name",
        "TranslatedRecipeName"
    ]
)

servings_col = find_column(
    recipes,
    [
        "Servings",
        "servings"
    ]
)

category_col = find_column(
    recipes,
    [
        "Food_Category",
        "food_category"
    ]
)

nutrition_name_col = find_column(
    nutrition,
    [
        "ingredient",
        "Ingredient",
        "food_name"
    ]
)

calories_col = find_column(
    nutrition,
    [
        "calories",
        "Calories",
        "calories_per_100g"
    ]
)

protein_col = find_column(
    nutrition,
    [
        "protein",
        "Protein",
        "protein_per_100g"
    ]
)

carbs_col = find_column(
    nutrition,
    [
        "carbohydrates",
        "Carbohydrates",
        "carbs",
        "carbohydrates_per_100g"
    ]
)

fat_col = find_column(
    nutrition,
    [
        "fat",
        "Fat",
        "fat_per_100g"
    ]
)

fiber_col = find_column(
    nutrition,
    [
        "fiber",
        "Fiber",
        "fiber_per_100g"
    ]
)

required = {
    "recipe ingredient": recipe_ingredient_col,
    "nutrition ingredient": nutrition_name_col,
    "calories": calories_col,
    "protein": protein_col,
    "carbohydrates": carbs_col,
    "fat": fat_col,
    "fiber": fiber_col
}

missing = [
    name
    for name, value in required.items()
    if value is None
]

if missing:

    print("\nERROR - Missing columns:")
    print(missing)

    print("\nRecipe columns:")
    print(recipes.columns.tolist())

    print("\nNutrition columns:")
    print(nutrition.columns.tolist())

    raise SystemExit(1)

# ================================================================
# NORMALIZE TEXT
# ================================================================

def normalize_text(text):

    if pd.isna(text):
        return ""

    text = str(text).lower()

    hindi_map = {

        "नमक": "salt",
        "चीनी": "sugar",
        "शक्कर": "sugar",
        "गुड़": "jaggery",
        "गुड़": "jaggery",

        "प्याज": "onion",
        "प्याज़": "onion",

        "टमाटर": "tomato",

        "लहसुन": "garlic",
        "अदरक": "ginger",

        "हरी मिर्च": "green chilli",
        "हरी मिर्ची": "green chilli",

        "लाल मिर्च": "red chilli",

        "धनिया": "coriander",
        "हरा धनिया": "coriander leaves",

        "जीरा": "cumin seeds",
        "राई": "mustard seeds",

        "हींग": "asafoetida",
        "हल्दी": "turmeric powder",

        "तेल": "oil",
        "घी": "ghee",

        "दूध": "milk",
        "दही": "curd",
        "मक्खन": "butter",
        "पनीर": "paneer",

        "नारियल": "coconut",
        "काजू": "cashew",
        "बादाम": "almond",

        "आलू": "potato",
        "गाजर": "carrot",
        "पालक": "spinach",
        "भिंडी": "okra",
        "बैंगन": "brinjal",
        "करेला": "bitter gourd",
        "लौकी": "bottle gourd",
        "चुकंदर": "beetroot",
        "मटर": "peas",

        "चना": "chana",
        "राजमा": "rajma",
        "मूंग": "moong",
        "उरद": "urad",
        "अरहर": "toor dal",
        "मसूर": "masoor dal",

        "चावल": "rice",
        "गेहूं": "wheat",
        "आटा": "flour",
        "बेसन": "gram flour",
        "सूजी": "semolina",
        "रवा": "semolina",

        "सौंफ": "fennel seeds",
        "मेथी": "fenugreek seeds",
        "अजवाइन": "ajwain",
        "दालचीनी": "cinnamon",
        "लौंग": "clove",
        "इलायची": "cardamom",
        "केसर": "saffron",

        "इमली": "tamarind",
        "पुदीना": "mint",

        "मशरूम": "mushroom",
        "मक्का": "corn",

        "मटन": "mutton",
        "चिकन": "chicken",
        "मछली": "fish",
        "अंडा": "egg",
        "अंडे": "egg",

        "शहद": "honey",

        "कढ़ी पत्ता": "curry leaves",
        "कड़ी पत्ता": "curry leaves",
        "तेज पत्ता": "bay leaf"
    }

    for hindi, english in sorted(
        hindi_map.items(),
        key=lambda x: len(x[0]),
        reverse=True
    ):

        text = text.replace(hindi, english)

    text = text.lower()

    text = text.replace("&", " and ")
    text = text.replace("/", " ")
    text = text.replace("-", " ")

    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()

# ================================================================
# NUTRITION LOOKUP
# ================================================================

nutrition_lookup = {}

for _, row in nutrition.iterrows():

    name = normalize_text(
        row[nutrition_name_col]
    )

    if not name:
        continue

    nutrition_lookup[name] = {

        "original_name":
            row[nutrition_name_col],

        "calories":
            float(pd.to_numeric(
                row[calories_col],
                errors="coerce"
            ) or 0),

        "protein":
            float(pd.to_numeric(
                row[protein_col],
                errors="coerce"
            ) or 0),

        "carbs":
            float(pd.to_numeric(
                row[carbs_col],
                errors="coerce"
            ) or 0),

        "fat":
            float(pd.to_numeric(
                row[fat_col],
                errors="coerce"
            ) or 0),

        "fiber":
            float(pd.to_numeric(
                row[fiber_col],
                errors="coerce"
            ) or 0)
    }

# ================================================================
# ALIASES
# ================================================================

ALIASES = {

    "oil": [
        "sunflower oil",
        "vegetable oil",
        "mustard oil"
    ],

    "cooking oil": [
        "sunflower oil"
    ],

    "olive oil": [
        "olive oil"
    ],

    "tomatoes": [
        "tomato"
    ],

    "onions": [
        "onion"
    ],

    "carrots": [
        "carrot"
    ],

    "potatoes": [
        "potato"
    ],

    "garlic cloves": [
        "garlic"
    ],

    "cloves garlic": [
        "garlic"
    ],

    "green chillies": [
        "green chilli"
    ],

    "red chillies": [
        "red chilli"
    ],

    "cashew nuts": [
        "cashew"
    ],

    "pistachios": [
        "pistachio"
    ],

    "almonds": [
        "almond"
    ],

    "bay leaves": [
        "bay leaf"
    ],

    "fresh coconut": [
        "coconut"
    ],

    "coconut": [
        "coconut"
    ],

    "tomato puree": [
        "tomato"
    ],

    "homemade tomato puree": [
        "tomato"
    ],

    "gram flour": [
        "gram flour",
        "besan"
    ],

    "corn flour": [
        "corn flour"
    ],

    "wheat flour": [
        "wheat flour",
        "whole wheat flour"
    ],

    "cumin": [
        "cumin seeds"
    ],

    "mustard": [
        "mustard seeds"
    ],

    "cloves": [
        "clove"
    ]
}

# ================================================================
# FIND FOOD
# ================================================================

def find_food(ingredient):

    cleaned = normalize_text(
        ingredient
    )

    if not cleaned:
        return None

    # Exact
    if cleaned in nutrition_lookup:
        return nutrition_lookup[cleaned]

    # Alias
    if cleaned in ALIASES:

        for alias in ALIASES[cleaned]:

            alias = normalize_text(alias)

            if alias in nutrition_lookup:

                return nutrition_lookup[alias]

    # Remove descriptive words
    simplified = cleaned

    remove_words = [
        "fresh",
        "chopped",
        "finely",
        "thinly",
        "sliced",
        "diced",
        "grated",
        "washed",
        "peeled",
        "deseeded",
        "crushed",
        "roasted",
        "boiled",
        "cooked",
        "optional",
        "to taste",
        "as required"
    ]

    for word in remove_words:

        simplified = simplified.replace(
            word,
            " "
        )

    simplified = re.sub(
        r"\s+",
        " ",
        simplified
    ).strip()

    if simplified in nutrition_lookup:

        return nutrition_lookup[
            simplified
        ]

    # Word matching
    words = simplified.split()

    best = None
    best_score = 0

    for food_name, item in nutrition_lookup.items():

        food_words = set(
            food_name.split()
        )

        ingredient_words = set(words)

        common = (
            ingredient_words
            &
            food_words
        )

        score = len(common)

        if score > best_score:

            best_score = score
            best = item

    if best_score >= 1:

        return best

    return None

# ================================================================
# FRACTION PARSER
# ================================================================

def parse_number(value):

    value = value.strip()

    # 2 1/2
    mixed = re.match(
        r"^(\d+)\s+(\d+)\s*/\s*(\d+)$",
        value
    )

    if mixed:

        whole = float(
            mixed.group(1)
        )

        numerator = float(
            mixed.group(2)
        )

        denominator = float(
            mixed.group(3)
        )

        if denominator != 0:

            return (
                whole
                +
                numerator / denominator
            )

    # 1/2
    fraction = re.match(
        r"^(\d+)\s*/\s*(\d+)$",
        value
    )

    if fraction:

        numerator = float(
            fraction.group(1)
        )

        denominator = float(
            fraction.group(2)
        )

        if denominator != 0:

            return numerator / denominator

    try:

        return float(value)

    except:

        return None

# ================================================================
# INGREDIENT-SPECIFIC PIECE WEIGHTS
# ================================================================

PIECE_WEIGHTS = {

    "egg": 50,
    "onion": 100,
    "tomato": 100,
    "potato": 150,
    "carrot": 75,
    "apple": 180,
    "banana": 120,
    "orange": 130,
    "lemon": 60,
    "lime": 45,

    "garlic": 3,
    "clove": 0.5,

    "cashew": 1.5,
    "almond": 1.2,
    "pistachio": 0.6,

    "green chilli": 4,
    "red chilli": 2,

    "cinnamon stick": 2,
    "bay leaf": 0.5,

    "cardamom": 0.3,
    "fennel seeds": 2,
    "cumin seeds": 2,

    "mushroom": 15,
    "okra": 15,
    "brinjal": 100,

    "chicken": 150,
    "mutton": 150,
    "fish": 150,
    "prawn": 15
}

# ================================================================
# CUP WEIGHTS
# ================================================================

CUP_WEIGHTS = {

    "rice": 185,
    "flour": 125,
    "wheat flour": 125,
    "gram flour": 100,
    "semolina": 167,
    "sooji": 167,

    "sugar": 200,
    "salt": 292,

    "dal": 200,
    "lentils": 200,
    "chana dal": 200,
    "moong dal": 200,
    "urad dal": 200,
    "rajma": 180,

    "peas": 145,
    "corn": 145,

    "coconut": 80,

    "milk": 240,
    "curd": 245,
    "cream": 240,

    "oil": 218,
    "ghee": 220,

    "chopped onion": 160,
    "onion": 160,

    "tomato": 180,
    "carrot": 128,
    "potato": 150,

    "spinach": 30,
    "coriander": 16,
    "coriander leaves": 16
}

# ================================================================
# DETERMINE INGREDIENT BASE NAME
# ================================================================

def base_ingredient(text):

    text = normalize_text(text)

    # Remove measurement section
    text = re.sub(
        r"^\s*[\d\s./-]+",
        "",
        text
    )

    # Remove common units
    text = re.sub(
        r"\b(?:grams?|g|kg|kilograms?|ml|"
        r"cups?|cup|tablespoons?|tbsp|"
        r"teaspoons?|tsp|pieces?|piece)\b",
        " ",
        text
    )

    # Remove preparation words
    words_to_remove = [

        "fresh",
        "chopped",
        "finely",
        "thinly",
        "sliced",
        "diced",
        "grated",
        "washed",
        "peeled",
        "deseeded",
        "crushed",
        "roasted",
        "boiled",
        "cooked",
        "optional",
        "as required",
        "to taste"
    ]

    for word in words_to_remove:

        text = text.replace(
            word,
            " "
        )

    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    # Direct names
    for name in sorted(
        PIECE_WEIGHTS.keys(),
        key=len,
        reverse=True
    ):

        if name in text:

            return name

    return text

# ================================================================
# ESTIMATE GRAMS
# ================================================================

def estimate_grams(ingredient):

    text = normalize_text(
        ingredient
    )

    base = base_ingredient(
        text
    )

    # ------------------------------------------------------------
    # Explicit grams
    # ------------------------------------------------------------

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:grams?|g)\b",
        text
    )

    if match:

        return float(
            match.group(1)
        )

    # ------------------------------------------------------------
    # Kilograms
    # ------------------------------------------------------------

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:kg|kilograms?)\b",
        text
    )

    if match:

        return (
            float(match.group(1))
            * 1000
        )

    # ------------------------------------------------------------
    # Milliliters
    # ------------------------------------------------------------

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:ml|milliliters?)\b",
        text
    )

    if match:

        return float(
            match.group(1)
        )

    # ------------------------------------------------------------
    # TABLESPOON
    # ------------------------------------------------------------

    match = re.search(
        r"(\d+(?:\.\d+)?|\d+\s+\d+/\d+|\d+/\d+)"
        r"\s*(?:tablespoons?|tbsp)\b",
        text
    )

    if match:

        quantity = parse_number(
            match.group(1)
        )

        if quantity is not None:

            # Oil/fat: ~13.6g per tbsp
            if any(
                x in base
                for x in [
                    "oil",
                    "ghee",
                    "butter"
                ]
            ):

                return quantity * 14

            # Honey/syrup
            if any(
                x in base
                for x in [
                    "honey",
                    "syrup"
                ]
            ):

                return quantity * 21

            # General tbsp
            return quantity * 15

    # ------------------------------------------------------------
    # TEASPOON
    # ------------------------------------------------------------

    match = re.search(
        r"(\d+(?:\.\d+)?|\d+\s+\d+/\d+|\d+/\d+)"
        r"\s*(?:teaspoons?|tsp)\b",
        text
    )

    if match:

        quantity = parse_number(
            match.group(1)
        )

        if quantity is not None:

            return quantity * 5

    # ------------------------------------------------------------
    # CUP
    # ------------------------------------------------------------

    match = re.search(
        r"(\d+(?:\.\d+)?|\d+\s+\d+/\d+|\d+/\d+)"
        r"\s*(?:cups?|cup)\b",
        text
    )

    if match:

        quantity = parse_number(
            match.group(1)
        )

        if quantity is not None:

            weight = None

            for key in CUP_WEIGHTS:

                if key in base:

                    weight = CUP_WEIGHTS[key]

                    break

            if weight is None:

                weight = 120

            return quantity * weight

    # ------------------------------------------------------------
    # PIECES / COUNT
    # ------------------------------------------------------------

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:pieces?|piece)\b",
        text
    )

    if match:

        quantity = float(
            match.group(1)
        )

        for key in PIECE_WEIGHTS:

            if key in base:

                return (
                    quantity
                    *
                    PIECE_WEIGHTS[key]
                )

        # Unknown pieces: conservative 30g
        return quantity * 30

    # ------------------------------------------------------------
    # NUMBER WITHOUT UNIT
    # ------------------------------------------------------------

    match = re.match(
        r"^\s*(\d+(?:\.\d+)?)\b",
        text
    )

    if match:

        quantity = float(
            match.group(1)
        )

        for key in PIECE_WEIGHTS:

            if key in base:

                return (
                    quantity
                    *
                    PIECE_WEIGHTS[key]
                )

        # If it says "inch"
        if "inch" in text:

            if "cinnamon" in text:

                return quantity * 1.5

            if "ginger" in text:

                return quantity * 5

            return quantity * 2

        # Conservative generic piece
        return quantity * 30

    # ------------------------------------------------------------
    # "TO TASTE" / "AS REQUIRED"
    # ------------------------------------------------------------

    if (
        "to taste" in text
        or
        "as required" in text
        or
        "as needed" in text
    ):

        if "salt" in base:

            return 2

        if "spice" in base:

            return 2

        if "oil" in base:

            return 5

        return 3

    # ------------------------------------------------------------
    # PINCH
    # ------------------------------------------------------------

    if "pinch" in text:

        return 0.5

    # ------------------------------------------------------------
    # SMALL QUANTITY
    # ------------------------------------------------------------

    if (
        "little" in text
        or
        "small amount" in text
    ):

        return 5

    # ------------------------------------------------------------
    # UNKNOWN
    # ------------------------------------------------------------

    # IMPORTANT:
    # Do NOT use 50g anymore.
    # Use a conservative 5g estimate.

    return 5

# ================================================================
# SPLIT INGREDIENTS
# ================================================================

def split_ingredients(text):

    if pd.isna(text):
        return []

    text = str(text)

    # Most recipes use commas.
    # Also support semicolons and line breaks.

    parts = re.split(
        r"[,;\n]+",
        text
    )

    return [
        x.strip()
        for x in parts
        if x.strip()
    ]

# ================================================================
# CALCULATE INGREDIENT
# ================================================================

def calculate_ingredient(ingredient):

    food = find_food(
        ingredient
    )

    if food is None:

        return None

    grams = estimate_grams(
        ingredient
    )

    if grams <= 0:
        return None

    multiplier = (
        grams / 100
    )

    return {

        "calories":
            food["calories"]
            * multiplier,

        "protein":
            food["protein"]
            * multiplier,

        "carbs":
            food["carbs"]
            * multiplier,

        "fat":
            food["fat"]
            * multiplier,

        "fiber":
            food["fiber"]
            * multiplier,

        "grams":
            grams,

        "matched_name":
            food["original_name"]
    }

# ================================================================
# TEST
# ================================================================

print("\n" + "=" * 75)
print("                    MATCHING TEST")
print("=" * 75)

tests = [

    "2-1 / 2 cups rice - cooked",
    "3 tomatoes",
    "1 onion - thinly sliced",
    "500 grams Chicken",
    "2 tablespoons oil",
    "1 teaspoon cumin seeds",
    "2 cashew nuts",
    "6 Karela",
    "1/2 cup fresh coconut",
    "6 cloves garlic",
    "1 cup curd",
    "1 tablespoon butter"

]

for item in tests:

    food = find_food(
        item
    )

    grams = estimate_grams(
        item
    )

    print("\nIngredient:", item)
    print(
        "Cleaned:",
        normalize_text(item)
    )
    print(
        "Estimated grams:",
        round(grams, 2)
    )

    if food:

        print(
            "MATCH:",
            food["original_name"]
        )

        print(
            "Calories/100g:",
            round(
                food["calories"],
                2
            )
        )

    else:

        print("MATCH: NONE")

# ================================================================
# CALCULATE ALL RECIPES
# ================================================================

print("\n" + "=" * 75)
print("                CALCULATING ALL RECIPES")
print("=" * 75)

results = []

total_occurrences = 0
matched_occurrences = 0
unmatched_occurrences = 0

for index, recipe in recipes.iterrows():

    ingredient_list = split_ingredients(
        recipe[
            recipe_ingredient_col
        ]
    )

    total_calories = 0
    total_protein = 0
    total_carbs = 0
    total_fat = 0
    total_fiber = 0

    matched = 0
    unmatched = 0

    matched_names = []
    unmatched_names = []

    total_occurrences += len(
        ingredient_list
    )

    for ingredient in ingredient_list:

        result = calculate_ingredient(
            ingredient
        )

        if result is None:

            unmatched += 1
            unmatched_occurrences += 1

            unmatched_names.append(
                ingredient
            )

            continue

        matched += 1
        matched_occurrences += 1

        total_calories += result[
            "calories"
        ]

        total_protein += result[
            "protein"
        ]

        total_carbs += result[
            "carbs"
        ]

        total_fat += result[
            "fat"
        ]

        total_fiber += result[
            "fiber"
        ]

        matched_names.append(
            ingredient
        )

    # ------------------------------------------------------------
    # SERVINGS
    # ------------------------------------------------------------

    servings = 1

    if servings_col is not None:

        value = recipe[
            servings_col
        ]

        try:

            if pd.notna(value):

                parsed = float(value)

                if parsed > 0:

                    servings = parsed

        except:

            servings = 1

    # ------------------------------------------------------------
    # PER SERVING
    # ------------------------------------------------------------

    calories_per_serving = (
        total_calories
        /
        servings
    )

    protein_per_serving = (
        total_protein
        /
        servings
    )

    carbs_per_serving = (
        total_carbs
        /
        servings
    )

    fat_per_serving = (
        total_fat
        /
        servings
    )

    fiber_per_serving = (
        total_fiber
        /
        servings
    )

    result = recipe.to_dict()

    result.update({

        "calories_total":
            round(
                total_calories,
                2
            ),

        "protein_total":
            round(
                total_protein,
                2
            ),

        "carbohydrates_total":
            round(
                total_carbs,
                2
            ),

        "fat_total":
            round(
                total_fat,
                2
            ),

        "fiber_total":
            round(
                total_fiber,
                2
            ),

        "calories_per_serving":
            round(
                calories_per_serving,
                2
            ),

        "protein_per_serving":
            round(
                protein_per_serving,
                2
            ),

        "carbohydrates_per_serving":
            round(
                carbs_per_serving,
                2
            ),

        "fat_per_serving":
            round(
                fat_per_serving,
                2
            ),

        "fiber_per_serving":
            round(
                fiber_per_serving,
                2
            ),

        "matched_ingredients":
            matched,

        "unmatched_ingredients":
            unmatched,

        "ingredient_coverage_percent":
            round(
                (
                    matched
                    /
                    len(ingredient_list)
                    *
                    100
                )
                if ingredient_list
                else 0,
                2
            ),

        "matched_ingredient_list":
            " | ".join(
                matched_names
            ),

        "unmatched_ingredient_list":
            " | ".join(
                unmatched_names
            )
    })

    results.append(result)

    if (
        index == 0
        or
        (index + 1) % 500 == 0
    ):

        print(
            f"Processed {index + 1}/{len(recipes)}"
        )

# ================================================================
# SAVE
# ================================================================

final_df = pd.DataFrame(
    results
)

final_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ================================================================
# REPORT
# ================================================================

coverage = (
    matched_occurrences
    /
    total_occurrences
    *
    100
    if total_occurrences
    else 0
)

print("\n" + "=" * 75)
print("             NUTRITION CALCULATION COMPLETED")
print("=" * 75)

print(
    "\nRecipes processed:",
    len(final_df)
)

print(
    "Nutrition foods:",
    len(nutrition)
)

print(
    "\nTotal ingredient occurrences:",
    total_occurrences
)

print(
    "Matched occurrences:",
    matched_occurrences
)

print(
    "Unmatched occurrences:",
    unmatched_occurrences
)

print(
    f"Ingredient coverage: {coverage:.2f}%"
)

print("\nSaved to:")
print(OUTPUT_FILE)

# ================================================================
# SAMPLE RESULTS
# ================================================================

print("\n" + "=" * 75)
print("                    SAMPLE RESULTS")
print("=" * 75)

columns = []

if recipe_name_col:
    columns.append(recipe_name_col)

if category_col:
    columns.append(category_col)

columns += [

    "calories_per_serving",
    "protein_per_serving",
    "carbohydrates_per_serving",
    "fat_per_serving",
    "fiber_per_serving",
    "matched_ingredients",
    "unmatched_ingredients"
]

print(
    final_df[
        columns
    ]
    .head(15)
    .to_string(index=False)
)

# ================================================================
# AVERAGES
# ================================================================

print("\n" + "=" * 75)
print("                  AVERAGE NUTRITION")
print("=" * 75)

print(
    final_df[
        [
            "calories_per_serving",
            "protein_per_serving",
            "carbohydrates_per_serving",
            "fat_per_serving",
            "fiber_per_serving"
        ]
    ]
    .mean()
    .round(2)
)

# ================================================================
# EXTREME VALUES
# ================================================================

print("\n" + "=" * 75)
print("                  EXTREME VALUES")
print("=" * 75)

if recipe_name_col:

    extreme = (
        final_df
        .sort_values(
            "calories_per_serving",
            ascending=False
        )
        .head(10)
    )

    print(
        extreme[
            [
                recipe_name_col,
                "Food_Category",
                "calories_per_serving",
                "protein_per_serving",
                "fat_per_serving"
            ]
        ]
        .to_string(index=False)
    )

# ================================================================
# DONE
# ================================================================

print("\n" + "=" * 75)
print("                           DONE")
print("=" * 75)

print(
    "\nNext step:"
)

print(
    "Run nutrition validation again."
)