
# ================================================================
# RICE NUTRITION BY PORTION
# ================================================================

def calculate_white_rice_nutrition(rice_g):
    """Calculate cooked white-rice nutrition from the 100 g reference."""
    rice_g = max(0.0, float(rice_g))
    factor = rice_g / 100.0

    return {
        "calories": WHITE_RICE_CALORIES_PER_100G * factor,
        "protein": WHITE_RICE_PROTEIN_PER_100G * factor,
        "carbohydrates": WHITE_RICE_CARBS_PER_100G * factor,
        "fat": WHITE_RICE_FAT_PER_100G * factor,
        "fiber": WHITE_RICE_FIBER_PER_100G * factor,
    }


import os
import json
import re
import pandas as pd

# ================================================================
# COOKED WHITE RICE REFERENCE
# User-provided reference: 500 g cooked white rice
# 645 kcal, 89 g carbs, 9 g protein, 2 g fat.
# ================================================================

WHITE_RICE_CALORIES_PER_100G = 129.0
WHITE_RICE_PROTEIN_PER_100G = 1.8
WHITE_RICE_CARBS_PER_100G = 17.8
WHITE_RICE_FAT_PER_100G = 0.4
WHITE_RICE_FIBER_PER_100G = 0.0

# Rice is handled by weight (grams), not by assuming
# 750 ml equals 750 g.


# STEP 11 - 7 DAY INDIAN WEEKLY MEAL OPTIMIZER
# ================================================================

print("=" * 78)
print("          AI NUTRITION & DIET PLANNING")
print("             7-DAY INDIAN MEAL OPTIMIZER")
print("=" * 78)

# ================================================================
# PATHS
# ================================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

PROFILE_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "user_profile.json"
)

RECIPE_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "recommendation_recipes.csv"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "weekly_diet_plan.csv"
)

SUMMARY_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "weekly_diet_summary.json"
)

# ================================================================
# CHECK FILES
# ================================================================

print("\nChecking required files...")

if not os.path.exists(PROFILE_FILE):

    print("\nERROR: user_profile.json not found:")
    print(PROFILE_FILE)

    raise SystemExit(1)

if not os.path.exists(RECIPE_FILE):

    print("\nERROR: recommendation_recipes.csv not found:")
    print(RECIPE_FILE)

    raise SystemExit(1)

print("Required files found.")

# ================================================================
# LOAD USER PROFILE
# ================================================================

print("\nLoading user profile...")

with open(
    PROFILE_FILE,
    "r",
    encoding="utf-8"
) as file:

    profile = json.load(file)

# ================================================================
# LOAD RECIPE DATABASE
# ================================================================

print("Loading recommendation database...")

recipes = pd.read_csv(
    RECIPE_FILE,
    encoding="utf-8-sig"
)

print(
    "Recipes loaded:",
    len(recipes)
)

# ================================================================
# USER INFORMATION
# ================================================================

user_name = profile[
    "user"
]["name"]

food_preference = profile[
    "food_preference"
]

# ================================================================
# NON-VEGETARIAN FOOD PREFERENCES
# ================================================================

nonveg_preferences = profile.get(
    "nonveg_preferences",
    []
)

if not isinstance(
    nonveg_preferences,
    list
):

    nonveg_preferences = []

print(
    "Non-Veg preferences:",
    nonveg_preferences
)

goal = profile[
    "goal"
]["goal"]

nutrition_targets = profile[
    "nutrition_targets"
]

daily_calories = float(
    nutrition_targets[
        "daily_calories"
    ]
)

daily_protein = float(
    nutrition_targets[
        "protein_g"
    ]
)

daily_carbs = float(
    nutrition_targets[
        "carbohydrates_g"
    ]
)

daily_fat = float(
    nutrition_targets.get(
        "fat_g",
        nutrition_targets.get(
            "fat",
            nutrition_targets.get(
                "fat_per_day",
                0
            )
        )
    )
)

# ================================================================
# DAILY FIBER TARGET
# ================================================================
# Fiber target is set at 14 g per 1,000 kcal.
# This keeps the target proportional to the user's calorie needs.

daily_fiber = float(
    nutrition_targets.get(
        "fiber_g",
        daily_calories * 14.0 / 1000.0
    )
)

daily_fiber = round(
    daily_fiber,
    2
)

# Keep the calculated/loaded target in the profile so the
# Streamlit application can display it on the Nutrition Targets page.
nutrition_targets["fiber_g"] = daily_fiber

try:
    with open(
        PROFILE_FILE,
        "w",
        encoding="utf-8"
    ) as profile_file:

        json.dump(
            profile,
            profile_file,
            indent=4,
            ensure_ascii=False
        )

except Exception as profile_error:

    print(
        "WARNING: Could not update fiber target in profile:",
        profile_error
    )

meal_targets = profile.get(
    "meal_calorie_targets",
    {}
)

# ================================================================
# MEALS PER DAY - DYNAMIC
# ================================================================

meals_per_day = int(
    profile.get(
        "meals_per_day",
        4
    )
)

if meals_per_day not in [3, 4, 5]:
    meals_per_day = 4

if meals_per_day == 3:

    meal_names = [
        "Breakfast",
        "Lunch",
        "Dinner"
    ]

elif meals_per_day == 4:

    meal_names = [
        "Breakfast",
        "Lunch",
        "Snack",
        "Dinner"
    ]

else:

    meal_names = [
        "Breakfast",
        "Morning Snack",
        "Lunch",
        "Evening Snack",
        "Dinner"
    ]

# Calories are distributed according to the number of meals.
meal_percentages = {

    3: {
        "Breakfast": 0.30,
        "Lunch": 0.40,
        "Dinner": 0.30
    },

    4: {
        "Breakfast": 0.25,
        "Lunch": 0.35,
        "Snack": 0.15,
        "Dinner": 0.25
    },

    5: {
        "Breakfast": 0.25,
        "Morning Snack": 0.10,
        "Lunch": 0.30,
        "Evening Snack": 0.10,
        "Dinner": 0.25
    }
}

dynamic_meal_targets = {}

for meal in meal_names:

    dynamic_meal_targets[meal] = round(
        daily_calories
        * meal_percentages[meals_per_day][meal],
        2
    )

print(
    f"Meals per day requested: {meals_per_day}"
)

print(
    "Meal slots:",
    ", ".join(meal_names)
)

print("\nDynamic meal calorie targets:")

for meal, calories in dynamic_meal_targets.items():

    print(
        f"{meal:<18} {calories:.2f} kcal"
    )

# ================================================================
# DISPLAY USER TARGETS
# ================================================================

print("\n" + "=" * 78)
print("                    USER TARGET")
print("=" * 78)

print(
    "Name:",
    user_name
)

print(
    "Goal:",
    goal
)

print(
    "Food preference:",
    food_preference
)

if food_preference == "Non-Vegetarian":

    print(
        "Non-Veg preferences:",
        ", ".join(nonveg_preferences)
        if nonveg_preferences
        else "Not specified"
    )

print(
    f"Daily calories: {daily_calories:.2f} kcal"
)

print(
    f"Protein: {daily_protein:.2f} g"
)

print(
    f"Carbohydrates: {daily_carbs:.2f} g"
)

print(
    f"Fat: {daily_fat:.2f} g"
)

print(
    f"Fiber: {daily_fiber:.2f} g"
)

# ================================================================
# REQUIRED RECIPE COLUMNS
# ================================================================

required_columns = [

    "RecipeName",

    "Food_Category",

    "calories_per_serving",

    "protein_per_serving",

    "carbohydrates_per_serving",

    "fat_per_serving",

    "fiber_per_serving"
]

missing_columns = [

    column

    for column in required_columns

    if column not in recipes.columns
]

if missing_columns:

    print("\nERROR: Required columns are missing:")

    for column in missing_columns:

        print(
            " -",
            column
        )

    print("\nAvailable columns:")

    print(
        recipes.columns.tolist()
    )

    raise SystemExit(1)

# ================================================================
# CLEAN NUMERIC DATA
# ================================================================

numeric_columns = [

    "calories_per_serving",

    "protein_per_serving",

    "carbohydrates_per_serving",

    "fat_per_serving",

    "fiber_per_serving"
]

for column in numeric_columns:

    recipes[column] = pd.to_numeric(
        recipes[column],
        errors="coerce"
    ).fillna(0)

# ================================================================
# REMOVE INVALID RECIPES
# ================================================================

before_filter = len(
    recipes
)

recipes = recipes[
    recipes[
        "calories_per_serving"
    ] > 0
].copy()

recipes = recipes[
    recipes[
        "calories_per_serving"
    ] <= 3000
].copy()

print("\nInvalid recipes removed:")

print(
    before_filter - len(recipes)
)

# ================================================================
# CLEAN FOOD CATEGORY
# ================================================================

recipes[
    "Food_Category"
] = (

    recipes[
        "Food_Category"
    ]

    .fillna("")

    .astype(str)

    .str.strip()
)

# ================================================================
# NON-VEG TYPE DETECTION
# ================================================================

def get_nonveg_type(
    recipe_name
):

    text = str(
        recipe_name
    ).lower()

    # ------------------------------------------------------------
    # CHICKEN
    # ------------------------------------------------------------

    chicken_words = [

        "chicken"
    ]

    for word in chicken_words:

        if word in text:

            return "Chicken"

    # ------------------------------------------------------------
    # MUTTON / GOAT / LAMB
    # ------------------------------------------------------------

    mutton_words = [

        "mutton",

        "gosht",

        "lamb",

        "goat",

        "keema"
    ]

    for word in mutton_words:

        if word in text:

            return "Mutton"

    # ------------------------------------------------------------
    # PRAWNS / SEAFOOD
    # ------------------------------------------------------------

    prawn_words = [

        "prawn",

        "prawns",

        "shrimp",

        "seafood"
    ]

    for word in prawn_words:

        if word in text:

            return "Prawns/Seafood"

    # ------------------------------------------------------------
    # FISH
    # ------------------------------------------------------------

    fish_words = [

        "fish",

        "salmon",

        "tuna",

        "sardine",

        "sardines",

        "pomfret",

        "rohu",

        "mackerel",

        "hilsa",

        "katla",

        "surmai",

        "tilapia",

        "anchovy"
    ]

    for word in fish_words:

        if word in text:

            return "Fish"

    return None

# ================================================================
# FOOD PREFERENCE FILTER
# ================================================================

print("\n" + "=" * 78)
print("                 FOOD PREFERENCE")
print("=" * 78)

if food_preference == "Vegan":

    allowed_categories = [
        "Vegan"
    ]

elif food_preference == "Vegetarian":

    allowed_categories = [
        "Vegetarian",
        "Vegan"
    ]

elif food_preference == "Eggetarian":

    allowed_categories = [
        "Eggetarian",
        "Vegetarian",
        "Vegan"
    ]

elif food_preference == "Non-Vegetarian":

    # ------------------------------------------------------------
    # Non-Veg users can receive:
    #
    # Non-Vegetarian
    # Eggetarian
    # Vegetarian
    # Vegan
    #
    # The specific Non-Veg type is enforced separately below.
    # ------------------------------------------------------------

    allowed_categories = [
        "Non-Vegetarian",
        "Eggetarian",
        "Vegetarian",
        "Vegan"
    ]

else:

    allowed_categories = [
        food_preference
    ]

print(
    "Allowed categories:",
    ", ".join(
        allowed_categories
    )
)

recipes = recipes[
    recipes[
        "Food_Category"
    ].isin(
        allowed_categories
    )
].copy()

print(
    "Recipes after food filter:",
    len(recipes)
)

if len(recipes) == 0:

    print(
        "\nERROR: No recipes available "
        "for this food preference."
    )

    raise SystemExit(1)

# ================================================================
# APPLY SPECIFIC NON-VEG PREFERENCE
# ================================================================

if food_preference == "Non-Vegetarian":

    print("\n" + "=" * 78)
    print("              NON-VEG PREFERENCE FILTER")
    print("=" * 78)

    # ------------------------------------------------------------
    # If user selected specific preferences
    # ------------------------------------------------------------

    if nonveg_preferences:

        print(
            "Selected Non-Veg foods:"
        )

        for preference in nonveg_preferences:

            print(
                " -",
                preference
            )

        def keep_nonveg_recipe(
            row
        ):

            category = str(
                row[
                    "Food_Category"
                ]
            ).strip()

            recipe_name = row[
                "RecipeName"
            ]

            # ----------------------------------------------------
            # Vegetarian recipes remain available
            # ----------------------------------------------------

            if category == "Vegetarian":

                return True

            # ----------------------------------------------------
            # Vegan recipes remain available
            # ----------------------------------------------------

            if category == "Vegan":

                return True

            # ----------------------------------------------------
            # Eggetarian recipes remain available
            # ----------------------------------------------------

            if category == "Eggetarian":

                return True

            # ----------------------------------------------------
            # Non-Vegetarian recipes
            # ----------------------------------------------------

            if category == "Non-Vegetarian":

                recipe_type = get_nonveg_type(
                    recipe_name
                )

                # ------------------------------------------------
                # When the user selects specific Non-Veg foods,
                # UNKNOWN Non-Veg recipes are NOT allowed.
                # Otherwise a selected Chicken user could receive
                # an unrelated meat/fish recipe.
                # ------------------------------------------------

                if recipe_type is None:

                    return False

                # ------------------------------------------------
                # Keep ONLY the selected Non-Veg types.
                # Example:
                #   Chicken -> Chicken recipes only
                #   Mutton  -> Mutton recipes only
                #   Fish    -> Fish recipes only
                #   Prawns/Seafood -> seafood recipes only
                #   multiple selections -> union of those types
                # ------------------------------------------------

                return recipe_type in nonveg_preferences

            return False

        recipes = recipes[
            recipes.apply(
                keep_nonveg_recipe,
                axis=1
            )
        ].copy()

        # --------------------------------------------------------
        # Verify that selected Non-Veg recipes really match the
        # user's selected types.
        # --------------------------------------------------------

        nonveg_check = recipes[
            recipes["Food_Category"] == "Non-Vegetarian"
        ].copy()

        detected_types = sorted(
            set(
                nonveg_check["RecipeName"].map(
                    get_nonveg_type
                ).dropna()
            )
        )

        print(
            "Selected Non-Veg types:",
            ", ".join(nonveg_preferences)
        )

        print(
            "Non-Veg recipe types available after filter:",
            ", ".join(detected_types)
            if detected_types
            else "NONE"
        )

    else:

        print(
            "No specific Non-Veg preference selected."
        )

        print(
            "All Non-Veg types are allowed."
        )

    print(
        "\nRecipes after Non-Veg preference filter:",
        len(recipes)
    )

    if len(recipes) == 0:

        print(
            "\nERROR: No recipes match the selected "
            "Non-Veg preferences."
        )

        print(
            "Selected:",
            nonveg_preferences
        )

        raise SystemExit(1)

# ================================================================
# REMOVE DUPLICATE RECIPES
# ================================================================

recipes = recipes.drop_duplicates(
    subset=[
        "RecipeName"
    ]
).copy()

print(
    "Unique recipes:",
    len(recipes)
)

# ================================================================
# MEAL TYPE KEYWORDS
# ================================================================

BREAKFAST_KEYWORDS = [

    "breakfast",

    "idli",
    "dosa",
    "uttapam",
    "upma",
    "poha",
    "pancake",
    "pancakes",
    "paratha",
    "thepla",
    "puri",
    "pongal",
    "appe",
    "appam",
    "adai",
    "pesarattu",
    "cheela",
    "chilla",
    "sandwich",
    "toast",
    "oats",
    "omelette",
    "omelet",
    "muesli",
    "paniyaram",
    "sabudana khichdi",
    "rava idli",
    "vada"
]

SNACK_KEYWORDS = [

    "snack",

    "pakora",
    "pakoda",
    "samosa",
    "cutlet",
    "kebab",
    "kabab",
    "bonda",
    "fritter",
    "murukku",
    "mixture",
    "chivda",
    "chaat",
    "ladoo",
    "laddu",
    "barfi",
    "halwa",
    "cookie",
    "cookies",
    "biscuit",
    "brownie",
    "cake",
    "momo",
    "momos",
    "dumpling",
    "roll",
    "fries",
    "tikki",
    "pakodas"
]

MAIN_MEAL_KEYWORDS = [

    "curry",
    "masala",
    "korma",
    "kurma",
    "biryani",
    "pulao",
    "pulav",
    "rice",
    "dal",
    "dhal",
    "sambar",
    "rasam",
    "sabzi",
    "subzi",
    "kootu",
    "stew",
    "roast",
    "gravy",
    "kofta",
    "paneer",
    "chicken",
    "mutton",
    "fish",
    "prawn",
    "prawns",
    "shrimp",
    "egg curry",
    "meat",
    "keema",
    "lamb",
    "gosht",
    "vegetable curry",
    "kurma"
]

# ================================================================
# MEAL TYPE CLASSIFICATION
# ================================================================

def classify_meal_type(
    recipe_name
):

    text = str(
        recipe_name
    ).lower()

    # Strong breakfast indicators

    for keyword in BREAKFAST_KEYWORDS:

        if keyword in text:

            return "Breakfast"

    # Strong snack indicators

    for keyword in SNACK_KEYWORDS:

        if keyword in text:

            return "Snack"

    # Main meal indicators

    for keyword in MAIN_MEAL_KEYWORDS:

        if keyword in text:

            return "Lunch"

    # Default

    return "Lunch"


recipes[
    "Meal_Type"
] = recipes[
    "RecipeName"
].apply(
    classify_meal_type
)

# ================================================================
# REGION CLASSIFICATION
# ================================================================

REGIONAL_KEYWORDS = {

    "South Indian": [

        "south indian",

        "andhra",

        "telangana",

        "tamil",

        "tamil nadu",

        "kerala",

        "karnataka",

        "udupi",

        "chettinad",

        "hyderabadi",

        "mysore",

        "mangalore",

        "konkan"
    ],

    "North Indian": [

        "north indian",

        "punjabi",

        "delhi",

        "rajasthani",

        "lucknow",

        "awadhi",

        "mughlai",

        "uttar pradesh",

        "bengali",

        "bengal",

        "himachali",

        "kashmiri"
    ],

    "Western Indian": [

        "maharashtrian",

        "gujarati",

        "goan",

        "kolhapuri",

        "mumbai"
    ]
}


def detect_region(
    recipe_name
):

    text = str(
        recipe_name
    ).lower()

    for region, keywords in REGIONAL_KEYWORDS.items():

        for keyword in keywords:

            if keyword in text:

                return region

    return "Indian General"


recipes[
    "Region"
] = recipes[
    "RecipeName"
].apply(
    detect_region
)

# ================================================================
# VERIFY GENERATED COLUMNS
# ================================================================

print("\n" + "=" * 78)
print("              GENERATED RECIPE INFORMATION")
print("=" * 78)

print(
    "Meal_Type column:",
    "Meal_Type" in recipes.columns
)

print(
    "Region column:",
    "Region" in recipes.columns
)

print("\nMeal distribution:")

print(
    recipes[
        "Meal_Type"
    ].value_counts()
)

print("\nRegion distribution:")

print(
    recipes[
        "Region"
    ].value_counts()
)

# ================================================================
# CREATE MEAL POOLS
# ================================================================

breakfast_pool = recipes[
    recipes[
        "Meal_Type"
    ]
    ==
    "Breakfast"
].copy()

lunch_pool = recipes[
    recipes[
        "Meal_Type"
    ]
    ==
    "Lunch"
].copy()

snack_pool = recipes[
    recipes[
        "Meal_Type"
    ]
    ==
    "Snack"
].copy()

# Dinner uses main meal recipes.

dinner_pool = recipes[
    recipes[
        "Meal_Type"
    ]
    ==
    "Lunch"
].copy()

# ================================================================
# FALLBACK
# ================================================================

if len(
    breakfast_pool
) < 20:

    print(
        "\nBreakfast pool too small."
    )

    print(
        "Using complete recipe database."
    )

    breakfast_pool = recipes.copy()

if len(
    lunch_pool
) < 20:

    print(
        "\nLunch pool too small."
    )

    print(
        "Using complete recipe database."
    )

    lunch_pool = recipes.copy()

if len(
    snack_pool
) < 20:

    print(
        "\nSnack pool too small."
    )

    print(
        "Using complete recipe database."
    )

    snack_pool = recipes.copy()

if len(
    dinner_pool
) < 20:

    print(
        "\nDinner pool too small."
    )

    print(
        "Using complete recipe database."
    )

    dinner_pool = recipes.copy()

meal_pools = {

    "Breakfast":
        breakfast_pool,

    "Lunch":
        lunch_pool,

    "Snack":
        snack_pool,

    "Morning Snack":
        snack_pool,

    "Evening Snack":
        snack_pool,

    "Dinner":
        dinner_pool
}

print("\nMeal pools:")

for meal, pool in meal_pools.items():

    print(
        f"{meal:<12}: {len(pool)} recipes"
    )

# ================================================================
# SIMILARITY FUNCTIONS
# ================================================================

STOP_WORDS = {

    "recipe",
    "style",
    "homemade",
    "indian",
    "easy",
    "healthy",
    "delicious",
    "classic",
    "traditional",
    "with",
    "and",
    "the",
    "in",
    "of",
    "for",
    "using"
}


def tokenize_recipe_name(
    name
):

    text = str(
        name
    ).lower()

    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text
    )

    words = text.split()

    cleaned = set()

    for word in words:

        if word not in STOP_WORDS:

            cleaned.add(
                word
            )

    return cleaned


def calculate_similarity(
    current_name,
    previous_names
):

    current_words = tokenize_recipe_name(
        current_name
    )

    if not current_words:

        return 0.0

    maximum_similarity = 0.0

    for previous_name in previous_names:

        previous_words = tokenize_recipe_name(
            previous_name
        )

        if not previous_words:

            continue

        intersection = (
            current_words
            &
            previous_words
        )

        union = (
            current_words
            |
            previous_words
        )

        if len(union) == 0:

            continue

        similarity = (
            len(intersection)
            /
            len(union)
        )

        maximum_similarity = max(
            maximum_similarity,
            similarity
        )

    return maximum_similarity

# ================================================================
# NUTRITION SCORE
# ================================================================

def calculate_nutrition_score(
    row,
    calorie_target,
    protein_target,
    carb_target,
    fat_target
):

    calories = float(
        row[
            "calories_per_serving"
        ]
    )

    protein = float(
        row[
            "protein_per_serving"
        ]
    )

    carbs = float(
        row[
            "carbohydrates_per_serving"
        ]
    )

    fat = float(
        row[
            "fat_per_serving"
        ]
    )

    calorie_error = (

        abs(
            calories
            -
            calorie_target
        )

        /

        max(
            calorie_target,
            1
        )
    )

    protein_error = (

        abs(
            protein
            -
            protein_target
        )

        /

        max(
            protein_target,
            1
        )
    )

    carb_error = (

        abs(
            carbs
            -
            carb_target
        )

        /

        max(
            carb_target,
            1
        )
    )

    fat_error = (

        abs(
            fat
            -
            fat_target
        )

        /

        max(
            fat_target,
            1
        )
    )

    # ------------------------------------------------------------
    # MUSCLE GAIN
    # ------------------------------------------------------------

    if goal == "Muscle Gain":

        score = (

            calorie_error
            *
            0.35

            +

            protein_error
            *
            0.40

            +

            carb_error
            *
            0.15

            +

            fat_error
            *
            0.10
        )

    # ------------------------------------------------------------
    # WEIGHT LOSS
    # ------------------------------------------------------------

    elif goal == "Weight Loss":

        score = (

            calorie_error
            *
            0.40

            +

            protein_error
            *
            0.35

            +

            carb_error
            *
            0.15

            +

            fat_error
            *
            0.10
        )

    # ------------------------------------------------------------
    # MAINTENANCE
    # ------------------------------------------------------------

    else:

        score = (

            calorie_error
            *
            0.40

            +

            protein_error
            *
            0.25

            +

            carb_error
            *
            0.20

            +

            fat_error
            *
            0.15
        )

    return score

# ================================================================
# DAILY FOOD-CATEGORY PLAN
# ================================================================
# The user's food preference determines EXACTLY how many meals of
# each food category are generated every day.
#
# Non-Vegetarian:
#   3 meals -> 1 Non-Veg + 1 Egg + 1 Vegetarian/Vegan
#   4 meals -> 2 Non-Veg + 1 Egg + 1 Vegetarian/Vegan
#   5 meals -> 2 Non-Veg + 2 Egg + 1 Vegetarian/Vegan
#
# Eggetarian:
#   3 meals -> 1 Egg + 2 Vegetarian/Vegan
#   4 meals -> 2 Egg + 2 Vegetarian/Vegan
#   5 meals -> 3 Egg + 2 Vegetarian/Vegan
#
# Vegetarian:
#   3 meals -> 2 Vegetarian + 1 Vegan
#   4 meals -> 3 Vegetarian + 1 Vegan
#   5 meals -> 3 Vegetarian + 2 Vegan
#
# Vegan:
#   all meals -> Vegan
# ================================================================

def get_daily_category_plan(preference, meals_count):

    if preference == "Non-Vegetarian":

        if meals_count == 3:
            return [
                "Eggetarian",
                "Non-Vegetarian",
                "Vegetarian_or_Vegan"
            ]

        if meals_count == 4:
            return [
                "Eggetarian",
                "Non-Vegetarian",
                "Vegetarian_or_Vegan",
                "Non-Vegetarian"
            ]

        return [
            "Eggetarian",
            "Vegetarian_or_Vegan",
            "Non-Vegetarian",
            "Eggetarian",
            "Non-Vegetarian"
        ]

    if preference == "Eggetarian":

        if meals_count == 3:
            return [
                "Eggetarian",
                "Vegetarian_or_Vegan",
                "Vegetarian_or_Vegan"
            ]

        if meals_count == 4:
            return [
                "Eggetarian",
                "Vegetarian_or_Vegan",
                "Eggetarian",
                "Vegetarian_or_Vegan"
            ]

        return [
            "Eggetarian",
            "Vegetarian_or_Vegan",
            "Eggetarian",
            "Vegetarian_or_Vegan",
            "Eggetarian"
        ]

    if preference == "Vegetarian":

        if meals_count == 3:
            return [
                "Vegetarian",
                "Vegetarian",
                "Vegan"
            ]

        if meals_count == 4:
            return [
                "Vegetarian",
                "Vegetarian",
                "Vegan",
                "Vegetarian"
            ]

        return [
            "Vegetarian",
            "Vegan",
            "Vegetarian",
            "Vegan",
            "Vegetarian"
        ]

    # Vegan is strict: every meal must be Vegan.
    return [
        "Vegan"
        for _ in range(meals_count)
    ]


def category_pool_for_target(pool, target_category):

    # Non-Veg recipes have already been filtered above to the
    # exact user-selected types (Chicken/Mutton/Fish/Prawns).
    # Therefore this pool must never re-introduce other Non-Veg
    # recipes.

    if target_category == "Vegetarian_or_Vegan":

        return pool[
            pool["Food_Category"].isin(
                [
                    "Vegetarian",
                    "Vegan"
                ]
            )
        ].copy()

    return pool[
        pool["Food_Category"] == target_category
    ].copy()


category_plan = get_daily_category_plan(
    food_preference,
    meals_per_day
)

if len(category_plan) != meals_per_day:

    raise SystemExit(
        "ERROR: Food-category plan does not match "
        "the requested meals per day."
    )

meal_category_targets = dict(
    zip(
        meal_names,
        category_plan
    )
)

print("\nFood-category plan per day:")

for meal, category_target in meal_category_targets.items():

    print(
        f"{meal:<18}: {category_target}"
    )

# ================================================================
# COMPLETE INDIAN MEAL COMPONENTS
# ================================================================
# A curry/gravy is not treated as a complete lunch/dinner by itself.
# For suitable curry/gravy main dishes, cooked white rice is added as
# a meal component and the combined nutrition is optimized.
#
# The user supplied a 750 ml bowl reference of ~1050 kcal, but the
# pasted source also says 130 kcal/100 g and gives macro numbers that
# do not mathematically agree with 1050 kcal. To avoid putting
# contradictory nutrition into the recommendation engine, the
# optimizer uses the consistent 130 kcal/100 g basis below and allows
# the rice portion to vary. The 750 ml / 1050 kcal value is retained
# only as a reference, not as a hard-coded macro profile.
# ================================================================

RICE_REFERENCE_BOWL_ML = 750
RICE_REFERENCE_BOWL_KCAL = 1050.0

# Consistent cooked-white-rice values used by the optimizer.
# Values are per 100 g.
RICE_PER_100G = {
    "calories": 129.0,
    "protein": 1.8,
    "carbs": 17.8,
    "fat": 0.4,
    "fiber": 0.0
}

RICE_PORTIONS_G = [
    100, 150, 200, 250, 300, 350, 400
]

CURRY_MAIN_KEYWORDS = [
    "curry",
    "gravy",
    "korma",
    "kurma",
    "salan",
    "stew",
    "dal",
    "daal",
    "sambar",
    "rajma",
    "chole",
    "chana masala",
    "masala gravy",
    "kofta gravy",
    "vegetable gravy",
    "paneer gravy",
    "egg gravy",
    "chicken gravy",
    "mutton gravy",
    "fish gravy",
    "prawn gravy"
]

COMPLETE_DISH_KEYWORDS = [
    "biryani",
    "pulao",
    "pulav",
    "fried rice",
    "rice bowl",
    "khichdi",
    "khichuri",
    "risotto",
    "noodles",
    "pasta",
    "pizza",
    "sandwich",
    "burger",
    "wrap",
    "roll",
    "kathi roll",
    "dosa",
    "idli",
    "uttapam",
    "upma",
    "poha",
    "pongal",
    "paratha",
    "naan",
    "roti",
    "chapati",
    "thepla",
    "bread",
    "momo",
    "dumpling",
    "cutlet",
    "kebab",
    "pakora",
    "pakoda",
    "samosa",
    "tikki",
    "salad",
    "soup"
]


def is_curry_or_gravy_recipe(recipe_name):
    """
    Detect dishes that should be served with a staple such as rice.
    Complete rice/staple dishes are excluded.
    """
    name = str(recipe_name).strip().lower()

    # Dishes that already contain their staple should NOT receive rice.
    complete_patterns = [
        "biryani", "pulao", "pulav", "fried rice", "jeera rice",
        "lemon rice", "curd rice", "tomato rice", "coconut rice",
        "rice bowl", "khichdi", "khichuri", "risotto",
        "noodles", "pasta", "pizza", "sandwich", "burger", "wrap",
        "roll", "kathi roll", "dosa", "idli", "uttapam", "upma",
        "poha", "pongal", "paratha", "naan", "roti", "chapati",
        "thepla", "bread", "momo", "dumpling", "cutlet", "kebab",
        "pakora", "pakoda", "samosa", "tikki", "salad", "soup"
    ]

    if any(pattern in name for pattern in complete_patterns):
        return False

    curry_patterns = [
        "curry", "gravy", "korma", "kurma", "salan", "stew",
        "masala", "dal", "daal", "sambar", "rajma", "chole",
        "chana masala", "kofta", "makhani", "butter masala",
        "rogan josh", "ghee roast", "chettinad", "vindaloo",
        "nihari", "qorma", "do pyaza", "jhol", "kadhi",
        "sabzi", "subzi", "kootu", "poriyal"
    ]

    return any(pattern in name for pattern in curry_patterns)


def rice_nutrition(rice_g):

    factor = float(rice_g) / 100.0

    return {
        "calories": RICE_PER_100G["calories"] * factor,
        "protein": RICE_PER_100G["protein"] * factor,
        "carbs": RICE_PER_100G["carbs"] * factor,
        "fat": RICE_PER_100G["fat"] * factor,
        "fiber": RICE_PER_100G["fiber"] * factor
    }


def get_complete_meal_option(
    row,
    meal_name,
    target_calories,
    target_protein,
    target_carbs,
    target_fat
):
    """Return the best portion of rice to accompany a curry/gravy.

    Non-curry recipes remain one recipe/one serving.
    """

    base = {
        "rice_g": 0,
        "components": str(row["RecipeName"]),
        "display_name": str(row["RecipeName"]),
        "calories": float(row["calories_per_serving"]),
        "protein": float(row["protein_per_serving"]),
        "carbs": float(row["carbohydrates_per_serving"]),
        "fat": float(row["fat_per_serving"]),
        "fiber": float(row["fiber_per_serving"]),
    }

    # Rice is added to lunch/dinner curry-type dishes only.
    if meal_name not in ["Lunch", "Dinner"]:
        return base

    if not is_curry_or_gravy_recipe(row["RecipeName"]):
        return base

    best = None
    best_score = float("inf")

    for rice_g in RICE_PORTIONS_G:

        rice = rice_nutrition(rice_g)

        calories = base["calories"] + rice["calories"]
        protein = base["protein"] + rice["protein"]
        carbs = base["carbs"] + rice["carbs"]
        fat = base["fat"] + rice["fat"]
        fiber = base["fiber"] + rice["fiber"]

        calorie_error = abs(
            calories - target_calories
        ) / max(target_calories, 1)

        protein_error = abs(
            protein - target_protein
        ) / max(target_protein, 1)

        carb_error = abs(
            carbs - target_carbs
        ) / max(target_carbs, 1)

        fat_error = abs(
            fat - target_fat
        ) / max(target_fat, 1)

        if goal == "Muscle Gain":
            score = (
                calorie_error * 0.35
                + protein_error * 0.40
                + carb_error * 0.15
                + fat_error * 0.10
            )
        elif goal == "Weight Loss":
            score = (
                calorie_error * 0.40
                + protein_error * 0.35
                + carb_error * 0.15
                + fat_error * 0.10
            )
        else:
            score = (
                calorie_error * 0.40
                + protein_error * 0.25
                + carb_error * 0.20
                + fat_error * 0.15
            )

        if score < best_score:
            best_score = score
            best = {
                "rice_g": rice_g,
                "components": (
                    f"{row['RecipeName']} + "
                    f"Cooked White Rice ({rice_g} g)"
                ),
                "display_name": (
                    f"{row['RecipeName']} + "
                    f"Cooked White Rice ({rice_g} g)"
                ),
                "calories": calories,
                "protein": protein,
                "carbs": carbs,
                "fat": fat,
                "fiber": fiber,
                "component_score": best_score
            }

    return best if best is not None else base

# ================================================================
# WEEK CONFIGURATION
# ================================================================

days = [

    "Monday",

    "Tuesday",

    "Wednesday",

    "Thursday",

    "Friday",

    "Saturday",

    "Sunday"
]

# ================================================================
# VARIETY TRACKING
# ================================================================

used_recipes = set()

used_names_by_meal = {
    meal: []
    for meal in meal_names
}

used_regions_by_meal = {
    meal: []
    for meal in meal_names
}

weekly_results = []

# ================================================================
# GENERATE 7-DAY PLAN
# ================================================================

print("\n" + "=" * 78)
print("                  GENERATING 7-DAY PLAN")
print("=" * 78)

for day in days:

    print(
        f"\n{'=' * 15} {day.upper()} {'=' * 15}"
    )

    for meal_name in meal_names:

        # --------------------------------------------------------
        # Get correct pool
        # --------------------------------------------------------

        pool = meal_pools[
            meal_name
        ].copy()

        target_calories = float(
            dynamic_meal_targets[
                meal_name
            ]
        )

        # --------------------------------------------------------
        # ENFORCE DAILY FOOD-CATEGORY TARGET
        # --------------------------------------------------------
        target_category = meal_category_targets[
            meal_name
        ]

        category_pool = category_pool_for_target(
            pool,
            target_category
        )

        if len(category_pool) > 0:

            pool = category_pool

        else:

            print(
                f"WARNING: No recipes available for "
                f"{meal_name} -> {target_category}."
            )

            # Do not silently replace the requested category with
            # an unrelated category unless absolutely necessary.
            fallback_pool = category_pool_for_target(
                recipes,
                target_category
            )

            if len(fallback_pool) > 0:
                pool = fallback_pool
            else:
                print(
                    f"WARNING: Category fallback unavailable for "
                    f"{target_category}. Using allowed recipes."
                )

        # --------------------------------------------------------
        # Calculate meal macro targets
        # --------------------------------------------------------

        calorie_ratio = (

            target_calories

            /

            max(
                daily_calories,
                1
            )
        )

        target_protein = (

            daily_protein
            *
            calorie_ratio
        )

        target_carbs = (

            daily_carbs
            *
            calorie_ratio
        )

        target_fat = (

            daily_fat
            *
            calorie_ratio
        )

        # --------------------------------------------------------
        # Remove recipes already used
        # --------------------------------------------------------

        fresh_pool = pool[
            ~pool[
                "RecipeName"
            ].isin(
                used_recipes
            )
        ].copy()

        # If enough fresh recipes exist,
        # use only fresh recipes.

        if len(
            fresh_pool
        ) >= 10:

            pool = fresh_pool

        # --------------------------------------------------------
        # Nutrition scoring
        # --------------------------------------------------------

        pool[
            "Nutrition_Score"
        ] = pool.apply(

            lambda row:

            calculate_nutrition_score(

                row,

                target_calories,

                target_protein,

                target_carbs,

                target_fat

            ),

            axis=1
        )

        # --------------------------------------------------------
        # Keep best nutrition candidates
        # --------------------------------------------------------

        pool = pool.sort_values(
            "Nutrition_Score",
            ascending=True
        )

        pool = pool.head(
            min(
                100,
                len(pool)
            )
        ).copy()

        # --------------------------------------------------------
        # Variety optimization
        # --------------------------------------------------------

        best_row = None

        best_score = float(
            "inf"
        )

        for _, row in pool.iterrows():

            recipe_name = row[
                "RecipeName"
            ]

            region = row[
                "Region"
            ]

            nutrition_score = float(
                row[
                    "Nutrition_Score"
                ]
            )

            # ----------------------------------------------------
            # Complete-meal optimization
            # ----------------------------------------------------
            complete_meal = get_complete_meal_option(
                row,
                meal_name,
                target_calories,
                target_protein,
                target_carbs,
                target_fat
            )

            combined_score = nutrition_score

            if "component_score" in complete_meal:
                combined_score = float(
                    complete_meal[
                        "component_score"
                    ]
                )

            # ----------------------------------------------------
            # Similar dish penalty
            # ----------------------------------------------------

            similarity = calculate_similarity(

                recipe_name,

                used_names_by_meal[
                    meal_name
                ]
            )

            similarity_penalty = (

                similarity
                *
                0.30
            )

            # ----------------------------------------------------
            # Regional repetition penalty
            # ----------------------------------------------------

            region_count = (

                used_regions_by_meal[
                    meal_name
                ].count(
                    region
                )
            )

            region_penalty = (

                min(
                    region_count,
                    3
                )
                *
                0.04
            )

            # ----------------------------------------------------
            # Final score
            # ----------------------------------------------------

            final_score = (

                combined_score

                +

                similarity_penalty

                +

                region_penalty
            )

            if final_score < best_score:

                best_score = final_score

                best_row = row

        # --------------------------------------------------------
        # Safety check
        # --------------------------------------------------------

        if best_row is None:

            print(
                f"WARNING: Could not select "
                f"a recipe for {meal_name}."
            )

            continue

        # --------------------------------------------------------
        # Extract selected recipe
        # --------------------------------------------------------

        recipe_name = best_row[
            "RecipeName"
        ]

        region = best_row[
            "Region"
        ]

        category = best_row[
            "Food_Category"
        ]

        # --------------------------------------------------------
        # Track recipe
        # --------------------------------------------------------

        used_recipes.add(
            recipe_name
        )

        used_names_by_meal[
            meal_name
        ].append(
            recipe_name
        )

        used_regions_by_meal[
            meal_name
        ].append(
            region
        )

        # --------------------------------------------------------
        # Build the final complete meal
        # --------------------------------------------------------

        final_meal = get_complete_meal_option(
            best_row,
            meal_name,
            target_calories,
            target_protein,
            target_carbs,
            target_fat
        )

        # --------------------------------------------------------
        # COMPLETE MEAL DIAGNOSTIC
        # --------------------------------------------------------

        if final_meal["rice_g"] > 0:
            print(
                f"  Complete meal: {recipe_name} + "
                f"Cooked White Rice ({final_meal['rice_g']} g)"
            )
        else:
            print(
                f"  Complete meal: {recipe_name} "
                f"(no rice component)"
            )

        # --------------------------------------------------------
        # Save meal
        # --------------------------------------------------------

        weekly_results.append({

            "Day":
                day,

            "Meal":
                meal_name,

            "RecipeName":
                final_meal["display_name"],

            "Main_Recipe":
                recipe_name,

            "Meal_Components":
                final_meal["components"],

            "Rice_g":
                final_meal["rice_g"],

            "Food_Category":
                category,

            "Meal_Type":
                best_row[
                    "Meal_Type"
                ],

            "Region":
                region,

            "Target_Calories":
                round(
                    target_calories,
                    2
                ),

            "Calories":
                round(
                    final_meal["calories"],
                    2
                ),

            "Protein_g":
                round(
                    final_meal["protein"],
                    2
                ),

            "Carbohydrates_g":
                round(
                    final_meal["carbs"],
                    2
                ),

            "Fat_g":
                round(
                    final_meal["fat"],
                    2
                ),

            "Fiber_g":
                round(
                    final_meal["fiber"],
                    2
                ),

            "Recommendation_Score":
                round(
                    best_score,
                    4
                )
        })

        if final_meal["rice_g"] > 0:
            print(
                f"{meal_name:<12} -> "
                f"{recipe_name} + "
                f"Cooked White Rice ({final_meal['rice_g']} g)"
            )
        else:
            print(
                f"{meal_name:<12} -> "
                f"{recipe_name}"
            )

# ================================================================
# CREATE WEEKLY DATAFRAME
# ================================================================

if len(
    weekly_results
) == 0:

    print(
        "\nERROR: No meals were generated."
    )

    raise SystemExit(1)

weekly_plan = pd.DataFrame(
    weekly_results
)

# ================================================================
# DAILY SUMMARY
# ================================================================

daily_summary = []

for day in days:

    day_data = weekly_plan[
        weekly_plan[
            "Day"
        ]
        ==
        day
    ]

    calories = day_data[
        "Calories"
    ].sum()

    protein = day_data[
        "Protein_g"
    ].sum()

    carbs = day_data[
        "Carbohydrates_g"
    ].sum()

    fat = day_data[
        "Fat_g"
    ].sum()

    fiber = day_data[
        "Fiber_g"
    ].sum()

    daily_summary.append({

        "Day":
            day,

        "Target_Calories":
            round(
                daily_calories,
                2
            ),

        "Calories":
            round(
                calories,
                2
            ),

        "Calorie_Difference":
            round(
                calories
                -
                daily_calories,
                2
            ),

        "Target_Protein_g":
            round(
                daily_protein,
                2
            ),

        "Protein_g":
            round(
                protein,
                2
            ),

        "Protein_Difference":
            round(
                protein
                -
                daily_protein,
                2
            ),

        "Target_Carbs_g":
            round(
                daily_carbs,
                2
            ),

        "Carbohydrates_g":
            round(
                carbs,
                2
            ),

        "Carb_Difference":
            round(
                carbs
                -
                daily_carbs,
                2
            ),

        "Target_Fat_g":
            round(
                daily_fat,
                2
            ),

        "Fat_g":
            round(
                fat,
                2
            ),

        "Fat_Difference":
            round(
                fat
                -
                daily_fat,
                2
            ),

        "Target_Fiber_g":
            round(
                daily_fiber,
                2
            ),

        "Fiber_g":
            round(
                fiber,
                2
            )
    })

daily_summary_df = pd.DataFrame(
    daily_summary
)

# ================================================================
# WEEKLY TOTALS
# ================================================================

weekly_calories = weekly_plan[
    "Calories"
].sum()

weekly_protein = weekly_plan[
    "Protein_g"
].sum()

weekly_carbs = weekly_plan[
    "Carbohydrates_g"
].sum()

weekly_fat = weekly_plan[
    "Fat_g"
].sum()

weekly_fiber = weekly_plan[
    "Fiber_g"
].sum()

# ================================================================
# WEEKLY TARGETS
# ================================================================

weekly_target_calories = (
    daily_calories
    *
    7
)

weekly_target_protein = (
    daily_protein
    *
    7
)

weekly_target_carbs = (
    daily_carbs
    *
    7
)

weekly_target_fat = (
    daily_fat
    *
    7
)

weekly_target_fiber = (
    daily_fiber
    *
    7
)

# ================================================================
# VARIETY
# ================================================================

total_meals = len(
    weekly_plan
)

unique_recipes = (
    weekly_plan[
        "RecipeName"
    ]
    .nunique()
)

variety_percentage = (

    unique_recipes
    /
    max(
        total_meals,
        1
    )
    *
    100
)

# ================================================================
# DISPLAY 7-DAY PLAN
# ================================================================

print("\n" + "=" * 78)
print("                    7-DAY DIET PLAN")
print("=" * 78)

for day in days:

    print(
        f"\n{'-' * 20} "
        f"{day.upper()} "
        f"{'-' * 20}"
    )

    day_data = weekly_plan[
        weekly_plan[
            "Day"
        ]
        ==
        day
    ]

    print(
        day_data[
            [
                "Meal",
                "RecipeName",
                "Food_Category",
                "Calories",
                "Protein_g",
                "Carbohydrates_g",
                "Fat_g"
            ]
        ].to_string(
            index=False
        )
    )

# ================================================================
# DAILY SUMMARY
# ================================================================

print("\n" + "=" * 78)
print("                  DAILY NUTRITION SUMMARY")
print("=" * 78)

print(
    daily_summary_df.to_string(
        index=False
    )
)

# ================================================================
# WEEKLY SUMMARY
# ================================================================

print("\n" + "=" * 78)
print("                   WEEKLY SUMMARY")
print("=" * 78)

print(
    f"\nWeekly calorie target : "
    f"{weekly_target_calories:.2f} kcal"
)

print(
    f"Weekly calories       : "
    f"{weekly_calories:.2f} kcal"
)

print(
    f"Difference             : "
    f"{weekly_calories - weekly_target_calories:+.2f} kcal"
)

print(
    f"\nWeekly protein target : "
    f"{weekly_target_protein:.2f} g"
)

print(
    f"Weekly protein        : "
    f"{weekly_protein:.2f} g"
)

print(
    f"Difference             : "
    f"{weekly_protein - weekly_target_protein:+.2f} g"
)

print(
    f"\nWeekly carbs target   : "
    f"{weekly_target_carbs:.2f} g"
)

print(
    f"Weekly carbs          : "
    f"{weekly_carbs:.2f} g"
)

print(
    f"Difference             : "
    f"{weekly_carbs - weekly_target_carbs:+.2f} g"
)

print(
    f"\nWeekly fat target     : "
    f"{weekly_target_fat:.2f} g"
)

print(
    f"Weekly fat            : "
    f"{weekly_fat:.2f} g"
)

print(
    f"Difference             : "
    f"{weekly_fat - weekly_target_fat:+.2f} g"
)

print(
    f"\nWeekly fiber target   : "
    f"{weekly_target_fiber:.2f} g"
)

print(
    f"Weekly fiber          : "
    f"{weekly_fiber:.2f} g"
)

print(
    f"Difference             : "
    f"{weekly_fiber - weekly_target_fiber:+.2f} g"
)

print(
    f"\nUnique recipes        : "
    f"{unique_recipes}/{total_meals}"
)

print(
    f"Meal variety          : "
    f"{variety_percentage:.2f}%"
)

# ================================================================
# VALIDATE FOOD-CATEGORY COUNTS
# ================================================================

print("\n" + "=" * 78)
print("                FOOD CATEGORY VALIDATION")
print("=" * 78)

category_validation_passed = True

for day in days:

    day_rows = weekly_plan[
        weekly_plan["Day"] == day
    ]

    counts = day_rows[
        "Food_Category"
    ].value_counts().to_dict()

    print(f"\n{day}:")
    print(
        "  Non-Vegetarian:",
        counts.get("Non-Vegetarian", 0)
    )
    print(
        "  Eggetarian:",
        counts.get("Eggetarian", 0)
    )
    print(
        "  Vegetarian:",
        counts.get("Vegetarian", 0)
    )
    print(
        "  Vegan:",
        counts.get("Vegan", 0)
    )

# ================================================================
# VALIDATE MEALS PER DAY
# ================================================================

expected_total_meals = (
    7 * meals_per_day
)

actual_total_meals = len(
    weekly_plan
)

print("\n" + "=" * 78)
print("                  MEAL COUNT VALIDATION")
print("=" * 78)

print(
    f"Requested meals per day : {meals_per_day}"
)

print(
    f"Expected weekly meals   : {expected_total_meals}"
)

print(
    f"Generated weekly meals  : {actual_total_meals}"
)

if actual_total_meals != expected_total_meals:

    print(
        "WARNING: Generated meal count does not match "
        "the requested meal count."
    )

else:

    print(
        "Meal count validation: PASSED"
    )

# ================================================================
# SAVE WEEKLY PLAN
# ================================================================

weekly_plan.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ================================================================
# SAVE SUMMARY JSON
# ================================================================

summary = {

    "user":
        user_name,

    "goal":
        goal,

    "food_preference":
        food_preference,

    "nonveg_preferences":
        nonveg_preferences,

    "days":
        7,

    "meals_per_day":
        meals_per_day,

    "meal_slots":
        meal_names,

    "total_meals":
        total_meals,

    "unique_recipes":
        unique_recipes,

    "variety_percentage":
        round(
            variety_percentage,
            2
        ),

    "daily_targets": {

        "calories":
            round(
                daily_calories,
                2
            ),

        "protein_g":
            round(
                daily_protein,
                2
            ),

        "carbohydrates_g":
            round(
                daily_carbs,
                2
            ),

        "fat_g":
            round(
                daily_fat,
                2
            ),

        "fiber_g":
            round(
                daily_fiber,
                2
            )
    },

    "weekly_targets": {

        "calories":
            round(
                weekly_target_calories,
                2
            ),

        "protein_g":
            round(
                weekly_target_protein,
                2
            ),

        "carbohydrates_g":
            round(
                weekly_target_carbs,
                2
            ),

        "fat_g":
            round(
                weekly_target_fat,
                2
            ),

        "fiber_g":
            round(
                weekly_target_fiber,
                2
            )
    },

    "weekly_actual": {

        "calories":
            round(
                weekly_calories,
                2
            ),

        "protein_g":
            round(
                weekly_protein,
                2
            ),

        "carbohydrates_g":
            round(
                weekly_carbs,
                2
            ),

        "fat_g":
            round(
                weekly_fat,
                2
            ),

        "fiber_g":
            round(
                weekly_fiber,
                2
            )
    }
}

with open(
    SUMMARY_FILE,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        summary,
        file,
        indent=4,
        ensure_ascii=False
    )

# ================================================================
# FINAL
# ================================================================

print("\n" + "=" * 78)
print("                           DONE")
print("=" * 78)

print(
    "\nWeekly plan saved to:"
)

print(
    OUTPUT_FILE
)

print(
    "\nWeekly summary saved to:"
)

print(
    SUMMARY_FILE
)

print("\nFeatures included:")

print(
    "1. Meal variety"
)

print(
    "2. Indian breakfast/lunch/snack/dinner suitability"
)

print(
    "3. Similar-dish avoidance"
)

print(
    "4. 3/4/5 meals-per-day dynamic generation"
)

print(
    "5. 7-day weekly planning"
)

print(
    "6. Calorie optimization"
)

print(
    "6. Protein/carbohydrate/fat optimization"
)

print(
    "7. Food preference filtering"
)

print(
    "8. Non-Veg food preference filtering"
)

print("\n" + "=" * 78)
print("                    STEP 11 COMPLETED")
print("=" * 78)