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
# Create health condition categories
# --------------------------------

def anemia_status(hb):

    if hb < 12:
        return "Low"

    else:
        return "Normal"


def hba1c_status(value):

    if value < 5.7:
        return "Normal"

    elif value < 6.5:
        return "Elevated"

    else:
        return "High"


def cholesterol_status(value):

    if value < 200:
        return "Normal"

    elif value < 240:
        return "Borderline"

    else:
        return "High"


# --------------------------------
# Apply the categories
# --------------------------------

health["Hemoglobin_Status"] = health["Hemoglobin"].apply(
    anemia_status
)

health["HbA1c_Status"] = health["HbA1c"].apply(
    hba1c_status
)

health["Cholesterol_Status"] = health["Total_Cholesterol"].apply(
    cholesterol_status
)


# --------------------------------
# Display results
# --------------------------------

print("\nHealth conditions:")

print(
    health[
        [
            "Hemoglobin_Status",
            "HbA1c_Status",
            "Cholesterol_Status"
        ]
    ].head(10)
)


# --------------------------------
# Save ML health dataset
# --------------------------------

health.to_csv(
    os.path.join(folder, "ml_health_dataset.csv"),
    index=False
)

print("\nML health dataset created successfully!")