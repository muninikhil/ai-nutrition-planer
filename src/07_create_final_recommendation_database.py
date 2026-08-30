import os
import pandas as pd
import numpy as np

# ================================================================
# STEP 7 - CREATE FINAL RECOMMENDATION-READY DATABASE
# ================================================================

print("=" * 75)
print("       CREATING FINAL RECOMMENDATION-READY DATABASE")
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
    "final_recipe_database.csv"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "recommendation_recipes.csv"
)

# ================================================================
# LOAD
# ================================================================

if not os.path.exists(INPUT_FILE):

    print("\nERROR: final_recipe_database.csv not found.")
    print(INPUT_FILE)
    raise SystemExit(1)

print("\nLoading final recipe database...")

df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig"
)

print("Recipes loaded:", len(df))

# ================================================================
# FIND RECIPE NAME COLUMN
# ================================================================

if "RecipeName" in df.columns:
    name_col = "RecipeName"

elif "TranslatedRecipeName" in df.columns:
    name_col = "TranslatedRecipeName"

else:
    print("\nERROR: Recipe name column not found.")
    print(df.columns.tolist())
    raise SystemExit(1)

# ================================================================
# REQUIRED NUTRITION COLUMNS
# ================================================================

required = [
    "calories_per_serving",
    "protein_per_serving",
    "carbohydrates_per_serving",
    "fat_per_serving",
    "fiber_per_serving"
]

missing = [
    col
    for col in required
    if col not in df.columns
]

if missing:

    print("\nERROR: Missing nutrition columns:")
    print(missing)
    raise SystemExit(1)

# ================================================================
# NUMERIC CONVERSION
# ================================================================

for col in required:

    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    ).fillna(0)

# ================================================================
# REMOVE NEGATIVE VALUES
# ================================================================

for col in required:

    df.loc[
        df[col] < 0,
        col
    ] = 0

# ================================================================
# BASIC QUALITY FILTER
# ================================================================

print("\nApplying quality filters...")

before = len(df)

# Remove completely empty nutrition records
df = df[
    df["calories_per_serving"] > 0
].copy()

removed_zero = before - len(df)

print(
    "Removed zero-calorie records:",
    removed_zero
)

# ================================================================
# QUALITY SCORE
# ================================================================

if "nutrition_quality_score" in df.columns:

    df["nutrition_quality_score"] = pd.to_numeric(
        df["nutrition_quality_score"],
        errors="coerce"
    ).fillna(0)

else:

    df["nutrition_quality_score"] = 100

# ================================================================
# INGREDIENT COVERAGE
# ================================================================

if "ingredient_coverage_percent" in df.columns:

    df["ingredient_coverage_percent"] = pd.to_numeric(
        df["ingredient_coverage_percent"],
        errors="coerce"
    ).fillna(0)

else:

    df["ingredient_coverage_percent"] = 0

# ================================================================
# KEEP RECOMMENDATION-QUALITY RECIPES
# ================================================================
#
# We don't require 100% matching.
# A recipe is retained if:
#
# nutrition quality >= 50
# OR manual override exists
#
# ================================================================

if "manual_nutrition_override" in df.columns:

    manual_override = (
        df["manual_nutrition_override"]
        .fillna(False)
        .astype(bool)
    )

else:

    manual_override = pd.Series(
        False,
        index=df.index
    )

quality_mask = (
    (df["nutrition_quality_score"] >= 50)
    |
    manual_override
)

df = df[
    quality_mask
].copy()

print(
    "Recipes after quality filtering:",
    len(df)
)

# ================================================================
# REMOVE DUPLICATE RECIPE NAMES
# ================================================================

print("\nRemoving duplicate recipe records...")

before_duplicates = len(df)

df = df.drop_duplicates(
    subset=[name_col],
    keep="first"
).copy()

duplicates_removed = (
    before_duplicates - len(df)
)

print(
    "Duplicates removed:",
    duplicates_removed
)

# ================================================================
# VALID CALORIE RANGE
# ================================================================
#
# These are recommendation safeguards.
# We do NOT claim that every recipe outside the range is wrong.
#
# Extremely high values can damage recommendation ranking.
#
# ================================================================

df["recommendation_usable"] = True

df["recommendation_warning"] = ""

# Extremely high calories
extreme_calories = (
    df["calories_per_serving"] > 3000
)

df.loc[
    extreme_calories,
    "recommendation_usable"
] = False

df.loc[
    extreme_calories,
    "recommendation_warning"
] = (
    "Calories above 3000 kcal per serving"
)

# Extremely high protein
extreme_protein = (
    df["protein_per_serving"] > 250
)

df.loc[
    extreme_protein,
    "recommendation_usable"
] = False

df.loc[
    extreme_protein,
    "recommendation_warning"
] = (
    "Protein above 250g per serving"
)

# Extremely high fat
extreme_fat = (
    df["fat_per_serving"] > 250
)

df.loc[
    extreme_fat,
    "recommendation_usable"
] = False

df.loc[
    extreme_fat,
    "recommendation_warning"
] = (
    "Fat above 250g per serving"
)

# ================================================================
# MACRO CALORIE CHECK
# ================================================================

df["macro_calories"] = (
    df["protein_per_serving"] * 4
    +
    df["carbohydrates_per_serving"] * 4
    +
    df["fat_per_serving"] * 9
)

df["macro_difference_percent"] = np.where(

    df["calories_per_serving"] > 0,

    (
        abs(
            df["calories_per_serving"]
            -
            df["macro_calories"]
        )
        /
        df["calories_per_serving"]
        *
        100
    ),

    0
)

# ================================================================
# MANUAL OVERRIDES REMAIN USABLE
# ================================================================

if "manual_nutrition_override" in df.columns:

    manual_mask = (
        df["manual_nutrition_override"]
        .fillna(False)
        .astype(bool)
    )

    df.loc[
        manual_mask,
        "recommendation_usable"
    ] = True

    df.loc[
        manual_mask,
        "recommendation_warning"
    ] = (
        "Manual calorie reference"
    )

# ================================================================
# CATEGORY CHECK
# ================================================================

if "Food_Category" not in df.columns:

    print(
        "\nWARNING: Food_Category column missing."
    )

    df["Food_Category"] = "Unknown"

# Standardize category names

df["Food_Category"] = (
    df["Food_Category"]
    .fillna("Unknown")
    .astype(str)
    .str.strip()
)

# ================================================================
# CREATE DIET FLAGS
# ================================================================

df["is_vegan"] = (
    df["Food_Category"]
    .str.lower()
    == "vegan"
)

df["is_vegetarian"] = (
    df["Food_Category"]
    .str.lower()
    == "vegetarian"
)

df["is_eggetarian"] = (
    df["Food_Category"]
    .str.lower()
    == "eggetarian"
)

df["is_non_vegetarian"] = (
    df["Food_Category"]
    .str.lower()
    == "non-vegetarian"
)

# ================================================================
# CREATE RECOMMENDATION SCORE
# ================================================================
#
# Higher score = better candidate.
#
# Coverage and nutrition quality are rewarded.
#
# ================================================================

df["recommendation_score"] = (

    df["nutrition_quality_score"] * 0.50

    +

    df["ingredient_coverage_percent"] * 0.30

    +

    (
        100
        -
        df["macro_difference_percent"]
        .clip(upper=100)
    ) * 0.20
)

# Manual overrides remain usable
if "manual_nutrition_override" in df.columns:

    manual_mask = (
        df["manual_nutrition_override"]
        .fillna(False)
        .astype(bool)
    )

    df.loc[
        manual_mask,
        "recommendation_score"
    ] = 95

# ================================================================
# ROUND VALUES
# ================================================================

for col in [
    "calories_per_serving",
    "protein_per_serving",
    "carbohydrates_per_serving",
    "fat_per_serving",
    "fiber_per_serving",
    "macro_calories",
    "macro_difference_percent",
    "recommendation_score",
    "ingredient_coverage_percent"
]:

    if col in df.columns:

        df[col] = df[col].round(2)

# ================================================================
# SELECT IMPORTANT COLUMNS
# ================================================================

preferred_columns = [

    name_col,

    "Food_Category",

    "calories_per_serving",

    "protein_per_serving",

    "carbohydrates_per_serving",

    "fat_per_serving",

    "fiber_per_serving",

    "ingredient_coverage_percent",

    "nutrition_quality_score",

    "nutrition_quality",

    "recommendation_score",

    "recommendation_usable",

    "recommendation_warning",

    "matched_ingredients",

    "unmatched_ingredients",

    "matched_ingredient_list",

    "unmatched_ingredient_list",

    "is_vegan",

    "is_vegetarian",

    "is_eggetarian",

    "is_non_vegetarian"
]

# Add serving information if available
if "Servings" in df.columns:

    preferred_columns.insert(
        2,
        "Servings"
    )

# Keep only columns that exist
final_columns = [
    col
    for col in preferred_columns
    if col in df.columns
]

final_df = df[
    final_columns
].copy()

# ================================================================
# SAVE FINAL DATABASE
# ================================================================

final_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ================================================================
# REPORT
# ================================================================

print("\n" + "=" * 75)
print("        FINAL RECOMMENDATION DATABASE CREATED")
print("=" * 75)

print(
    "\nOriginal recipes:",
    before
)

print(
    "Final recipes:",
    len(final_df)
)

print(
    "Removed:",
    before - len(final_df)
)

print(
    "\nRecommendation-usable recipes:",
    int(
        final_df[
            "recommendation_usable"
        ].sum()
    )
)

print(
    "Excluded from recommendations:",
    int(
        (
            ~final_df[
                "recommendation_usable"
            ]
        ).sum()
    )
)

# ================================================================
# CATEGORY DISTRIBUTION
# ================================================================

print("\n" + "=" * 75)
print("                 CATEGORY DISTRIBUTION")
print("=" * 75)

print(
    final_df[
        "Food_Category"
    ]
    .value_counts()
    .to_string()
)

# ================================================================
# AVERAGE NUTRITION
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
# BEST RECIPES
# ================================================================

print("\n" + "=" * 75)
print("               TOP RECOMMENDATION CANDIDATES")
print("=" * 75)

usable = final_df[
    final_df["recommendation_usable"]
].copy()

if len(usable) > 0:

    print(
        usable
        .sort_values(
            "recommendation_score",
            ascending=False
        )
        .head(15)
        [
            [
                name_col,
                "Food_Category",
                "calories_per_serving",
                "protein_per_serving",
                "carbohydrates_per_serving",
                "fat_per_serving",
                "ingredient_coverage_percent",
                "recommendation_score"
            ]
        ]
        .to_string(index=False)
    )

# ================================================================
# MANUAL OVERRIDE CHECK
# ================================================================

if "manual_nutrition_override" in df.columns:

    print("\n" + "=" * 75)
    print("                 MANUAL OVERRIDE CHECK")
    print("=" * 75)

    manual = final_df[
        final_df.get(
            "manual_nutrition_override",
            False
        )
        == True
    ] if "manual_nutrition_override" in final_df.columns else pd.DataFrame()

    if len(manual) > 0:

        print(
            manual[
                [
                    name_col,
                    "calories_per_serving",
                    "recommendation_usable",
                    "recommendation_score"
                ]
            ]
            .to_string(index=False)
        )

    else:

        print(
            "Manual override column not included in final view."
        )

# ================================================================
# SAVE CATEGORY-SPECIFIC DATABASES
# ================================================================

category_output_dir = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "recommendation_categories"
)

os.makedirs(
    category_output_dir,
    exist_ok=True
)

categories = [
    "Vegan",
    "Vegetarian",
    "Eggetarian",
    "Non-Vegetarian"
]

print("\n" + "=" * 75)
print("              SAVING CATEGORY DATABASES")
print("=" * 75)

for category in categories:

    category_df = final_df[
        (
            final_df["Food_Category"]
            .str.lower()
            ==
            category.lower()
        )
        &
        final_df[
            "recommendation_usable"
        ]
    ].copy()

    category_file = os.path.join(
        category_output_dir,
        category.lower().replace(
            "-",
            "_"
        ) + "_recipes.csv"
    )

    category_df.to_csv(
        category_file,
        index=False,
        encoding="utf-8-sig"
    )

    print(
        f"{category:<18} -> "
        f"{len(category_df)} recipes"
    )

# ================================================================
# FINAL FILE
# ================================================================

print("\n" + "=" * 75)
print("                           DONE")
print("=" * 75)

print("\nMAIN DATABASE:")
print(OUTPUT_FILE)

print("\nCATEGORY DATABASES:")
print(category_output_dir)

print("\nNext step:")
print("Build the USER PROFILE + BMR/TDEE calculator.")