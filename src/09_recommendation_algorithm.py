import os
import json
import random
import pandas as pd
import numpy as np

# ================================================================
# STEP 9 - PERSONALIZED RECOMMENDATION ALGORITHM
# ================================================================

print("=" * 75)
print("          AI NUTRITION & DIET PLANNING")
print("             PERSONALIZED RECOMMENDER")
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
    "daily_diet_plan.csv"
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
# LOAD RECIPES
# ================================================================

print("Loading recipe database...")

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

name = user["name"]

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
# DISPLAY USER TARGET
# ================================================================

print("\n" + "=" * 75)
print("                    USER TARGET")
print("=" * 75)

print(
    "\nUser:",
    name
)

print(
    "Goal:",
    goal
)

print(
    "Food preference:",
    food_preference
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

missing = [
    column
    for column in required_columns
    if column not in recipes.columns
]

if missing:

    print("\nERROR: Missing columns:")
    print(missing)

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

for column in numeric_columns:

    recipes[column] = pd.to_numeric(
        recipes[column],
        errors="coerce"
    ).fillna(0)

# ================================================================
# REMOVE INVALID RECIPES
# ================================================================

recipes = recipes[
    recipes["calories_per_serving"] > 0
].copy()

# ================================================================
# FOOD PREFERENCE FILTER
# ================================================================

print("\n" + "=" * 75)
print("                 FOOD PREFERENCE FILTER")
print("=" * 75)

# Standardize categories

recipes["Food_Category"] = (
    recipes["Food_Category"]
    .fillna("")
    .astype(str)
    .str.strip()
)

if food_preference == "Vegan":

    allowed_categories = [
        "Vegan"
    ]

elif food_preference == "Vegetarian":

    # Vegetarian users can eat vegetarian and vegan food.
    allowed_categories = [
        "Vegetarian",
        "Vegan"
    ]

elif food_preference == "Eggetarian":

    # Eggetarian users can eat vegan, vegetarian and egg-based
    # recipes.
    allowed_categories = [
        "Vegan",
        "Vegetarian",
        "Eggetarian"
    ]

elif food_preference == "Non-Vegetarian":

    # Non-vegetarian users can eat all available categories.
    allowed_categories = [
        "Vegan",
        "Vegetarian",
        "Eggetarian",
        "Non-Vegetarian"
    ]

else:

    allowed_categories = [
        food_preference
    ]

filtered = recipes[
    recipes["Food_Category"].isin(
        allowed_categories
    )
].copy()

print(
    "Allowed categories:",
    ", ".join(allowed_categories)
)

print(
    "Recipes after preference filter:",
    len(filtered)
)

if len(filtered) == 0:

    print(
        "\nERROR: No recipes match the food preference."
    )

    raise SystemExit(1)

# ================================================================
# REMOVE EXTREME RECIPES
# ================================================================

filtered = filtered[
    filtered["calories_per_serving"] <= 3000
].copy()

# ================================================================
# RECIPE SCORING FUNCTION
# ================================================================

def calculate_recipe_score(
    row,
    target_calories,
    target_protein,
    target_carbs,
    target_fat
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
    # Avoid division by zero
    # ------------------------------------------------------------

    calorie_difference = (
        abs(
            calories
            -
            target_calories
        )
        /
        max(target_calories, 1)
    )

    protein_difference = (
        abs(
            protein
            -
            target_protein
        )
        /
        max(target_protein, 1)
    )

    carb_difference = (
        abs(
            carbs
            -
            target_carbs
        )
        /
        max(target_carbs, 1)
    )

    fat_difference = (
        abs(
            fat
            -
            target_fat
        )
        /
        max(target_fat, 1)
    )

    # ------------------------------------------------------------
    # Weighted nutrition score
    #
    # Calories are most important.
    # Protein is especially important for muscle gain.
    # ------------------------------------------------------------

    if goal == "Muscle Gain":

        score = (

            calorie_difference * 0.40

            +

            protein_difference * 0.35

            +

            carb_difference * 0.15

            +

            fat_difference * 0.10
        )

    elif goal == "Weight Loss":

        score = (

            calorie_difference * 0.45

            +

            protein_difference * 0.35

            +

            carb_difference * 0.10

            +

            fat_difference * 0.10
        )

    else:

        score = (

            calorie_difference * 0.45

            +

            protein_difference * 0.25

            +

            carb_difference * 0.15

            +

            fat_difference * 0.15
        )

    return score

# ================================================================
# CREATE DAILY PLAN
# ================================================================

print("\n" + "=" * 75)
print("                  GENERATING DAILY PLAN")
print("=" * 75)

meal_results = []

used_recipe_names = set()

# ================================================================
# RECOMMEND EACH MEAL
# ================================================================

for meal_name, meal_calorie_target in meal_targets.items():

    print(
        f"\nSelecting {meal_name}..."
    )

    meal_calorie_target = float(
        meal_calorie_target
    )

    # ------------------------------------------------------------
    # Estimate macro targets for this meal.
    #
    # Based on the percentage of daily calories.
    # ------------------------------------------------------------

    calorie_ratio = (
        meal_calorie_target
        /
        max(daily_calories, 1)
    )

    meal_protein_target = (
        daily_protein
        *
        calorie_ratio
    )

    meal_carbs_target = (
        daily_carbs
        *
        calorie_ratio
    )

    meal_fat_target = (
        daily_fat
        *
        calorie_ratio
    )

    candidates = filtered.copy()

    # ------------------------------------------------------------
    # Score every candidate
    # ------------------------------------------------------------

    candidates["meal_score"] = candidates.apply(

        lambda row:
        calculate_recipe_score(
            row,
            meal_calorie_target,
            meal_protein_target,
            meal_carbs_target,
            meal_fat_target
        ),

        axis=1
    )

    # ------------------------------------------------------------
    # Sort by best score
    # ------------------------------------------------------------

    candidates = candidates.sort_values(
        "meal_score",
        ascending=True
    )

    # ------------------------------------------------------------
    # Pick from top candidates randomly.
    #
    # This prevents the exact same meal from always being selected.
    # ------------------------------------------------------------

    top_candidates = candidates.head(20)

    available = top_candidates[
        ~top_candidates[
            "RecipeName"
        ].isin(used_recipe_names)
    ]

    if len(available) == 0:

        available = top_candidates

    if len(available) == 0:

        print(
            f"WARNING: No recipe found for {meal_name}"
        )

        continue

    # Deterministic selection:
    # take the best available recipe.
    selected = available.iloc[0]

    recipe_name = selected[
        "RecipeName"
    ]

    used_recipe_names.add(
        recipe_name
    )

    # ------------------------------------------------------------
    # Save result
    # ------------------------------------------------------------

    meal_results.append({

        "Meal": meal_name,

        "RecipeName": recipe_name,

        "Food_Category":
            selected["Food_Category"],

        "Calories":
            round(
                selected[
                    "calories_per_serving"
                ],
                2
            ),

        "Protein_g":
            round(
                selected[
                    "protein_per_serving"
                ],
                2
            ),

        "Carbohydrates_g":
            round(
                selected[
                    "carbohydrates_per_serving"
                ],
                2
            ),

        "Fat_g":
            round(
                selected[
                    "fat_per_serving"
                ],
                2
            ),

        "Fiber_g":
            round(
                selected[
                    "fiber_per_serving"
                ],
                2
            ),

        "Target_Calories":
            round(
                meal_calorie_target,
                2
            ),

        "Calories_Difference":
            round(
                abs(
                    selected[
                        "calories_per_serving"
                    ]
                    -
                    meal_calorie_target
                ),
                2
            ),

        "Recommendation_Score":
            round(
                selected[
                    "meal_score"
                ],
                4
            )
    })

    print(
        f"Selected: {recipe_name}"
    )

# ================================================================
# CREATE PLAN DATAFRAME
# ================================================================

if len(meal_results) == 0:

    print(
        "\nERROR: Could not generate a meal plan."
    )

    raise SystemExit(1)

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
# DAILY DIFFERENCES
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
# DISPLAY PLAN
# ================================================================

print("\n" + "=" * 75)
print("                 PERSONALIZED DAILY PLAN")
print("=" * 75)

print(
    plan[
        [
            "Meal",
            "RecipeName",
            "Food_Category",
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
# DAILY SUMMARY
# ================================================================

print("\n" + "=" * 75)
print("                    DAILY SUMMARY")
print("=" * 75)

print(
    f"\nTarget calories : {daily_calories:.2f} kcal"
)

print(
    f"Plan calories   : {total_calories:.2f} kcal"
)

print(
    f"Difference      : {calorie_difference:+.2f} kcal"
)

print(
    f"\nTarget protein  : {daily_protein:.2f} g"
)

print(
    f"Plan protein    : {total_protein:.2f} g"
)

print(
    f"Difference      : {protein_difference:+.2f} g"
)

print(
    f"\nTarget carbs    : {daily_carbs:.2f} g"
)

print(
    f"Plan carbs      : {total_carbs:.2f} g"
)

print(
    f"Difference      : {carb_difference:+.2f} g"
)

print(
    f"\nTarget fat      : {daily_fat:.2f} g"
)

print(
    f"Plan fat        : {total_fat:.2f} g"
)

print(
    f"Difference      : {fat_difference:+.2f} g"
)

print(
    f"\nTotal fiber     : {total_fiber:.2f} g"
)

# ================================================================
# SAVE CSV
# ================================================================

plan.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ================================================================
# SAVE SUMMARY JSON
# ================================================================

summary_file = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "daily_diet_summary.json"
)

summary = {

    "user": name,

    "goal": goal,

    "food_preference":
        food_preference,

    "targets": {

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

    "plan_totals": {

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
    }
}

with open(
    summary_file,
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
# FINAL OUTPUT
# ================================================================

print("\n" + "=" * 75)
print("                           DONE")
print("=" * 75)

print(
    "\nDaily diet plan saved to:"
)

print(
    OUTPUT_FILE
)

print(
    "\nDaily summary saved to:"
)

print(
    summary_file
)

print("\nNext step:")

print(
    "Improve the recommender to build multi-recipe meals "
    "and optimize the complete daily macro targets."
)