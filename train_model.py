import pandas as pd
import os

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report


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
print("Dataset shape:", df.shape)


# --------------------------------
# Find Folate column automatically
# --------------------------------

folate_column = [
    col for col in df.columns
    if "Folate" in col
][0]

print("Folate column found:", folate_column)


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
# Split dataset
# --------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))


# --------------------------------
# Create Random Forest model
# --------------------------------

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)


# --------------------------------
# Train model
# --------------------------------

model.fit(X_train, y_train)

print("\nRandom Forest model trained successfully!")


# --------------------------------
# Make predictions
# --------------------------------

y_pred = model.predict(X_test)


# --------------------------------
# Calculate accuracy
# --------------------------------

accuracy = accuracy_score(
    y_test,
    y_pred
)

print("\nModel Accuracy:", round(accuracy * 100, 2), "%")


# --------------------------------
# Confusion Matrix
# --------------------------------

print("\nConfusion Matrix:")

cm = confusion_matrix(
    y_test,
    y_pred
)

print(cm)


# --------------------------------
# Classification Report
# --------------------------------

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        y_pred
    )
)