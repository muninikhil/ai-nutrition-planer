import os
import re
import pandas as pd


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

PROCESSED_DIR = os.path.join(
    BASE_DIR,
    "datasets",
    "processed"
)

INPUT_FILE = os.path.join(
    PROCESSED_DIR,
    "unique_ingredients.csv"
)

OUTPUT_FILE = os.path.join(
    PROCESSED_DIR,
    "ingredient_nutrition_master.csv"
)


# ============================================================
# HEADER
# ============================================================

print()
print("=" * 70)
print("       STEP 2 - BUILD INGREDIENT NUTRITION MASTER")
print("=" * 70)


# ============================================================
# LOAD
# ============================================================

if not os.path.exists(INPUT_FILE):

    print("ERROR: File not found:")
    print(INPUT_FILE)
    raise SystemExit(1)

df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig"
)

print()
print("Original unique ingredients:", len(df))


# ============================================================
# NORMALIZATION
# ============================================================

def normalize_ingredient(text):

    if pd.isna(text):
        return ""

    text = str(text).lower().strip()

    if not text:
        return ""

    # --------------------------------------------------------
    # Hindi/common phrases
    # --------------------------------------------------------

    hindi_map = {

        "नमक स्वाद अनुसार": "salt",
        "नमक": "salt",

        "चुटकी नमक": "salt",

        "हरी मिर्च": "green chilli",
        "हरी मिर्ची": "green chilli",

        "सूखी लाल मिर्च": "dry red chilli",
        "सुखी लाल मिर्च": "dry red chilli",

        "लाल मिर्च": "red chilli",

        "प्याज": "onion",
        "प्याज़": "onion",

        "टमाटर": "tomato",

        "लहसुन": "garlic",

        "अदरक": "ginger",

        "हरा धनिया": "coriander leaves",
        "धनिया पत्ती": "coriander leaves",

        "धनिया": "coriander seeds",

        "जीरा": "cumin seeds",

        "राई": "mustard seeds",

        "हींग": "asafoetida",

        "हल्दी": "turmeric powder",

        "तेल": "cooking oil",

        "चावल": "rice",

        "दूध": "milk",

        "दही": "curd",

        "चीनी": "sugar"
    }

    for hindi, english in hindi_map.items():

        if hindi in text:

            text = english

            break

    # --------------------------------------------------------
    # Remove quantity phrases
    # --------------------------------------------------------

    text = re.sub(
        r"\b\d+(?:\.\d+)?\s*"
        r"(?:kg|kgs|kilograms?|grams?|g|"
        r"ml|milliliters?|millilitres?|"
        r"liters?|litres?|l|"
        r"cups?|cup|"
        r"tablespoons?|tbsp|"
        r"teaspoons?|tsp)\b",
        " ",
        text
    )

    # Fractions
    text = re.sub(
        r"\b\d+\s*[-/]\s*\d+\b",
        " ",
        text
    )

    # Numbers
    text = re.sub(
        r"\b\d+(?:\.\d+)?\b",
        " ",
        text
    )

    # --------------------------------------------------------
    # Remove preparation words
    # --------------------------------------------------------

    preparation = [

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
        "de seeded",
        "de-seeded",

        "freshly ground",
        "ground",

        "to taste",
        "as per taste",
        "as required",
        "as needed",

        "for garnish",
        "for garnishing",
        "for serving",
        "for cooking",
        "for frying"
    ]

    for word in preparation:

        text = re.sub(
            rf"\b{re.escape(word)}\b",
            " ",
            text
        )

    # --------------------------------------------------------
    # Remove measurement words
    # --------------------------------------------------------

    measurement_words = [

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
        "slices",

        "clove",
        "cloves"
    ]

    for word in measurement_words:

        text = re.sub(
            rf"\b{re.escape(word)}\b",
            " ",
            text
        )

    # --------------------------------------------------------
    # Common aliases
    # --------------------------------------------------------

    aliases = {

        # vegetables
        "onions": "onion",
        "tomatoes": "tomato",
        "potatoes": "potato",
        "carrots": "carrot",

        # chillies
        "green chillies": "green chilli",
        "green chilies": "green chilli",
        "green chili": "green chilli",

        "red chillies": "red chilli",
        "red chilies": "red chilli",
        "red chili": "red chilli",

        "dry red chillies": "dry red chilli",
        "dry red chilies": "dry red chilli",

        # dairy
        "dahi": "curd",
        "yogurt": "curd",
        "yoghurt": "curd",

        # flour
        "besan": "gram flour",
        "gram flour": "gram flour",

        "maida": "all purpose flour",

        # spices
        "jeera": "cumin seeds",
        "cumin seed": "cumin seeds",

        "dhaniya": "coriander seeds",

        "saunf": "fennel seeds",

        "dalchini": "cinnamon stick",

        "tej patta": "bay leaf",

        "hing": "asafoetida",

        # nuts
        "cashews": "cashew",
        "cashew nuts": "cashew",

        "almonds": "almond",
        "almond nuts": "almond",

        # oils
        "extra virgin olive oil": "olive oil",

        "cooking oil": "oil",

        # coconut
        "fresh coconut": "coconut",

        # meat
        "chicken pieces": "chicken",

        # garlic
        "garlic cloves": "garlic",

        # ginger garlic
        "ginger garlic paste":
            "ginger garlic paste"
    }

    text = text.strip()

    if text in aliases:

        text = aliases[text]

    # --------------------------------------------------------
    # Duplicate word patterns
    # --------------------------------------------------------

    replacements = {

        "cloves garlic": "garlic",
        "clove garlic": "garlic",

        "onion onions": "onion",
        "tomato tomatoes": "tomato",

        "green chilli green chillies":
            "green chilli",

        "coriander coriander leaves":
            "coriander leaves",

        "cumin seeds cumin":
            "cumin seeds",

        "turmeric powder turmeric":
            "turmeric powder",

        "curd dahi yogurt":
            "curd",

        "cardamom pods seeds":
            "cardamom",

        "cinnamon stick dalchini":
            "cinnamon stick"
    }

    if text in replacements:

        text = replacements[text]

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
# APPLY NORMALIZATION
# ============================================================

print()
print("Normalizing ingredient names...")

df["normalized_ingredient"] = (
    df["ingredient"]
    .apply(normalize_ingredient)
)


# Remove empty rows

df = df[
    df["normalized_ingredient"].str.len() > 0
].copy()


# ============================================================
# COMBINE DUPLICATES
# ============================================================

print("Combining duplicate ingredient names...")

master = (
    df.groupby(
        "normalized_ingredient",
        as_index=False
    )["frequency"]
    .sum()
)


master = master.sort_values(
    "frequency",
    ascending=False
).reset_index(
    drop=True
)


# ============================================================
# ADD NUTRITION COLUMNS
# ============================================================

master["nutrition_status"] = "MISSING"

master["calories_per_100g"] = pd.NA

master["protein_per_100g"] = pd.NA

master["carbohydrates_per_100g"] = pd.NA

master["fat_per_100g"] = pd.NA

master["fiber_per_100g"] = pd.NA

master["source"] = ""


# Rename

master = master.rename(
    columns={
        "normalized_ingredient":
            "ingredient"
    }
)


# ============================================================
# SAVE
# ============================================================

master.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)


# ============================================================
# REPORT
# ============================================================

print()
print("=" * 70)
print("          NORMALIZATION COMPLETED")
print("=" * 70)

print()
print(
    "Original unique ingredients:",
    len(df)
)

print(
    "Normalized unique ingredients:",
    len(master)
)

print(
    "Total ingredient occurrences:",
    int(master["frequency"].sum())
)

print()
print("Saved to:")
print(OUTPUT_FILE)


# ============================================================
# TOP INGREDIENTS
# ============================================================

print()
print("=" * 70)
print("          TOP 100 NORMALIZED INGREDIENTS")
print("=" * 70)

print(
    master[
        [
            "ingredient",
            "frequency"
        ]
    ]
    .head(100)
    .to_string(index=False)
)


# ============================================================
# DONE
# ============================================================

print()
print("=" * 70)
print("                         DONE")
print("=" * 70)