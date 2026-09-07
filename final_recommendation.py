import pandas as pd
import os

# ==========================================
# 1. LOAD FOOD DATASET
# ==========================================

folder = os.path.dirname(os.path.abspath(__file__))

file_path = os.path.join(
    folder,
    "food_nutrition_filtered.csv"
)

df = pd.read_csv(file_path)

print("Food dataset loaded successfully!")
print("Total foods available:", len(df))


# ==========================================
# 2. SAMPLE BLOOD REPORT VALUES
# ==========================================

# These are sample values for testing.
# Later, these values will come from the
# uploaded blood report.

hemoglobin = 10.5
hba1c = 5.4
cholesterol = 220


# ==========================================
# 3. IDENTIFY NUTRITIONAL REQUIREMENTS
# ==========================================

needs = []

# Low hemoglobin
if hemoglobin < 12:
    needs.append("Iron")
    needs.append("Folate")
    needs.append("Vitamin C")

# Elevated or high HbA1c
if hba1c >= 5.7:
    needs.append("Fibre")

# High or borderline cholesterol
if cholesterol >= 200:
    needs.append("Fibre")

# Remove duplicate requirements
needs = list(set(needs))

print("\nNutritional requirements:")
print(needs)


# ==========================================
# 4. FIND FOLATE COLUMN AUTOMATICALLY
# ==========================================

# The dataset has an encoding issue with the
# microgram symbol (µ), so we find the column
# using the word "Folate".

folate_columns = [
    col for col in df.columns
    if "Folate" in col
]

if len(folate_columns) == 0:
    print("\nFolate column not found!")
    print("Available columns:")
    print(df.columns.tolist())
    exit()

folate_column = folate_columns[0]

print("\nFolate column detected as:")
print(folate_column)


# ==========================================
# 5. NORMALIZE NUTRIENT VALUES
# ==========================================

nutrients = [
    "Iron (mg)",
    folate_column,
    "Vitamin C (mg)",
    "Fibre (g)"
]

for nutrient in nutrients:

    minimum = df[nutrient].min()
    maximum = df[nutrient].max()

    # Avoid division by zero
    if maximum == minimum:
        df[nutrient + "_norm"] = 0
    else:
        df[nutrient + "_norm"] = (
            (df[nutrient] - minimum) /
            (maximum - minimum)
        )


# ==========================================
# 6. CALCULATE FOOD SUITABILITY SCORE
# ==========================================

df["Score"] = 0.0

# Iron is important when hemoglobin is low
if "Iron" in needs:
    df["Score"] += (
        df["Iron (mg)_norm"] * 0.35
    )

# Folate is important when hemoglobin is low
if "Folate" in needs:
    df["Score"] += (
        df[folate_column + "_norm"] * 0.25
    )

# Vitamin C supports the iron-focused recommendation
if "Vitamin C" in needs:
    df["Score"] += (
        df["Vitamin C (mg)_norm"] * 0.20
    )

# Fibre is prioritized for elevated HbA1c
# or higher cholesterol
if "Fibre" in needs:
    df["Score"] += (
        df["Fibre (g)_norm"] * 0.20
    )


# ==========================================
# 7. GET TOP 10 RECOMMENDATIONS
# ==========================================

recommendations = df.sort_values(
    by="Score",
    ascending=False
).head(10)


# ==========================================
# 8. DISPLAY RESULTS
# ==========================================

print("\n==========================================")
print("TOP 10 RECOMMENDED FOODS")
print("==========================================\n")

for index, row in recommendations.iterrows():

    print(
        f"{row['Dish Name']}\n"
        f"  Score       : {row['Score']:.3f}\n"
        f"  Iron        : {row['Iron (mg)']:.2f} mg\n"
        f"  Folate      : {row[folate_column]:.2f} µg\n"
        f"  Vitamin C   : {row['Vitamin C (mg)']:.2f} mg\n"
        f"  Fibre       : {row['Fibre (g)']:.2f} g\n"
    )


# ==========================================
# 9. DISPLAY BLOOD REPORT VALUES
# ==========================================

print("==========================================")
print("BLOOD REPORT VALUES USED")
print("==========================================")

print(f"Hemoglobin       : {hemoglobin}")
print(f"HbA1c            : {hba1c}")
print(f"Total Cholesterol: {cholesterol}")

print("\nRecommendation system completed successfully!")