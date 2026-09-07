import pandas as pd
import os
import pickle

from sklearn.ensemble import RandomForestClassifier


# --------------------------------
# Find project folder
# --------------------------------

folder = os.path.dirname(os.path.abspath(__file__))

file_path = os.path.join(
    folder,
    "ml_training_dataset.csv"
)


# --------------------------------
# Load dataset
# --------------------------------

df = pd.read_csv(file_path)

print("Dataset loaded successfully!")


# --------------------------------
# Find Folate column
# --------------------------------

folate_column = [
    col for col in df.columns
    if "Folate" in col
][0]


# --------------------------------
# Select features
# --------------------------------

features = [
    "Hemoglobin",
    "HbA1c",
    "Total_Cholesterol",
    "Calories (kcal)",
    "Carbohydrates (g)",
    "Protein (g)",
    "Fats (g)",
    "Free Sugar (g)",
    "Fibre (g)",
    "Sodium (mg)",
    "Calcium (mg)",
    "Iron (mg)",
    "Vitamin C (mg)",
    folate_column
]


X = df[features]

y = df["Food_Suitability"]


# --------------------------------
# Train Random Forest
# --------------------------------

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X, y)

print("Random Forest trained successfully!")


# --------------------------------
# Save model
# --------------------------------

model_path = os.path.join(
    folder,
    "diet_model.pkl"
)

with open(model_path, "wb") as file:
    pickle.dump(model, file)


# --------------------------------
# Save feature names
# --------------------------------

features_path = os.path.join(
    folder,
    "model_features.pkl"
)

with open(features_path, "wb") as file:
    pickle.dump(features, file)


print("\nModel saved successfully!")
print("Model file:", model_path)

print("\nFeature list saved successfully!")
print("Feature file:", features_path)