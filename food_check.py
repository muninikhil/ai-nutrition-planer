import pandas as pd
import os

# Get the folder where this Python file is located
folder = os.path.dirname(os.path.abspath(__file__))

# Create the complete path to the CSV file
file_path = os.path.join(folder, "Indian_Food_Nutrition_Processed.csv")

# Read the dataset
df = pd.read_csv(file_path)

print("Dataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nFirst 5 Rows:")
print(df.head())

print("\nDataset Information:")
df.info()