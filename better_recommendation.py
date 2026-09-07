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
# Find Folate column automatically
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
# Display blood report analysis
# --------------------------------

print("\n----------------------------------")
print("Blood Report Analysis")
print("----------------------------------")

print("Hemoglobin:", hemoglobin, "-", hemoglobin_status)
print("HbA1c:", hba1c, "-", hba1c_status)
print("Total Cholesterol:", cholesterol, "-", cholesterol_status)


# --------------------------------
# Create recommendation score
# --------------------------------

df["Recommendation_Score"] = 0.0


# --------------------------------
# Low Hemoglobin
# --------------------------------

if hemoglobin_status == "Low":

    df["Recommendation_Score"] += (
        df["Iron (mg)"] * 3
        + df[folate_column] * 1.5
        + df["Vitamin C (mg)"] * 1.5
    )


# --------------------------------
# Elevated / High HbA1c
# --------------------------------

if hba1c_status in ["Elevated", "High"]:

    df["Recommendation_Score"] += (
        df["Fibre (g)"] * 3
        - df["Free Sugar (g)"] * 2
        - df["Carbohydrates (g)"] * 0.5
    )


# --------------------------------
# Borderline / High Cholesterol
# --------------------------------

if cholesterol_status in ["Borderline High", "High"]:

    df["Recommendation_Score"] += (
        df["Fibre (g)"] * 2
        - df["Fats (g)"] * 1
        - df["Calories (kcal)"] * 0.01
    )


# --------------------------------
# Sort foods by score
# --------------------------------

recommended_foods = df.sort_values(
    by="Recommendation_Score",
    ascending=False
)


# --------------------------------
# Display top 10 foods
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
            "Free Sugar (g)",
            "Recommendation_Score"
        ]
    ].head(10).to_string(index=False)
)


print("\nRecommendation analysis completed successfully!")