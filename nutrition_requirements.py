def get_nutrition_requirements(results):

    requirements = []

    # Low Hemoglobin
    if results["Hemoglobin"] == "Low":
        requirements.extend([
            "Iron",
            "Folate",
            "Vitamin C"
        ])

    # High or elevated HbA1c
    if results["HbA1c"] in ["Elevated", "High"]:
        requirements.extend([
            "Fibre",
            "Low Free Sugar",
            "Controlled Carbohydrates"
        ])

    # High or borderline cholesterol
    if results["Total Cholesterol"] in ["Borderline High", "High"]:
        requirements.extend([
            "Fibre",
            "Moderate Fat",
            "Controlled Calories"
        ])

    return requirements


# Test using our blood report analysis
results = {
    "Hemoglobin": "Low",
    "HbA1c": "Normal",
    "Total Cholesterol": "Borderline High"
}

requirements = get_nutrition_requirements(results)

print("----------------------------------")
print("Nutritional Requirements")
print("----------------------------------")

for requirement in requirements:
    print("-", requirement)