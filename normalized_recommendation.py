import pandas as pd
import os


# --------------------------------
# Find project folder
# --------------------------------

folder = os.path.dirname(os.path.abspath(__file__))


# --------------------------------
# Load food dataset
# --------------------------------

food_path = os.path.join(
    folder,
    "food_nutrition_cleaned.csv"
)

df = pd.read_csv(food_path)

print("Food dataset loaded successfully!")
print("Number of foods:", len(df))


# --------------------------------
# Find Folate column
# --------------------------------

folate_column = [
    col for col in df.columns
    if "Folate" in col
][0]

print("Folate column:", folate_column)


# --------------------------------
# Blood report values
# --------------------------------

hemoglobin = 10.5
hba1c = 5.4
cholesterol = 220


# --------------------------------
# Determine health status
# --------------------------------

if hemoglobin < 12:
    hemoglobin_status = "Low"
else:
    hemoglobin_status = "Normal"


if hba1c < 5.7:
    hba1c_status = "Normal"
elif hba1c < 6.5:
    hba1c_status = "Elevated"
else:
    hba1c_status = "High"


if cholesterol < 200:
    cholesterol_status = "Normal"
elif cholesterol < 240:
    cholesterol_status = "Borderline High"
else:
    cholesterol_status = "High"


# --------------------------------
# Display blood report
# --------------------------------

print("\n----------------------------------")
print("Blood Report Analysis")
print("----------------------------------")

print("Hemoglobin:", hemoglobin, "-", hemoglobin_status)
print("HbA1c:", hba1c, "-", hba1c_status)
print("Total Cholesterol:", cholesterol, "-", cholesterol_status)


# --------------------------------
# Normalize nutrient values
# --------------------------------

nutrients = [
    "Iron (mg)",
    folate_column,
    "Vitamin C (mg)",
    "Fibre (g)",
    "Fats (g)",
    "Free Sugar (g)",
    "Carbohydrates (g)"
]


for nutrient in nutrients:

    minimum = df[nutrient].min()
    maximum = df[nutrient].max()

    if maximum != minimum:

        df[nutrient + "_Normalized"] = (
            (df[nutrient] - minimum)
            / (maximum - minimum)
        )

    else:

        df[nutrient + "_Normalized"] = 0


# --------------------------------
# Create recommendation score
# --------------------------------

df["Recommendation_Score"] = 0.0


# --------------------------------
# Low Hemoglobin
# --------------------------------

if hemoglobin_status == "Low":

    df["Recommendation_Score"] += (
        df["Iron (mg)_Normalized"] * 3
        + df[folate_column + "_Normalized"] * 2
        + df["Vitamin C (mg)_Normalized"] * 2
    )


# --------------------------------
# Elevated / High HbA1c
# --------------------------------

if hba1c_status in ["Elevated", "High"]:

    df["Recommendation_Score"] += (
        df["Fibre (g)_Normalized"] * 3
        - df["Free Sugar (g)_Normalized"] * 2
        - df["Carbohydrates (g)_Normalized"] * 1
    )


# --------------------------------
# Borderline / High Cholesterol
# --------------------------------

if cholesterol_status in ["Borderline High", "High"]:

    df["Recommendation_Score"] += (
        df["Fibre (g)_Normalized"] * 3
        - df["Fats (g)_Normalized"] * 2
    )


# --------------------------------
# Sort foods
# --------------------------------

recommended_foods = df.sort_values(
    by="Recommendation_Score",
    ascending=False
)


# --------------------------------
# Display top 10
# --------------------------------

print("\n----------------------------------")
print("Top 10 Recommended Foods")
print("----------------------------------")

print(
    recommended_foods[
        [
            "Dish Name",
            "Iron (mg)",
            folate_column,
            "Vitamin C (mg)",
            "Fibre (g)",
            "Fats (g)",
            "Recommendation_Score"
        ]
    ].head(10).to_string(index=False)
)


print("\nRecommendation analysis completed successfully!")