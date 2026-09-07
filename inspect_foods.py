import pandas as pd
import os

folder = os.path.dirname(os.path.abspath(__file__))

file_path = os.path.join(
    folder,
    "food_nutrition_cleaned.csv"
)

df = pd.read_csv(file_path)

print("Total foods:", len(df))

print("\nFirst 50 food names:")
print(df["Dish Name"].head(50).to_string(index=False))