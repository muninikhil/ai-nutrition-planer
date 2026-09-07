def analyze_health(hemoglobin, hba1c, cholesterol):

    results = {}

    # Hemoglobin analysis
    if hemoglobin < 12:
        results["Hemoglobin"] = "Low"
    elif hemoglobin <= 17:
        results["Hemoglobin"] = "Normal"
    else:
        results["Hemoglobin"] = "High"

    # HbA1c analysis
    if hba1c < 5.7:
        results["HbA1c"] = "Normal"
    elif hba1c < 6.5:
        results["HbA1c"] = "Elevated"
    else:
        results["HbA1c"] = "High"

    # Total Cholesterol analysis
    if cholesterol < 200:
        results["Total Cholesterol"] = "Desirable"
    elif cholesterol < 240:
        results["Total Cholesterol"] = "Borderline High"
    else:
        results["Total Cholesterol"] = "High"

    return results


# Test values
hemoglobin = 10.5
hba1c = 5.4
cholesterol = 220

results = analyze_health(
    hemoglobin,
    hba1c,
    cholesterol
)

print("----------------------------------")
print("Blood Report Analysis")
print("----------------------------------")

print("Hemoglobin:", results["Hemoglobin"])
print("HbA1c:", results["HbA1c"])
print("Total Cholesterol:", results["Total Cholesterol"])