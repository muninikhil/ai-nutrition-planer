import os
import pandas as pd
import numpy as np

# ================================================================
# STEP 5 - VALIDATE RECIPE NUTRITION
# ================================================================

print("=" * 75)
print("             RECIPE NUTRITION VALIDATION")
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
    "final_recipe_nutrition.csv"
)

VALIDATION_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "nutrition_validation_report.csv"
)

CLEAN_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "validated_recipe_nutrition.csv"
)

# ================================================================
# CHECK FILE
# ================================================================

if not os.path.exists(INPUT_FILE):

    print("\nERROR: final_recipe_nutrition.csv not found.")

    print(INPUT_FILE)

    raise SystemExit(1)

# ================================================================
# LOAD DATA
# ================================================================

print("\nLoading recipe nutrition database...")

df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig"
)

print("Recipes loaded:", len(df))

# ================================================================
# REQUIRED COLUMNS
# ================================================================

required_columns = [
    "calories_per_serving",
    "protein_per_serving",
    "carbohydrates_per_serving",
    "fat_per_serving",
    "fiber_per_serving",
    "matched_ingredients",
    "unmatched_ingredients",
    "ingredient_coverage_percent"
]

missing_columns = [
    col
    for col in required_columns
    if col not in df.columns
]

if missing_columns:

    print("\nERROR: Missing columns:")
    print(missing_columns)

    print("\nAvailable columns:")
    print(df.columns.tolist())

    raise SystemExit(1)

# ================================================================
# CONVERT NUMERIC COLUMNS
# ================================================================

numeric_columns = [
    "calories_per_serving",
    "protein_per_serving",
    "carbohydrates_per_serving",
    "fat_per_serving",
    "fiber_per_serving",
    "matched_ingredients",
    "unmatched_ingredients",
    "ingredient_coverage_percent"
]

for column in numeric_columns:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    ).fillna(0)

# ================================================================
# REMOVE NEGATIVE VALUES
# ================================================================

for column in [
    "calories_per_serving",
    "protein_per_serving",
    "carbohydrates_per_serving",
    "fat_per_serving",
    "fiber_per_serving"
]:

    df.loc[
        df[column] < 0,
        column
    ] = 0

# ================================================================
# VALIDATION FLAGS
# ================================================================

df["validation_status"] = "GOOD"

df["validation_reason"] = ""

# ================================================================
# 1. ZERO NUTRITION
# ================================================================

zero_nutrition = (
    (df["calories_per_serving"] <= 0)
    &
    (df["protein_per_serving"] <= 0)
    &
    (df["carbohydrates_per_serving"] <= 0)
    &
    (df["fat_per_serving"] <= 0)
)

df.loc[
    zero_nutrition,
    "validation_status"
] = "REVIEW"

df.loc[
    zero_nutrition,
    "validation_reason"
] = "No nutrition calculated"

# ================================================================
# 2. VERY LOW CALORIES
# ================================================================

very_low_calories = (
    (df["calories_per_serving"] > 0)
    &
    (df["calories_per_serving"] < 20)
)

df.loc[
    very_low_calories
    &
    (df["validation_status"] == "GOOD"),
    "validation_status"
] = "CHECK"

df.loc[
    very_low_calories
    &
    (df["validation_reason"] == ""),
    "validation_reason"
] = "Very low calories per serving"

# ================================================================
# 3. HIGH CALORIES
# ================================================================

high_calories = (
    df["calories_per_serving"] > 1000
)

df.loc[
    high_calories,
    "validation_status"
] = "REVIEW"

df.loc[
    high_calories,
    "validation_reason"
] = "Very high calories per serving"

# ================================================================
# 4. EXTREMELY HIGH CALORIES
# ================================================================

extreme_calories = (
    df["calories_per_serving"] > 2000
)

df.loc[
    extreme_calories,
    "validation_status"
] = "REVIEW"

df.loc[
    extreme_calories,
    "validation_reason"
] = (
    "Extremely high calories per serving"
)

# ================================================================
# 5. VERY HIGH PROTEIN
# ================================================================

high_protein = (
    df["protein_per_serving"] > 100
)

df.loc[
    high_protein,
    "validation_status"
] = "REVIEW"

df.loc[
    high_protein,
    "validation_reason"
] = (
    "Very high protein per serving"
)

# ================================================================
# 6. VERY HIGH FAT
# ================================================================

high_fat = (
    df["fat_per_serving"] > 100
)

df.loc[
    high_fat,
    "validation_status"
] = "REVIEW"

df.loc[
    high_fat,
    "validation_reason"
] = (
    "Very high fat per serving"
)

# ================================================================
# 7. VERY HIGH CARBOHYDRATES
# ================================================================

high_carbs = (
    df["carbohydrates_per_serving"] > 200
)

df.loc[
    high_carbs,
    "validation_status"
] = "REVIEW"

df.loc[
    high_carbs,
    "validation_reason"
] = (
    "Very high carbohydrates per serving"
)

# ================================================================
# 8. VERY HIGH FIBER
# ================================================================

high_fiber = (
    df["fiber_per_serving"] > 50
)

df.loc[
    high_fiber,
    "validation_status"
] = "CHECK"

df.loc[
    high_fiber
    &
    (df["validation_reason"] == ""),
    "validation_reason"
] = (
    "High fiber per serving"
)

# ================================================================
# 9. LOW INGREDIENT COVERAGE
# ================================================================

low_coverage = (
    df["ingredient_coverage_percent"] < 50
)

df.loc[
    low_coverage,
    "validation_status"
] = "REVIEW"

df.loc[
    low_coverage,
    "validation_reason"
] = (
    "Low ingredient nutrition coverage"
)

# ================================================================
# 10. MODERATE COVERAGE
# ================================================================

moderate_coverage = (
    (df["ingredient_coverage_percent"] >= 50)
    &
    (df["ingredient_coverage_percent"] < 75)
)

df.loc[
    moderate_coverage
    &
    (df["validation_status"] == "GOOD"),
    "validation_status"
] = "CHECK"

df.loc[
    moderate_coverage
    &
    (df["validation_reason"] == ""),
    "validation_reason"
] = (
    "Moderate ingredient coverage"
)

# ================================================================
# 11. TOO MANY UNMATCHED INGREDIENTS
# ================================================================

many_unmatched = (
    df["unmatched_ingredients"] >= 10
)

df.loc[
    many_unmatched,
    "validation_status"
] = "CHECK"

df.loc[
    many_unmatched
    &
    (df["validation_reason"] == ""),
    "validation_reason"
] = (
    "Many unmatched ingredients"
)

# ================================================================
# 12. MACRO CALORIE CONSISTENCY
# ================================================================

# Approximate calories from macros:
#
# Protein = 4 kcal/g
# Carbs   = 4 kcal/g
# Fat     = 9 kcal/g

df["macro_calories_estimate"] = (
    df["protein_per_serving"] * 4
    +
    df["carbohydrates_per_serving"] * 4
    +
    df["fat_per_serving"] * 9
)

df["macro_calorie_difference_percent"] = np.where(

    df["calories_per_serving"] > 0,

    (
        abs(
            df["calories_per_serving"]
            -
            df["macro_calories_estimate"]
        )
        /
        df["calories_per_serving"]
        *
        100
    ),

    0
)

# Large discrepancy
macro_problem = (
    df["macro_calorie_difference_percent"] > 50
)

df.loc[
    macro_problem,
    "validation_status"
] = "CHECK"

df.loc[
    macro_problem
    &
    (df["validation_reason"] == ""),
    "validation_reason"
] = (
    "Large calorie-macro discrepancy"
)

# ================================================================
# FINAL QUALITY SCORE
# ================================================================

def quality_score(row):

    score = 100

    coverage = row[
        "ingredient_coverage_percent"
    ]

    # Coverage score
    if coverage < 50:
        score -= 40

    elif coverage < 75:
        score -= 20

    elif coverage < 90:
        score -= 10

    # Calories
    if row[
        "calories_per_serving"
    ] > 2000:

        score -= 30

    elif row[
        "calories_per_serving"
    ] > 1000:

        score -= 15

    # Protein
    if row[
        "protein_per_serving"
    ] > 100:

        score -= 20

    # Fat
    if row[
        "fat_per_serving"
    ] > 100:

        score -= 20

    # Unmatched ingredients
    if row[
        "unmatched_ingredients"
    ] >= 15:

        score -= 20

    elif row[
        "unmatched_ingredients"
    ] >= 10:

        score -= 10

    return max(
        0,
        min(100, score)
    )


print("\nCalculating quality scores...")

df["nutrition_quality_score"] = df.apply(
    quality_score,
    axis=1
)

# ================================================================
# QUALITY LEVEL
# ================================================================

def quality_level(score):

    if score >= 90:
        return "Excellent"

    if score >= 75:
        return "Good"

    if score >= 50:
        return "Needs Review"

    return "Poor"


df["nutrition_quality"] = (
    df["nutrition_quality_score"]
    .apply(quality_level)
)

# ================================================================
# SAVE FULL VALIDATION REPORT
# ================================================================

df.to_csv(
    VALIDATION_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ================================================================
# CREATE CLEAN DATASET
# ================================================================

# IMPORTANT:
# We do NOT delete suspicious recipes.
# We keep them but mark their quality.
#
# Recommendation algorithm will later use
# high-quality recipes first.

clean_df = df[
    df["nutrition_quality_score"] >= 50
].copy()

clean_df.to_csv(
    CLEAN_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ================================================================
# REPORT
# ================================================================

print("\n" + "=" * 75)
print("                 VALIDATION COMPLETED")
print("=" * 75)

print("\nTotal recipes:", len(df))

print(
    "Recipes retained:",
    len(clean_df)
)

print(
    "Recipes requiring review:",
    len(
        df[
            df["validation_status"]
            == "REVIEW"
        ]
    )
)

print(
    "Recipes requiring check:",
    len(
        df[
            df["validation_status"]
            == "CHECK"
        ]
    )
)

print(
    "Good recipes:",
    len(
        df[
            df["validation_status"]
            == "GOOD"
        ]
    )
)

# ================================================================
# STATUS DISTRIBUTION
# ================================================================

print("\n" + "=" * 75)
print("                 VALIDATION STATUS")
print("=" * 75)

print(
    df[
        "validation_status"
    ]
    .value_counts()
    .to_string()
)

# ================================================================
# QUALITY DISTRIBUTION
# ================================================================

print("\n" + "=" * 75)
print("                 QUALITY DISTRIBUTION")
print("=" * 75)

print(
    df[
        "nutrition_quality"
    ]
    .value_counts()
    .to_string()
)

# ================================================================
# AVERAGE QUALITY
# ================================================================

print("\nAverage nutrition quality score:")

print(
    round(
        df[
            "nutrition_quality_score"
        ].mean(),
        2
    )
)

# ================================================================
# HIGH CALORIE RECIPES
# ================================================================

print("\n" + "=" * 75)
print("             TOP HIGH-CALORIE RECIPES")
print("=" * 75)

name_column = None

for column in [
    "RecipeName",
    "TranslatedRecipeName",
    "recipe_name"
]:

    if column in df.columns:

        name_column = column
        break

if name_column:

    high_calorie = (
        df
        .sort_values(
            "calories_per_serving",
            ascending=False
        )
        .head(15)
    )

    print(
        high_calorie[
            [
                name_column,
                "Food_Category",
                "calories_per_serving",
                "protein_per_serving",
                "fat_per_serving",
                "ingredient_coverage_percent",
                "nutrition_quality_score"
            ]
        ]
        .to_string(index=False)
    )

# ================================================================
# LOW COVERAGE RECIPES
# ================================================================

print("\n" + "=" * 75)
print("             LOW-COVERAGE RECIPES")
print("=" * 75)

if name_column:

    low_coverage_df = (
        df
        .sort_values(
            "ingredient_coverage_percent"
        )
        .head(15)
    )

    print(
        low_coverage_df[
            [
                name_column,
                "Food_Category",
                "ingredient_coverage_percent",
                "matched_ingredients",
                "unmatched_ingredients",
                "calories_per_serving",
                "nutrition_quality_score"
            ]
        ]
        .to_string(index=False)
    )

# ================================================================
# ZERO NUTRITION RECIPES
# ================================================================

print("\n" + "=" * 75)
print("              ZERO-NUTRITION RECIPES")
print("=" * 75)

zero_df = df[
    df["calories_per_serving"] <= 0
]

print(
    "Zero-calorie recipes:",
    len(zero_df)
)

if name_column and len(zero_df) > 0:

    print(
        zero_df[
            [
                name_column,
                "Food_Category",
                "matched_ingredients",
                "unmatched_ingredients"
            ]
        ]
        .head(20)
        .to_string(index=False)
    )

# ================================================================
# MACRO CHECK
# ================================================================

print("\n" + "=" * 75)
print("             MACRO CONSISTENCY CHECK")
print("=" * 75)

print(
    "Recipes with >50% macro calorie difference:",
    len(
        df[
            df[
                "macro_calorie_difference_percent"
            ] > 50
        ]
    )
)

# ================================================================
# CATEGORY QUALITY
# ================================================================

if "Food_Category" in df.columns:

    print("\n" + "=" * 75)
    print("              CATEGORY QUALITY")
    print("=" * 75)

    category_quality = (
        df
        .groupby("Food_Category")
        .agg(

            recipes=(
                "Food_Category",
                "count"
            ),

            average_calories=(
                "calories_per_serving",
                "mean"
            ),

            average_protein=(
                "protein_per_serving",
                "mean"
            ),

            average_coverage=(
                "ingredient_coverage_percent",
                "mean"
            ),

            average_quality=(
                "nutrition_quality_score",
                "mean"
            )
        )
        .round(2)
    )

    print(
        category_quality.to_string()
    )

# ================================================================
# FILE LOCATIONS
# ================================================================

print("\n" + "=" * 75)
print("                         FILES CREATED")
print("=" * 75)

print("\nFull validation report:")
print(VALIDATION_FILE)

print("\nValidated recipe database:")
print(CLEAN_FILE)

print("\n" + "=" * 75)
print("                           DONE")
print("=" * 75)