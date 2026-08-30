import os
import json
import random
import pandas as pd
import numpy as np

# ================================================================
# STEP 10 - SMART DAILY MEAL OPTIMIZER
# ================================================================

print("=" * 75)
print("          AI NUTRITION & DIET PLANNING")
print("              SMART MEAL OPTIMIZER")
print("=" * 75)

# ================================================================
# PATHS
# ================================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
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
    "optimized_daily_diet_plan.csv"
)

SUMMARY_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "optimized_diet_summary.json"
)

# ================================================================
# CHECK FILES
# ================================================================

if not os.path.exists(PROFILE_FILE):

    print("\nERROR: user_profile.json not found.")
    print(PROFILE_FILE)
    raise SystemExit(1)

if not os.path.exists(RECIPE_FILE):

    print("\nERROR: recommendation_recipes.csv not found.")
    print(RECIPE_FILE)
    raise SystemExit(1)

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

user = profile["user"]

user_name = user["name"]

food_preference = profile[
    "food_preference"
]

goal = profile[
    "goal"
]["goal"]

targets = profile[
    "nutrition_targets"
]

daily_calories = float(
    targets["daily_calories"]
)

daily_protein = float(
    targets["protein_g"]
)

daily_carbs = float(
    targets["carbohydrates_g"]
)

daily_fat = float(
    targets["fat_g"]
)

meal_targets = profile[
    "meal_calorie_targets"
]

# ================================================================
# REQUIRED COLUMNS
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
    col
    for col in required_columns
    if col not in recipes.columns
]

if missing_columns:

    print("\nERROR: Missing columns:")
    print(missing_columns)

    print("\nAvailable columns:")
    print(recipes.columns.tolist())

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

for col in numeric_columns:

    recipes[col] = pd.to_numeric(
        recipes[col],
        errors="coerce"
    ).fillna(0)

# ================================================================
# REMOVE INVALID RECIPES
# ================================================================

recipes = recipes[
    recipes["calories_per_serving"] > 0
].copy()

recipes = recipes[
    recipes["calories_per_serving"] <= 3000
].copy()

# ================================================================
# STANDARDIZE CATEGORY
# ================================================================

recipes["Food_Category"] = (
    recipes["Food_Category"]
    .fillna("")
    .astype(str)
    .str.strip()
)

# ================================================================
# FOOD PREFERENCE RANKING
# ================================================================
#
# Lower number = stronger preference.
#
# Non-Vegetarian:
#   Non-Vegetarian → Eggetarian → Vegetarian → Vegan
#
# Eggetarian:
#   Eggetarian → Vegetarian → Vegan
#
# Vegetarian:
#   Vegetarian → Vegan
#
# Vegan:
#   Vegan
#
# ================================================================

if food_preference == "Non-Vegetarian":

    category_priority = {

        "Non-Vegetarian": 1,
        "Eggetarian": 2,
        "Vegetarian": 3,
        "Vegan": 4
    }

elif food_preference == "Eggetarian":

    category_priority = {

        "Eggetarian": 1,
        "Vegetarian": 2,
        "Vegan": 3,
        "Non-Vegetarian": 99
    }

elif food_preference == "Vegetarian":

    category_priority = {

        "Vegetarian": 1,
        "Vegan": 2,
        "Eggetarian": 99,
        "Non-Vegetarian": 99
    }

else:

    category_priority = {

        "Vegan": 1,
        "Vegetarian": 99,
        "Eggetarian": 99,
        "Non-Vegetarian": 99
    }

# Keep only permitted categories

allowed_categories = [
    category
    for category, priority
    in category_priority.items()
    if priority < 99
]

recipes = recipes[
    recipes["Food_Category"].isin(
        allowed_categories
    )
].copy()

if len(recipes) == 0:

    print(
        "\nERROR: No recipes available "
        "for this food preference."
    )

    raise SystemExit(1)

print("\n" + "=" * 75)
print("                 FOOD PREFERENCE")
print("=" * 75)

print(
    "Preference:",
    food_preference
)

print(
    "Allowed:",
    ", ".join(allowed_categories)
)

print(
    "Recipes available:",
    len(recipes)
)

# ================================================================
# REMOVE DUPLICATE RECIPE NAMES
# ================================================================

recipes = recipes.drop_duplicates(
    subset=["RecipeName"]
).copy()

# ================================================================
# TARGET MACROS BY MEAL
# ================================================================

def calculate_meal_macro_targets(
    meal_calories
):

    ratio = (
        meal_calories
        /
        max(daily_calories, 1)
    )

    return {

        "calories":
            meal_calories,

        "protein":
            daily_protein * ratio,

        "carbs":
            daily_carbs * ratio,

        "fat":
            daily_fat * ratio
    }

# ================================================================
# RECIPE SCORE
# ================================================================

def recipe_score(
    row,
    target
):

    calories = float(
        row["calories_per_serving"]
    )

    protein = float(
        row["protein_per_serving"]
    )

    carbs = float(
        row["carbohydrates_per_serving"]
    )

    fat = float(
        row["fat_per_serving"]
    )

    # ------------------------------------------------------------
    # Relative errors
    # ------------------------------------------------------------

    calorie_error = (
        abs(
            calories
            -
            target["calories"]
        )
        /
        max(
            target["calories"],
            1
        )
    )

    protein_error = (
        abs(
            protein
            -
            target["protein"]
        )
        /
        max(
            target["protein"],
            1
        )
    )

    carb_error = (
        abs(
            carbs
            -
            target["carbs"]
        )
        /
        max(
            target["carbs"],
            1
        )
    )

    fat_error = (
        abs(
            fat
            -
            target["fat"]
        )
        /
        max(
            target["fat"],
            1
        )
    )

    # ------------------------------------------------------------
    # Goal-specific weights
    # ------------------------------------------------------------

    if goal == "Muscle Gain":

        score = (

            calorie_error * 0.35

            +

            protein_error * 0.40

            +

            carb_error * 0.15

            +

            fat_error * 0.10
        )

    elif goal == "Weight Loss":

        score = (

            calorie_error * 0.40

            +

            protein_error * 0.35

            +

            carb_error * 0.15

            +

            fat_error * 0.10
        )

    else:

        score = (

            calorie_error * 0.40

            +

            protein_error * 0.25

            +

            carb_error * 0.20

            +

            fat_error * 0.15
        )

    # ------------------------------------------------------------
    # Category preference
    # ------------------------------------------------------------

    category = row[
        "Food_Category"
    ]

    priority = category_priority.get(
        category,
        99
    )

    category_bonus = (
        priority - 1
    ) * 0.03

    score += category_bonus

    return score

# ================================================================
# SELECT BEST COMBINATION FOR A MEAL
# ================================================================

def optimize_meal(
    meal_name,
    meal_calorie_target,
    meal_pool,
    used_recipes
):

    target = calculate_meal_macro_targets(
        meal_calorie_target
    )

    # ------------------------------------------------------------
    # Calculate score for every recipe
    # ------------------------------------------------------------

    pool = meal_pool.copy()

    pool["score"] = pool.apply(
        lambda row:
        recipe_score(
            row,
            target
        ),
        axis=1
    )

    pool = pool.sort_values(
        "score",
        ascending=True
    )

    # ------------------------------------------------------------
    # Candidate pool
    #
    # Keep the best 100 recipes to avoid expensive
    # combinations across thousands of recipes.
    # ------------------------------------------------------------

    candidates = pool.head(
        min(100, len(pool))
    ).copy()

    # Remove already-used recipes

    candidates = candidates[
        ~candidates[
            "RecipeName"
        ].isin(used_recipes)
    ].copy()

    if len(candidates) == 0:

        candidates = pool.head(
            min(100, len(pool))
        ).copy()

    # ============================================================
    # OPTION A - SINGLE RECIPE
    # ============================================================

    best_single = None

    best_single_score = float(
        "inf"
    )

    for _, row in candidates.iterrows():

        score = recipe_score(
            row,
            target
        )

        if score < best_single_score:

            best_single_score = score

            best_single = row

    # ============================================================
    # OPTION B - TWO RECIPE COMBINATION
    # ============================================================

    best_pair = None

    best_pair_score = float(
        "inf"
    )

    candidate_rows = list(
        candidates.iterrows()
    )

    # Limit pair search

    pair_candidates = candidate_rows[
        :50
    ]

    for i in range(
        len(pair_candidates)
    ):

        _, first = pair_candidates[i]

        for j in range(
            i + 1,
            len(pair_candidates)
        ):

            _, second = pair_candidates[j]

            calories = (
                first[
                    "calories_per_serving"
                ]
                +
                second[
                    "calories_per_serving"
                ]
            )

            protein = (
                first[
                    "protein_per_serving"
                ]
                +
                second[
                    "protein_per_serving"
                ]
            )

            carbs = (
                first[
                    "carbohydrates_per_serving"
                ]
                +
                second[
                    "carbohydrates_per_serving"
                ]
            )

            fat = (
                first[
                    "fat_per_serving"
                ]
                +
                second[
                    "fat_per_serving"
                ]
            )

            calorie_error = (
                abs(
                    calories
                    -
                    target["calories"]
                )
                /
                max(
                    target["calories"],
                    1
                )
            )

            protein_error = (
                abs(
                    protein
                    -
                    target["protein"]
                )
                /
                max(
                    target["protein"],
                    1
                )
            )

            carb_error = (
                abs(
                    carbs
                    -
                    target["carbs"]
                )
                /
                max(
                    target["carbs"],
                    1
                )
            )

            fat_error = (
                abs(
                    fat
                    -
                    target["fat"]
                )
                /
                max(
                    target["fat"],
                    1
                )
            )

            if goal == "Muscle Gain":

                score = (

                    calorie_error * 0.35

                    +

                    protein_error * 0.40

                    +

                    carb_error * 0.15

                    +

                    fat_error * 0.10
                )

            elif goal == "Weight Loss":

                score = (

                    calorie_error * 0.40

                    +

                    protein_error * 0.35

                    +

                    carb_error * 0.15

                    +

                    fat_error * 0.10
                )

            else:

                score = (

                    calorie_error * 0.40

                    +

                    protein_error * 0.25

                    +

                    carb_error * 0.20

                    +

                    fat_error * 0.15
                )

            # Category preference

            priority_1 = category_priority.get(
                first["Food_Category"],
                99
            )

            priority_2 = category_priority.get(
                second["Food_Category"],
                99
            )

            score += (
                max(
                    priority_1 - 1,
                    0
                )
                *
                0.015
            )

            score += (
                max(
                    priority_2 - 1,
                    0
                )
                *
                0.015
            )

            if score < best_pair_score:

                best_pair_score = score

                best_pair = (
                    first,
                    second
                )

    # ============================================================
    # DECIDE SINGLE VS TWO RECIPES
    # ============================================================

    if (
        best_pair is not None
        and
        best_pair_score
        <
        best_single_score
        *
        0.98
    ):

        selected_rows = [
            best_pair[0],
            best_pair[1]
        ]

        selected_score = (
            best_pair_score
        )

    else:

        selected_rows = [
            best_single
        ]

        selected_score = (
            best_single_score
        )

    # ============================================================
    # BUILD MEAL RESULT
    # ============================================================

    meal_calories = 0
    meal_protein = 0
    meal_carbs = 0
    meal_fat = 0
    meal_fiber = 0

    recipe_names = []
    categories = []

    for row in selected_rows:

        if row is None:
            continue

        recipe_names.append(
            row["RecipeName"]
        )

        categories.append(
            row["Food_Category"]
        )

        meal_calories += float(
            row["calories_per_serving"]
        )

        meal_protein += float(
            row["protein_per_serving"]
        )

        meal_carbs += float(
            row["carbohydrates_per_serving"]
        )

        meal_fat += float(
            row["fat_per_serving"]
        )

        meal_fiber += float(
            row["fiber_per_serving"]
        )

    return {

        "Meal":
            meal_name,

        "Recipes":
            " + ".join(recipe_names),

        "Food_Categories":
            " + ".join(categories),

        "Target_Calories":
            round(
                meal_calorie_target,
                2
            ),

        "Calories":
            round(
                meal_calories,
                2
            ),

        "Protein_g":
            round(
                meal_protein,
                2
            ),

        "Carbohydrates_g":
            round(
                meal_carbs,
                2
            ),

        "Fat_g":
            round(
                meal_fat,
                2
            ),

        "Fiber_g":
            round(
                meal_fiber,
                2
            ),

        "Meal_Score":
            round(
                selected_score,
                4
            )
    }

# ================================================================
# GENERATE PLAN
# ================================================================

print("\n" + "=" * 75)
print("                OPTIMIZING DAILY MEALS")
print("=" * 75)

meal_results = []

used_recipes = set()

for meal_name, meal_target in meal_targets.items():

    print(
        f"\nOptimizing {meal_name}..."
    )

    result = optimize_meal(
        meal_name,
        float(meal_target),
        recipes,
        used_recipes
    )

    meal_results.append(
        result
    )

    # Track recipes already used

    for recipe_name in result[
        "Recipes"
    ].split(" + "):

        used_recipes.add(
            recipe_name
        )

    print(
        "Selected:",
        result["Recipes"]
    )

    print(
        f"Calories: {result['Calories']:.2f}"
    )

    print(
        f"Protein: {result['Protein_g']:.2f} g"
    )

# ================================================================
# CREATE DATAFRAME
# ================================================================

plan = pd.DataFrame(
    meal_results
)

# ================================================================
# DAILY TOTALS
# ================================================================

total_calories = plan[
    "Calories"
].sum()

total_protein = plan[
    "Protein_g"
].sum()

total_carbs = plan[
    "Carbohydrates_g"
].sum()

total_fat = plan[
    "Fat_g"
].sum()

total_fiber = plan[
    "Fiber_g"
].sum()

# ================================================================
# DIFFERENCES
# ================================================================

calorie_difference = (
    total_calories
    -
    daily_calories
)

protein_difference = (
    total_protein
    -
    daily_protein
)

carb_difference = (
    total_carbs
    -
    daily_carbs
)

fat_difference = (
    total_fat
    -
    daily_fat
)

# ================================================================
# DAILY ACCURACY
# ================================================================

def percentage_difference(
    actual,
    target
):

    if target == 0:
        return 0

    return (
        abs(actual - target)
        /
        target
        *
        100
    )

calorie_error_percent = (
    percentage_difference(
        total_calories,
        daily_calories
    )
)

protein_error_percent = (
    percentage_difference(
        total_protein,
        daily_protein
    )
)

carb_error_percent = (
    percentage_difference(
        total_carbs,
        daily_carbs
    )
)

fat_error_percent = (
    percentage_difference(
        total_fat,
        daily_fat
    )
)

# ================================================================
# DISPLAY FINAL PLAN
# ================================================================

print("\n" + "=" * 75)
print("                OPTIMIZED DAILY DIET PLAN")
print("=" * 75)

print(
    plan[
        [
            "Meal",
            "Recipes",
            "Food_Categories",
            "Calories",
            "Protein_g",
            "Carbohydrates_g",
            "Fat_g",
            "Fiber_g"
        ]
    ]
    .to_string(index=False)
)

# ================================================================
# SUMMARY
# ================================================================

print("\n" + "=" * 75)
print("                    DAILY SUMMARY")
print("=" * 75)

print(
    f"\nTarget Calories : "
    f"{daily_calories:.2f} kcal"
)

print(
    f"Actual Calories : "
    f"{total_calories:.2f} kcal"
)

print(
    f"Difference      : "
    f"{calorie_difference:+.2f} kcal"
)

print(
    f"Accuracy Error  : "
    f"{calorie_error_percent:.2f}%"
)

print(
    f"\nTarget Protein  : "
    f"{daily_protein:.2f} g"
)

print(
    f"Actual Protein  : "
    f"{total_protein:.2f} g"
)

print(
    f"Difference      : "
    f"{protein_difference:+.2f} g"
)

print(
    f"Accuracy Error  : "
    f"{protein_error_percent:.2f}%"
)

print(
    f"\nTarget Carbs    : "
    f"{daily_carbs:.2f} g"
)

print(
    f"Actual Carbs    : "
    f"{total_carbs:.2f} g"
)

print(
    f"Difference      : "
    f"{carb_difference:+.2f} g"
)

print(
    f"Accuracy Error  : "
    f"{carb_error_percent:.2f}%"
)

print(
    f"\nTarget Fat      : "
    f"{daily_fat:.2f} g"
)

print(
    f"Actual Fat      : "
    f"{total_fat:.2f} g"
)

print(
    f"Difference      : "
    f"{fat_difference:+.2f} g"
)

print(
    f"Accuracy Error  : "
    f"{fat_error_percent:.2f}%"
)

print(
    f"\nTotal Fiber     : "
    f"{total_fiber:.2f} g"
)

# ================================================================
# SAVE PLAN
# ================================================================

plan.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ================================================================
# SAVE SUMMARY JSON
# ================================================================

summary = {

    "user": user_name,

    "goal": goal,

    "food_preference":
        food_preference,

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
            )
    },

    "daily_actual": {

        "calories":
            round(
                total_calories,
                2
            ),

        "protein_g":
            round(
                total_protein,
                2
            ),

        "carbohydrates_g":
            round(
                total_carbs,
                2
            ),

        "fat_g":
            round(
                total_fat,
                2
            ),

        "fiber_g":
            round(
                total_fiber,
                2
            )
    },

    "differences": {

        "calories":
            round(
                calorie_difference,
                2
            ),

        "protein_g":
            round(
                protein_difference,
                2
            ),

        "carbohydrates_g":
            round(
                carb_difference,
                2
            ),

        "fat_g":
            round(
                fat_difference,
                2
            )
    },

    "accuracy": {

        "calorie_error_percent":
            round(
                calorie_error_percent,
                2
            ),

        "protein_error_percent":
            round(
                protein_error_percent,
                2
            ),

        "carb_error_percent":
            round(
                carb_error_percent,
                2
            ),

        "fat_error_percent":
            round(
                fat_error_percent,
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

print("\n" + "=" * 75)
print("                           DONE")
print("=" * 75)

print(
    "\nOptimized plan saved to:"
)

print(
    OUTPUT_FILE
)

print(
    "\nSummary saved to:"
)

print(
    SUMMARY_FILE
)

print("\nNext step:")

print(
    "Build the web interface for the nutrition planner."
)