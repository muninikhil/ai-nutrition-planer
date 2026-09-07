import pandas as pd
import os

from sklearn.ensemble import RandomForestClassifier

# Find project folder
folder = os.path.dirname(os.path.abspath(__file__))

# Load dataset
file_path = os.path.join(folder, "ml_training_dataset.csv")
df = pd.read_csv(file_path)

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)

# Find Folate column
folate_column = [col for col in df.columns if "Folate" in col][0]

# Features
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

# Input and output
X = df[features]
y = df["Food_Suitability"]

# Train model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X, y)

print("\nModel trained successfully!")

# Feature importance
importance = pd.DataFrame({
    "Feature": features,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nFeature Importance:")
print(importance.to_string(index=False))