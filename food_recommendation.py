import pandas as pd
import os

# -----------------------------
# Load food dataset
# -----------------------------

folder = os.path.dirname(os.path.abspath(__file__))

file_path = os.path.join(
    folder,
    "food_nutrition_cleaned.csv"
)

df = pd.read_csv(file_path)

print("Food dataset loaded successfully!")
print("Number of foods:", len(df))


# Find Folate column automatically
folate_column = [col for col in df.columns if "Folate" in col][0]


# -----------------------------
# Blood Report Values
# -----------------------------

hemoglobin = 10.5
hba1c = 5.4
cholesterol = 220


# -----------------------------
# Determine health status
# -----------------------------

if hemoglobin < 12:
    hemoglobin_status = "Low"
elif hemoglobin <= 17:
    hemoglobin_status = "Normal"
else:
    hemoglobin_status = "High"


if hba1c < 5.7:
    hba1c_status = "Normal"
elif hba1c < 6.5:
    hba1c_status = "Elevated"
else:
    hba1c_status = "High"


if cholesterol < 200:
    cholesterol_status = "Desirable"
elif cholesterol < 240:
    cholesterol_status = "Borderline High"
else:
    cholesterol_status = "High"


# -----------------------------
# Display blood report status
# -----------------------------

print("----------------------------------")
print("Blood Report Status")
print("----------------------------------")

print("Hemoglobin:", hemoglobin_status)
print("HbA1c:", hba1c_status)
print("Total Cholesterol:", cholesterol_status)


# -----------------------------
# Personalized Food Score
# -----------------------------

df["Food_Score"] = 0


# If Hemoglobin is low
if hemoglobin_status == "Low":

    df["Food_Score"] += df["Iron (mg)"] * 3
    df["Food_Score"] += df[folate_column] * 1.5
    df["Food_Score"] += df["Vitamin C (mg)"] * 1.5


# If HbA1c is elevated/high
if hba1c_status in ["Elevated", "High"]:

    df["Food_Score"] += df["Fibre (g)"] * 3
    df["Food_Score"] -= df["Free Sugar (g)"] * 2
    df["Food_Score"] -= df["Carbohydrates (g)"] * 0.5


# If cholesterol is borderline/high
if cholesterol_status in ["Borderline High", "High"]:

    df["Food_Score"] += df["Fibre (g)"] * 2
    df["Food_Score"] -= df["Fats (g)"] * 1
    df["Food_Score"] -= df["Calories (kcal)"] * 0.01


# -----------------------------
# Get recommendations
# -----------------------------
 
# -----------------------------
# Get recommendations
# -----------------------------

recommended_foods = df.sort_values(
    by="Food_Score",
    ascending=False
)


print("----------------------------------")
print("Personalized Food Recommendations")
print("----------------------------------")


# Show top 10 foods
top_foods = recommended_foods.head(10)


for index, row in top_foods.iterrows():

    reasons = []

    # Reason for low Hemoglobin
    if hemoglobin_status == "Low":

        if row["Iron (mg)"] > df["Iron (mg)"].median():
            reasons.append("High Iron")

        if row[folate_column] > df[folate_column].median():
            reasons.append("Good Folate")

        if row["Vitamin C (mg)"] > df["Vitamin C (mg)"].median():
            reasons.append("Good Vitamin C")


    # Reason for elevated/high HbA1c
    if hba1c_status in ["Elevated", "High"]:

        if row["Fibre (g)"] > df["Fibre (g)"].median():
            reasons.append("High Fibre")

        if row["Free Sugar (g)"] < df["Free Sugar (g)"].median():
            reasons.append("Lower Free Sugar")


    # Reason for high cholesterol
    if cholesterol_status in ["Borderline High", "High"]:

        if row["Fibre (g)"] > df["Fibre (g)"].median():
            reasons.append("High Fibre")

        if row["Fats (g)"] < df["Fats (g)"].median():
            reasons.append("Lower Fat")


    print("\nFood:", row["Dish Name"])
    print("Food Score:", round(row["Food_Score"], 2))

    if reasons:
        print("Why recommended:")
        for reason in reasons:
            print(" -", reason)
    else:
        print("Why recommended: Nutritionally suitable based on the current profile")