import pandas as pd
import os

# --------------------------------
# Find project folder
# --------------------------------

folder = os.path.dirname(os.path.abspath(__file__))

health_path = os.path.join(
    folder,
    "health_report_cleaned.csv"
)

food_path = os.path.join(
    folder,
    "food_nutrition_cleaned.csv"
)


# --------------------------------
# Load datasets
# --------------------------------

health = pd.read_csv(health_path)
food = pd.read_csv(food_path)

print("Health dataset:", health.shape)
print("Food dataset:", food.shape)


# --------------------------------
# Find Folate column automatically
# --------------------------------

folate_column = [
    col for col in food.columns
    if "Folate" in col
][0]

print("Folate column found:", folate_column)


# --------------------------------
# Select health columns
# --------------------------------

health = health[
    [
        "Hemoglobin",
        "HbA1c",
        "Total_Cholesterol"
    ]
]


# --------------------------------
# Take a sample of health records
# --------------------------------

health = health.sample(
    n=1000,
    random_state=42
).reset_index(drop=True)

print("Health records selected:", len(health))


# --------------------------------
# Take a sample of foods
# --------------------------------

food = food.sample(
    n=200,
    random_state=42
).reset_index(drop=True)

print("Foods selected:", len(food))


# --------------------------------
# Create combinations
# --------------------------------

health["key"] = 1
food["key"] = 1

training_data = pd.merge(
    health,
    food,
    on="key"
)

training_data = training_data.drop(
    columns=["key"]
)

print("Training dataset created!")
print("Training dataset shape:", training_data.shape)


# --------------------------------
# Create FLOAT suitability score
# --------------------------------

training_data["Suitability_Score"] = 0.0


# --------------------------------
# Low Hemoglobin
# --------------------------------

hemoglobin_mask = training_data["Hemoglobin"] < 12

training_data.loc[
    hemoglobin_mask,
    "Suitability_Score"
] += (
    training_data.loc[hemoglobin_mask, "Iron (mg)"] * 3
    + training_data.loc[hemoglobin_mask, folate_column] * 1.5
    + training_data.loc[hemoglobin_mask, "Vitamin C (mg)"] * 1.5
)


# --------------------------------
# Elevated / High HbA1c
# --------------------------------

hba1c_mask = training_data["HbA1c"] >= 5.7

training_data.loc[
    hba1c_mask,
    "Suitability_Score"
] += (
    training_data.loc[hba1c_mask, "Fibre (g)"] * 3
    - training_data.loc[hba1c_mask, "Free Sugar (g)"] * 2
    - training_data.loc[hba1c_mask, "Carbohydrates (g)"] * 0.5
)


# --------------------------------
# Borderline / High Cholesterol
# --------------------------------

cholesterol_mask = training_data["Total_Cholesterol"] >= 200

training_data.loc[
    cholesterol_mask,
    "Suitability_Score"
] += (
    training_data.loc[cholesterol_mask, "Fibre (g)"] * 2
    - training_data.loc[cholesterol_mask, "Fats (g)"]
    - training_data.loc[cholesterol_mask, "Calories (kcal)"] * 0.01
)


# --------------------------------
# Create ML target
# --------------------------------

training_data["Food_Suitability"] = training_data[
    "Suitability_Score"
].apply(
    lambda x: "Suitable"
    if x > 10
    else "Less Suitable"
)


# --------------------------------
# Save training dataset
# --------------------------------

output_path = os.path.join(
    folder,
    "ml_training_dataset.csv"
)

training_data.to_csv(
    output_path,
    index=False
)


# --------------------------------
# Display results
# --------------------------------

print("\nTraining dataset preview:")

print(
    training_data[
        [
            "Hemoglobin",
            "HbA1c",
            "Total_Cholesterol",
            "Dish Name",
            "Suitability_Score",
            "Food_Suitability"
        ]
    ].head(10)
)


print("\nFood suitability distribution:")

print(
    training_data["Food_Suitability"].value_counts()
)


print("\nML training dataset saved successfully!")