import pandas as pd
import os

# Find the folder where this Python file is located
folder = os.path.dirname(os.path.abspath(__file__))

# Food dataset path
file_path = os.path.join(
    folder,
    "Indian_Food_Nutrition_Processed.csv"
)

# Read the dataset
df = pd.read_csv(file_path)

print("Original Dataset Shape:")
print(df.shape)

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Rows:")
print(df.duplicated().sum())

print("\nBasic Statistics:")
print(df.describe())

# Find all numerical columns automatically
numeric_columns = df.select_dtypes(include="number").columns

# Fill missing numerical values with median
for column in numeric_columns:
    df[column] = df[column].fillna(df[column].median())

print("\nMissing Values After Cleaning:")
print(df.isnull().sum())

# Save cleaned dataset
output_path = os.path.join(
    folder,
    "food_nutrition_cleaned.csv"
)

df.to_csv(output_path, index=False)

print("\n----------------------------------")
print("Food dataset cleaned successfully!")
print("----------------------------------")

print("\nCleaned Dataset Shape:")
print(df.shape)