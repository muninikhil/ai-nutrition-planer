import os
import re
import pandas as pd

# ================================================================
# STEP 3 - IMPROVED RECIPE FOOD CATEGORY CLASSIFIER
# ================================================================

print("=" * 75)
print("        IMPROVED RECIPE FOOD CATEGORY CLASSIFICATION")
print("=" * 75)

# ================================================================
# PROJECT PATHS
# ================================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RECIPE_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "indian_recipes_cleaned.csv"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "processed",
    "recipes_categorized.csv"
)

# ================================================================
# CHECK INPUT
# ================================================================

if not os.path.exists(RECIPE_FILE):

    print("\nERROR: Recipe dataset not found.")
    print("Expected:")
    print(RECIPE_FILE)

    raise SystemExit(1)

# ================================================================
# LOAD DATASET
# ================================================================

print("\nLoading recipe dataset...")

df = pd.read_csv(
    RECIPE_FILE,
    encoding="utf-8-sig"
)

print("Recipes found:", len(df))

# ================================================================
# FIND INGREDIENT COLUMN
# ================================================================

ingredient_column = None

possible_columns = [
    "Ingredients",
    "ingredients",
    "TranslatedIngredients",
    "translatedingredients",
    "Ingredient",
    "ingredient"
]

for column in possible_columns:

    if column in df.columns:

        ingredient_column = column
        break

if ingredient_column is None:

    print("\nERROR: Ingredients column not found.")

    print("\nAvailable columns:")
    print(df.columns.tolist())

    raise SystemExit(1)

print("Using ingredient column:", ingredient_column)

# ================================================================
# TEXT NORMALIZATION
# ================================================================

def normalize_text(text):

    if pd.isna(text):
        return ""

    text = str(text).lower()

    # Normalize common separators
    text = text.replace("&", " and ")
    text = text.replace("/", " ")
    text = text.replace("-", " ")
    text = text.replace("_", " ")

    # Remove punctuation
    text = re.sub(r"[^a-z0-9\u0900-\u097f\s]", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ================================================================
# NON-VEGETARIAN INGREDIENTS
# ================================================================

NON_VEG_KEYWORDS = [

    # ------------------------------------------------------------
    # CHICKEN
    # ------------------------------------------------------------

    "chicken",
    "chicken breast",
    "chicken thigh",
    "chicken leg",
    "chicken wing",
    "chicken liver",
    "chicken mince",
    "poultry",

    # Hindi
    "चिकन",
    "मुर्गी",
    "मुर्गा",

    # ------------------------------------------------------------
    # MUTTON / GOAT / LAMB
    # ------------------------------------------------------------

    "mutton",
    "goat meat",
    "goat",
    "lamb",

    "मटन",
    "बकरा",
    "बकरी",

    # ------------------------------------------------------------
    # BEEF / PORK
    # ------------------------------------------------------------

    "beef",
    "pork",
    "veal",

    "बीफ",
    "पोर्क",

    # ------------------------------------------------------------
    # FISH
    # ------------------------------------------------------------

    "fish",
    "salmon",
    "tuna",
    "sardine",
    "anchovy",
    "pomfret",
    "rohu",
    "katla",
    "hilsa",
    "maach",
    "mach",

    "मछली",
    "मछली",
    "माछ",

    # ------------------------------------------------------------
    # SEAFOOD
    # ------------------------------------------------------------

    "prawn",
    "prawns",
    "shrimp",
    "crab",
    "lobster",
    "squid",
    "octopus",
    "clam",
    "oyster",

    "झींगा",
    "प्रॉन",
    "केकड़ा",

    # ------------------------------------------------------------
    # PROCESSED MEAT
    # ------------------------------------------------------------

    "bacon",
    "ham",
    "sausage",
    "salami",
    "pepperoni",
    "meat",
    "mince meat",
    "minced meat",
    "keema",

    "मांस",
    "कीमा",

    # ------------------------------------------------------------
    # OTHER MEAT
    # ------------------------------------------------------------

    "duck",
    "turkey",

    "बतख",

]


# ================================================================
# EGG INGREDIENTS
# ================================================================

EGG_KEYWORDS = [

    "egg",
    "eggs",
    "whole egg",
    "whole eggs",
    "egg white",
    "egg whites",
    "egg yolk",
    "egg yolks",
    "boiled egg",
    "fried egg",
    "scrambled egg",
    "omelette",
    "omelet",
    "omlet",

    # Hindi
    "अंडा",
    "अंडे",
    "अंडे की सफेदी",
    "अंडे की जर्दी",

]


# ================================================================
# DAIRY / ANIMAL-DERIVED INGREDIENTS
# ================================================================

DAIRY_KEYWORDS = [

    # ------------------------------------------------------------
    # MILK
    # ------------------------------------------------------------

    "milk",
    "whole milk",
    "skim milk",
    "toned milk",
    "full cream milk",
    "powdered milk",
    "milk powder",

    "दूध",

    # ------------------------------------------------------------
    # CURD / YOGURT
    # ------------------------------------------------------------

    "curd",
    "yogurt",
    "yoghurt",
    "greek yogurt",
    "hung curd",
    "buttermilk",

    "दही",
    "मट्ठा",

    # ------------------------------------------------------------
    # BUTTER / GHEE
    # ------------------------------------------------------------

    "butter",
    "ghee",
    "clarified butter",

    "मक्खन",
    "घी",

    # ------------------------------------------------------------
    # CREAM
    # ------------------------------------------------------------

    "cream",
    "fresh cream",
    "heavy cream",
    "whipping cream",

    "क्रीम",
    "मलाई",

    # ------------------------------------------------------------
    # CHEESE
    # ------------------------------------------------------------

    "cheese",
    "cheddar",
    "cheddar cheese",
    "mozzarella",
    "mozzarella cheese",
    "parmesan",
    "parmesan cheese",
    "feta",
    "feta cheese",
    "processed cheese",

    "चीज",
    "पनीर",
    "पनीर चीज",

    # ------------------------------------------------------------
    # INDIAN DAIRY
    # ------------------------------------------------------------

    "paneer",
    "cottage cheese",
    "khoya",
    "mawa",
    "khoa",
    "rabri",
    "rabdi",

    "खोया",
    "मावा",
    "रबड़ी",
    "रबड़ी",

    # ------------------------------------------------------------
    # CONDENSED / EVAPORATED MILK
    # ------------------------------------------------------------

    "condensed milk",
    "sweetened condensed milk",
    "evaporated milk",

    "कंडेंस्ड मिल्क",

]


# ================================================================
# NON-VEGAN BUT VEGETARIAN INGREDIENTS
# ================================================================

# These are animal-derived but do NOT make a recipe non-vegetarian.
# They make it vegetarian but NOT vegan.

NON_VEGAN_KEYWORDS = [

    # Dairy
    *DAIRY_KEYWORDS,

    # Egg
    *EGG_KEYWORDS,

    # Honey
    "honey",
    "शहद",

]


# ================================================================
# COMMON VEGAN INGREDIENTS
# ================================================================

# These are intentionally NOT used as a vegan trigger.
# They simply help prevent incorrect assumptions.

VEGAN_SAFE_KEYWORDS = [

    "rice",
    "wheat",
    "atta",
    "flour",
    "dal",
    "lentil",
    "chickpea",
    "chana",
    "rajma",
    "beans",
    "peas",
    "potato",
    "tomato",
    "onion",
    "garlic",
    "ginger",
    "spinach",
    "carrot",
    "coconut",
    "coconut milk",
    "coconut oil",
    "olive oil",
    "sunflower oil",
    "mustard oil",
    "sesame oil",
    "groundnut oil",
    "peanut",
    "cashew",
    "almond",
    "walnut",
    "pistachio",
    "spices",
    "salt",
    "sugar",
    "jaggery",
    "tamarind",
    "lemon",
    "lime",
    "vinegar",
]


# ================================================================
# KEYWORD MATCHING
# ================================================================

def contains_keyword(text, keyword_list):

    for keyword in keyword_list:

        keyword = normalize_text(keyword)

        if not keyword:
            continue

        # Exact word/phrase matching
        pattern = r"(?<![a-z0-9])" + re.escape(keyword) + r"(?![a-z0-9])"

        if re.search(pattern, text):

            return True

    return False


# ================================================================
# SPECIAL FIXES
# ================================================================

def has_egg(text):

    # Avoid treating "eggplant" as egg.
    egg_patterns = [
        r"\begg\b",
        r"\beggs\b",
        r"\bwhole egg\b",
        r"\bwhole eggs\b",
        r"\begg white\b",
        r"\begg yolk\b",
        r"\bboiled egg\b",
        r"\bfried egg\b",
        r"\bscrambled egg\b",
        r"\bomelette\b",
        r"\bomelet\b",
        r"\bomlet\b",
        r"अंडा",
        r"अंडे",
    ]

    for pattern in egg_patterns:

        if re.search(pattern, text):

            return True

    return False


# ================================================================
# RECIPE CLASSIFICATION
# ================================================================

def classify_recipe(ingredients):

    text = normalize_text(ingredients)

    # Empty ingredient list
    if not text:

        return "Unknown"

    # ============================================================
    # 1. NON-VEGETARIAN
    # ============================================================

    if contains_keyword(text, NON_VEG_KEYWORDS):

        return "Non-Vegetarian"

    # ============================================================
    # 2. EGG
    # ============================================================

    egg_present = has_egg(text)

    # If egg is present, classify as Eggetarian.
    # Dairy doesn't change this category.
    if egg_present:

        return "Eggetarian"

    # ============================================================
    # 3. DAIRY / HONEY
    # ============================================================

    non_vegan = contains_keyword(
        text,
        NON_VEGAN_KEYWORDS
    )

    # ============================================================
    # 4. VEGETARIAN
    # ============================================================

    if non_vegan:

        return "Vegetarian"

    # ============================================================
    # 5. VEGAN
    # ============================================================

    return "Vegan"


# ================================================================
# CLASSIFY RECIPES
# ================================================================

print("\n" + "=" * 75)
print("                    CLASSIFYING RECIPES")
print("=" * 75)

categories = []

for index, ingredients in enumerate(df[ingredient_column]):

    category = classify_recipe(ingredients)

    categories.append(category)

    if index == 0 or (index + 1) % 500 == 0:

        print(
            f"Processed {index + 1}/{len(df)}"
        )


df["Food_Category"] = categories


# ================================================================
# SAVE MAIN FILE
# ================================================================

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)


# ================================================================
# CATEGORY COUNTS
# ================================================================

print("\n" + "=" * 75)
print("             CLASSIFICATION COMPLETED")
print("=" * 75)

print("\nTotal recipes:", len(df))

counts = df["Food_Category"].value_counts()

print("\nCategory distribution:")
print(counts.to_string())

# ================================================================
# PERCENTAGES
# ================================================================

percentages = (
    df["Food_Category"]
    .value_counts(normalize=True)
    * 100
)

print("\nPercentages:")

for category, percentage in percentages.items():

    print(
        f"{category:20s} {percentage:.2f}%"
    )


# ================================================================
# SAVE SEPARATE CATEGORY FILES
# ================================================================

print("\n" + "=" * 75)
print("              SAVING CATEGORY FILES")
print("=" * 75)

category_names = [
    "Vegetarian",
    "Eggetarian",
    "Non-Vegetarian",
    "Vegan",
    "Unknown"
]

for category in category_names:

    category_df = df[
        df["Food_Category"] == category
    ]

    if len(category_df) == 0:

        continue

    filename = (
        "recipes_"
        + category.lower().replace("-", "_")
        + ".csv"
    )

    filepath = os.path.join(
        BASE_DIR,
        "datasets",
        "processed",
        filename
    )

    category_df.to_csv(
        filepath,
        index=False,
        encoding="utf-8-sig"
    )

    print(
        f"{category:20s} → {len(category_df):5d} recipes"
    )


# ================================================================
# IMPORTANT TEST RECIPES
# ================================================================

print("\n" + "=" * 75)
print("                 IMPORTANT TESTS")
print("=" * 75)

test_recipe_names = [
    "Gongura Chicken Curry",
    "Hariyali Egg Curry",
    "Lauki Raita",
    "Paneer Butter Masala",
    "Masala Karela Recipe",
    "Pudina Khara Pongal",
    "Aar Macher Jhol"
]

if "RecipeName" in df.columns:

    for recipe_name in test_recipe_names:

        matches = df[
            df["RecipeName"]
            .astype(str)
            .str.contains(
                recipe_name,
                case=False,
                na=False
            )
        ]

        if len(matches) > 0:

            for _, row in matches.head(2).iterrows():

                print(
                    f"{row['RecipeName']} → "
                    f"{row['Food_Category']}"
                )


# ================================================================
# SAMPLE RESULTS
# ================================================================

print("\n" + "=" * 75)
print("                    SAMPLE RESULTS")
print("=" * 75)

sample_columns = []

if "RecipeName" in df.columns:

    sample_columns.append("RecipeName")

sample_columns.append("Food_Category")

print(
    df[sample_columns]
    .head(20)
    .to_string(index=False)
)


# ================================================================
# FINAL
# ================================================================

print("\n" + "=" * 75)
print("                           DONE")
print("=" * 75)

print("\nMain output:")
print(OUTPUT_FILE)

print("\nCategory files saved in:")
print(
    os.path.join(
        BASE_DIR,
        "datasets",
        "processed"
    )
)

print("\nNext step:")
print("Validate category results, then connect recipe nutrition.")