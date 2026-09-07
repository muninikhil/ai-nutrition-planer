import pandas as pd
import os
import pickle

folder = os.path.dirname(os.path.abspath(__file__))

# Load model
model_path = os.path.join(folder, "food_suitability_regression_model.pkl")
features_path = os.path.join(folder, "regression_model_features.pkl")
food_path = os.path.join(folder, "food_nutrition_filtered.csv")

with open(model_path, "rb") as file:
    model = pickle.load(file)

with open(features_path, "rb") as file:
    features = pickle.load(file)

df = pd.read_csv(food_path)

folate_column = [col for col in df.columns if "Folate" in col][0]

# Example blood report values
hemoglobin = 10.5
hba1c = 6.1
cholesterol = 225

# Add blood values to every food
df["Hemoglobin"] = hemoglobin
df["HbA1c"] = hba1c
df["Total_Cholesterol"] = cholesterol

# Make predictions
X = df[features]

df["Predicted_Suitability"] = model.predict(X)

# Remove unwanted food items
unwanted_words = [
    "powder", "masala", "blend", "spice", "pickle",
    "sauce", "syrup", "tea", "coffee"
]

def is_suitable_food(name):
    name = str(name).lower()

    for word in unwanted_words:
        if word in name:
            return False

    return True

df = df[df["Dish Name"].apply(is_suitable_food)]

# Sort by ML predicted score
recommendations = df.sort_values(
    by="Predicted_Suitability",
    ascending=False
).head(5)

print("\n==============================")
print("ML FOOD RECOMMENDATIONS")
print("==============================")

print("\nBlood Report:")
print("Hemoglobin        :", hemoglobin)
print("HbA1c             :", hba1c)
print("Total Cholesterol :", cholesterol)

print("\nTOP 5 RECOMMENDED FOODS")
print("==============================")

for _, row in recommendations.iterrows():

    print(f"\n{row['Dish Name']}")
    print(f"  ML Score  : {row['Predicted_Suitability']:.3f}")
    print(f"  Iron      : {row['Iron (mg)']:.2f} mg")
    print(f"  Folate    : {row[folate_column]:.2f} µg")
    print(f"  Vitamin C : {row['Vitamin C (mg)']:.2f} mg")
    print(f"  Fibre     : {row['Fibre (g)']:.2f} g")