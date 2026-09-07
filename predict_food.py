import pandas as pd
import os
import pickle


# --------------------------------
# Find project folder
# --------------------------------

folder = os.path.dirname(os.path.abspath(__file__))


# --------------------------------
# Load saved model
# --------------------------------

model_path = os.path.join(
    folder,
    "diet_model.pkl"
)

features_path = os.path.join(
    folder,
    "model_features.pkl"
)

with open(model_path, "rb") as file:
    model = pickle.load(file)

with open(features_path, "rb") as file:
    features = pickle.load(file)


print("ML model loaded successfully!")


# --------------------------------
# Example blood report
# --------------------------------

hemoglobin = 10.5
hba1c = 5.4
cholesterol = 220


# --------------------------------
# Load food dataset
# --------------------------------

food_path = os.path.join(
    folder,
    "food_nutrition_cleaned.csv"
)

food = pd.read_csv(food_path)


# Find Folate column
folate_column = [
    col for col in food.columns
    if "Folate" in col
][0]


# --------------------------------
# Make prediction for each food
# --------------------------------

predictions = []

for index, row in food.iterrows():

    input_data = pd.DataFrame([[
        hemoglobin,
        hba1c,
        cholesterol,
        row["Calories (kcal)"],
        row["Carbohydrates (g)"],
        row["Protein (g)"],
        row["Fats (g)"],
        row["Free Sugar (g)"],
        row["Fibre (g)"],
        row["Sodium (mg)"],
        row["Calcium (mg)"],
        row["Iron (mg)"],
        row["Vitamin C (mg)"],
        row[folate_column]
    ]], columns=features)

    prediction = model.predict(input_data)[0]

    predictions.append(prediction)


# Add predictions to food dataset
food["ML_Prediction"] = predictions


# --------------------------------
# Display suitable foods
# --------------------------------

recommended_foods = food[
    food["ML_Prediction"] == "Suitable"
]


print("\n----------------------------------")
print("Blood Report")
print("----------------------------------")

print("Hemoglobin:", hemoglobin)
print("HbA1c:", hba1c)
print("Total Cholesterol:", cholesterol)


print("\n----------------------------------")
print("ML Food Recommendations")
print("----------------------------------")

print(
    recommended_foods[
        [
            "Dish Name",
            "Iron (mg)",
            folate_column,
            "Vitamin C (mg)",
            "Fibre (g)",
            "Fats (g)"
        ]
    ].head(10).to_string(index=False)
)