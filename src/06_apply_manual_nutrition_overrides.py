import os
import pandas as pd

# ================================================================
# STEP 6 - APPLY MANUAL NUTRITION OVERRIDES
# ================================================================

print("=" * 75)
print("          APPLYING MANUAL NUTRITION OVERRIDES")
print("=" * 75)

# ================================================================
# PATHS
# ================================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

INPUT_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "validated_recipe_nutrition.csv"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "final_recipe_database.csv"
)

# ================================================================
# CHECK INPUT FILE
# ================================================================

if not os.path.exists(INPUT_FILE):

    print("\nERROR: Input file not found:")
    print(INPUT_FILE)

    raise SystemExit(1)

# ================================================================
# LOAD DATABASE
# ================================================================

print("\nLoading validated recipe database...")

df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig"
)

print("Recipes:", len(df))

# ================================================================
# FIND RECIPE NAME COLUMN
# ================================================================

if "RecipeName" in df.columns:

    name_column = "RecipeName"

elif "TranslatedRecipeName" in df.columns:

    name_column = "TranslatedRecipeName"

else:

    print("\nERROR: Recipe name column not found.")

    print("\nAvailable columns:")
    print(df.columns.tolist())

    raise SystemExit(1)

print(
    "Recipe name column:",
    name_column
)

# ================================================================
# MANUAL OVERRIDES
#
# Calories are given as kcal per 100 grams.
#
# These are the values you provided.
# ================================================================

MANUAL_OVERRIDES = {

    "tandoori chicken curry": {
        "calories_100g": 190.0,
        "serving_weight": 250.0
    },

    "gongura chicken curry": {
        "calories_100g": 98.0,
        "serving_weight": 250.0
    },

    "mutton ghee roast": {
        "calories_100g": 237.0,
        "serving_weight": 200.0
    },

    "kerala chicken curry": {
        "calories_100g": 135.0,
        "serving_weight": 250.0
    }
}

# ================================================================
# CREATE OVERRIDE COLUMNS
# ================================================================

df["manual_calories_per_100g"] = 0.0

df["manual_serving_weight_g"] = 0.0

df["manual_calories_per_serving"] = 0.0

df["manual_nutrition_override"] = False

df["manual_override_source"] = ""

# ================================================================
# NORMALIZE RECIPE NAMES
# ================================================================

recipe_names = (
    df[name_column]
    .fillna("")
    .astype(str)
    .str.lower()
    .str.strip()
)

# ================================================================
# APPLY OVERRIDES
# ================================================================

print("\n" + "=" * 75)
print("                  APPLYING OVERRIDES")
print("=" * 75)

total_overrides = 0

for keyword, values in MANUAL_OVERRIDES.items():

    mask = recipe_names.str.contains(
        keyword,
        regex=False,
        na=False
    )

    count = int(mask.sum())

    if count == 0:

        print(
            f"NOT FOUND: {keyword}"
        )

        continue

    calories_100g = values[
        "calories_100g"
    ]

    serving_weight = values[
        "serving_weight"
    ]

    calories_per_serving = (
        calories_100g
        *
        serving_weight
        /
        100
    )

    df.loc[
        mask,
        "manual_calories_per_100g"
    ] = calories_100g

    df.loc[
        mask,
        "manual_serving_weight_g"
    ] = serving_weight

    df.loc[
        mask,
        "manual_calories_per_serving"
    ] = calories_per_serving

    df.loc[
        mask,
        "manual_nutrition_override"
    ] = True

    df.loc[
        mask,
        "manual_override_source"
    ] = (
        "Manual reference value"
    )

    total_overrides += count

    print(
        f"{keyword} "
        f"-> {calories_100g} kcal/100g "
        f"-> {serving_weight}g serving "
        f"-> {calories_per_serving:.2f} kcal/serving "
        f"-> {count} recipe(s)"
    )

# ================================================================
# APPLY CALORIES PER SERVING
# ================================================================

override_mask = (
    df["manual_nutrition_override"]
    == True
)

df.loc[
    override_mask,
    "calories_per_serving"
] = (
    df.loc[
        override_mask,
        "manual_calories_per_serving"
    ]
)

# ================================================================
# UPDATE TOTAL CALORIES
#
# We don't know the true number of servings from the manual
# reference, so for these manually corrected dishes the important
# value is calories_per_serving.
# ================================================================

if "calories_total" in df.columns:

    df.loc[
        override_mask,
        "calories_total"
    ] = (
        df.loc[
            override_mask,
            "manual_calories_per_serving"
        ]
    )

# ================================================================
# UPDATE MACROS
#
# IMPORTANT:
# The reference values supplied by you are calories only.
#
# Therefore we DO NOT invent protein/carbs/fat values.
#
# We retain the calculated macros but mark the calorie value
# as manually overridden.
# ================================================================

df.loc[
    override_mask,
    "validation_status"
] = "GOOD"

if "validation_reason" in df.columns:

    df.loc[
        override_mask,
        "validation_reason"
    ] = (
        "Manual calorie reference applied"
    )

if "nutrition_quality" in df.columns:

    df.loc[
        override_mask,
        "nutrition_quality"
    ] = "Manual Calorie Override"

if "nutrition_quality_score" in df.columns:

    df.loc[
        override_mask,
        "nutrition_quality_score"
    ] = 95

# ================================================================
# DISPLAY OVERRIDE RESULTS
# ================================================================

print("\n" + "=" * 75)
print("                    OVERRIDE RESULTS")
print("=" * 75)

override_results = df[
    override_mask
].copy()

if len(override_results) == 0:

    print(
        "\nWARNING: No recipes were matched."
    )

else:

    display_columns = [

        name_column,

        "Food_Category",

        "manual_calories_per_100g",

        "manual_serving_weight_g",

        "calories_per_serving",

        "protein_per_serving",

        "carbohydrates_per_serving",

        "fat_per_serving",

        "fiber_per_serving"
    ]

    # Only use columns that actually exist
    display_columns = [
        col
        for col in display_columns
        if col in override_results.columns
    ]

    print(
        override_results[
            display_columns
        ]
        .to_string(index=False)
    )

# ================================================================
# CHECK ALL FOUR
# ================================================================

print("\n" + "=" * 75)
print("                    MANUAL VALUES")
print("=" * 75)

print(
    "\nTandoori Chicken Curry:"
)

print(
    "190 kcal / 100g"
)

print(
    "250g serving"
)

print(
    "Expected: 475 kcal / serving"
)

print(
    "\nGongura Chicken Curry:"
)

print(
    "98 kcal / 100g"
)

print(
    "250g serving"
)

print(
    "Expected: 245 kcal / serving"
)

print(
    "\nMutton Ghee Roast:"
)

print(
    "237 kcal / 100g"
)

print(
    "200g serving"
)

print(
    "Expected: 474 kcal / serving"
)

print(
    "\nKerala Chicken Curry:"
)

print(
    "135 kcal / 100g"
)

print(
    "250g serving"
)

print(
    "Expected: 337.50 kcal / serving"
)

# ================================================================
# CHECK WHICH ONES WERE FOUND
# ================================================================

print("\n" + "=" * 75)
print("                  MATCHING SUMMARY")
print("=" * 75)

for keyword in MANUAL_OVERRIDES:

    mask = recipe_names.str.contains(
        keyword,
        regex=False,
        na=False
    )

    count = int(mask.sum())

    if count > 0:

        print(
            f"[FOUND]     {keyword}: {count}"
        )

    else:

        print(
            f"[NOT FOUND] {keyword}"
        )

# ================================================================
# SAVE FINAL DATABASE
# ================================================================

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ================================================================
# FINAL SUMMARY
# ================================================================

print("\n" + "=" * 75)
print("                    FINAL SUMMARY")
print("=" * 75)

print(
    "\nTotal recipes:",
    len(df)
)

print(
    "Recipes with manual overrides:",
    total_overrides
)

print("\nFinal database saved to:")

print(
    OUTPUT_FILE
)

print("\n" + "=" * 75)
print("                           DONE")
print("=" * 75)

print(
    "\nNext step:"
)

print(
    "Verify the 4 manual override results."
)

print(
    "Then we will create the final recommendation-ready dataset."
)