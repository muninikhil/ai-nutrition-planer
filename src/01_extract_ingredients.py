import os
import re
import pandas as pd
from collections import Counter


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

RECIPE_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "indian_recipes_cleaned.csv"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "datasets",
    "processed"
)

OUTPUT_FILE = os.path.join(
    OUTPUT_DIR,
    "unique_ingredients.csv"
)


# ============================================================
# HEADER
# ============================================================

print()
print("=" * 70)
print("        STEP 1 - EXTRACT UNIQUE INGREDIENTS")
print("=" * 70)


# ============================================================
# CHECK FILE
# ============================================================

if not os.path.exists(RECIPE_FILE):

    print()
    print("ERROR: Recipe dataset not found.")
    print()
    print("Expected:")
    print(RECIPE_FILE)
    print()

    raise SystemExit(1)


# ============================================================
# LOAD RECIPES
# ============================================================

print()
print("Loading recipe dataset...")

df = pd.read_csv(
    RECIPE_FILE,
    low_memory=False
)

print("Recipes found:", len(df))


# ============================================================
# CHECK INGREDIENT COLUMN
# ============================================================

if "Ingredients" not in df.columns:

    print()
    print("ERROR: 'Ingredients' column not found.")
    print()
    print("Available columns:")
    print(list(df.columns))

    raise SystemExit(1)


# ============================================================
# CLEAN INGREDIENT NAME
# ============================================================

def clean_ingredient(text):

    if pd.isna(text):
        return ""

    text = str(text).lower().strip()

    if not text:
        return ""

    # --------------------------------------------------------
    # Remove parenthetical descriptions
    # --------------------------------------------------------

    text = re.sub(
        r"\([^)]*\)",
        " ",
        text
    )

    # --------------------------------------------------------
    # Remove quantities
    # --------------------------------------------------------

    text = re.sub(
        r"\b\d+(?:\.\d+)?\s*"
        r"(?:kg|kgs|kilograms?|grams?|g|"
        r"ml|litres?|liters?|l|"
        r"cups?|cup|"
        r"tablespoons?|tbsp|"
        r"teaspoons?|tsp)\b",
        " ",
        text
    )

    # Fractions such as 1/2
    text = re.sub(
        r"\b\d+\s*/\s*\d+\b",
        " ",
        text
    )

    # Mixed numbers such as 2-1/2
    text = re.sub(
        r"\b\d+\s*[-]\s*\d+\s*/\s*\d+\b",
        " ",
        text
    )

    # Remaining numbers
    text = re.sub(
        r"\b\d+(?:\.\d+)?\b",
        " ",
        text
    )

    # --------------------------------------------------------
    # Remove common preparation instructions
    # --------------------------------------------------------

    preparation_words = [

        "finely chopped",
        "roughly chopped",
        "chopped",

        "thinly sliced",
        "thickly sliced",
        "sliced",

        "diced",
        "cubed",

        "grated",

        "crushed",
        "minced",

        "peeled",
        "washed",

        "boiled",
        "cooked",
        "roasted",
        "fried",
        "deep fried",

        "soaked",

        "deseeded",
        "de-seeded",

        "freshly ground",
        "ground",

        "to taste",
        "as required",
        "as needed",

        "for garnish",
        "for garnishing",
        "for serving",
        "for cooking",
        "for frying"
    ]

    for phrase in preparation_words:

        text = re.sub(
            rf"\b{re.escape(phrase)}\b",
            " ",
            text
        )

    # --------------------------------------------------------
    # Remove common quantity words
    # --------------------------------------------------------

    quantity_words = [
        "pinch",
        "small",
        "large",
        "medium",
        "big",
        "handful",
        "piece",
        "pieces",
        "bunch",
        "sprig",
        "stalk",
        "inch",
        "slice",
        "slices"
    ]

    for word in quantity_words:

        text = re.sub(
            rf"\b{re.escape(word)}\b",
            " ",
            text
        )

    # --------------------------------------------------------
    # Remove punctuation
    # --------------------------------------------------------

    text = re.sub(
        r"[^a-zA-Z0-9\u0900-\u097F\s]",
        " ",
        text
    )

    # --------------------------------------------------------
    # Normalize spaces
    # --------------------------------------------------------

    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    return text


# ============================================================
# SPLIT INGREDIENTS
# ============================================================

def split_ingredients(text):

    if pd.isna(text):
        return []

    text = str(text).strip()

    if not text:
        return []

    # Most recipes use commas
    parts = re.split(
        r",|\n|;",
        text
    )

    return [
        part.strip()
        for part in parts
        if part.strip()
    ]


# ============================================================
# EXTRACT
# ============================================================

counter = Counter()

print()
print("Extracting ingredients...")


for index, row in df.iterrows():

    ingredients = split_ingredients(
        row["Ingredients"]
    )

    for ingredient in ingredients:

        cleaned = clean_ingredient(
            ingredient
        )

        if cleaned:

            counter[cleaned] += 1

    if (
        index == 0
        or (index + 1) % 500 == 0
    ):

        print(
            f"Processed recipes: "
            f"{index + 1}/{len(df)}"
        )


# ============================================================
# CREATE DATAFRAME
# ============================================================

result = pd.DataFrame(
    counter.items(),
    columns=[
        "ingredient",
        "frequency"
    ]
)


# ============================================================
# SORT
# ============================================================

result = result.sort_values(
    by="frequency",
    ascending=False
).reset_index(
    drop=True
)


# ============================================================
# ADD STATUS COLUMNS
# ============================================================

result["nutrition_status"] = "MISSING"

result["calories_per_100g"] = ""

result["protein_per_100g"] = ""

result["carbohydrates_per_100g"] = ""

result["fat_per_100g"] = ""

result["fiber_per_100g"] = ""

result["source"] = ""


# ============================================================
# SAVE
# ============================================================

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)

result.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)


# ============================================================
# REPORT
# ============================================================

print()
print("=" * 70)
print("             EXTRACTION COMPLETED")
print("=" * 70)

print()
print("Recipes processed:", len(df))

print(
    "Total unique ingredients:",
    len(result)
)

print(
    "Total ingredient occurrences:",
    int(result["frequency"].sum())
)

print()
print("Saved to:")

print(OUTPUT_FILE)


# ============================================================
# TOP INGREDIENTS
# ============================================================

print()
print("=" * 70)
print("             TOP 50 INGREDIENTS")
print("=" * 70)

print(
    result[
        [
            "ingredient",
            "frequency"
        ]
    ]
    .head(50)
    .to_string(index=False)
)


# ============================================================
# DONE
# ============================================================

print()
print("=" * 70)
print("                         DONE")
print("=" * 70)