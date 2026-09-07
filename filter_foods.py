import pandas as pd
import os

folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "food_nutrition_cleaned.csv")

df = pd.read_csv(file_path)

# Foods that we don't want as main diet recommendations
exclude_keywords = [
    "powder",
    "masala",
    "pickle",
    "drink",
    "juice",
    "cooler",
    "lemonade",
    "coffee",
    "tea",
    "syrup",
    "sauce",
    "squash"
]

# Remove unwanted food categories
pattern = "|".join(exclude_keywords)

filtered_df = df[
    ~df["Dish Name"].str.lower().str.contains(pattern, na=False)
].copy()

print("Original foods:", len(df))
print("Foods after filtering:", len(filtered_df))

print("\nFirst 50 filtered foods:")
print(filtered_df["Dish Name"].head(50).to_string(index=False))

# Save the filtered dataset
output_path = os.path.join(folder, "food_nutrition_filtered.csv")
filtered_df.to_csv(output_path, index=False)

print("\nFiltered dataset saved successfully!")