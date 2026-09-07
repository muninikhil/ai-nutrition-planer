import pandas as pd
import os
import pickle

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score


# --------------------------------
# Find project folder
# --------------------------------

folder = os.path.dirname(os.path.abspath(__file__))

file_path = os.path.join(
    folder,
    "ml_regression_dataset.csv"
)


# --------------------------------
# Load dataset
# --------------------------------

df = pd.read_csv(file_path)

print("Regression dataset loaded successfully!")
print("Dataset shape:", df.shape)


# --------------------------------
# Find Folate column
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

y = df["Suitability_Score"]


# --------------------------------
# Split dataset
# --------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)


print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))


# --------------------------------
# Create Random Forest Regressor
# --------------------------------

model = RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)


# --------------------------------
# Train model
# --------------------------------

print("\nTraining Random Forest Regression model...")

model.fit(X_train, y_train)

print("Model trained successfully!")


# --------------------------------
# Make predictions
# --------------------------------

y_pred = model.predict(X_test)


# --------------------------------
# Evaluate model
# --------------------------------

mse = mean_squared_error(
    y_test,
    y_pred
)

mae = mean_absolute_error(
    y_test,
    y_pred
)

r2 = r2_score(
    y_test,
    y_pred
)


print("\n==============================")
print("MODEL EVALUATION")
print("==============================")

print("Mean Squared Error :", round(mse, 4))
print("Mean Absolute Error:", round(mae, 4))
print("R2 Score           :", round(r2, 4))


# --------------------------------
# Feature importance
# --------------------------------

print("\n==============================")
print("FEATURE IMPORTANCE")
print("==============================")

importance = pd.DataFrame({
    "Feature": features,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print(importance.to_string(index=False))


# --------------------------------
# Save model
# --------------------------------

model_path = os.path.join(
    folder,
    "food_suitability_regression_model.pkl"
)

features_path = os.path.join(
    folder,
    "regression_model_features.pkl"
)


with open(model_path, "wb") as file:
    pickle.dump(model, file)


with open(features_path, "wb") as file:
    pickle.dump(features, file)


print("\n==============================")
print("MODEL SAVED SUCCESSFULLY")
print("==============================")

print("Model:", model_path)
print("Features:", features_path)