import pandas as pd
import os


def recommend_foods(hemoglobin, hba1c, cholesterol):

    # -----------------------------------
    # 1. Load food dataset
    # -----------------------------------

    folder = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(folder, "food_nutrition_filtered.csv")

    df = pd.read_csv(file_path)

    # Find Folate column automatically
    folate_columns = [col for col in df.columns if "Folate" in col]

    if len(folate_columns) == 0:
        print("Folate column not found.")
        return

    folate_column = folate_columns[0]


    # -----------------------------------
    # 2. Display blood report
    # -----------------------------------

    print("\n==============================")
    print("BLOOD REPORT ANALYSIS")
    print("==============================")

    print(f"Hemoglobin        : {hemoglobin}")
    print(f"HbA1c             : {hba1c}")
    print(f"Total Cholesterol : {cholesterol}")


    # -----------------------------------
    # 3. Identify nutritional requirements
    # -----------------------------------

    needs = []

    if hemoglobin < 12:
        needs.extend(["Iron", "Folate", "Vitamin C"])

    if hba1c >= 5.7:
        needs.append("Fibre")

    if cholesterol >= 200:
        needs.append("Fibre")

    needs = list(dict.fromkeys(needs))


    print("\nNutritional requirements:")

    if len(needs) == 0:
        print("No targeted nutritional requirement identified.")
        return

    print(needs)


    # -----------------------------------
    # 4. Calculate severity
    # -----------------------------------

    iron_weight = 0
    folate_weight = 0
    vitamin_c_weight = 0
    fibre_weight = 0


    # Hemoglobin requirement
    if hemoglobin < 12:

        severity = min((12 - hemoglobin) / 4, 1)

        iron_weight += 0.40 + (0.15 * severity)
        folate_weight += 0.20 + (0.10 * severity)
        vitamin_c_weight += 0.15 + (0.05 * severity)


    # HbA1c requirement
    if hba1c >= 5.7:

        severity = min((hba1c - 5.7) / 1.5, 1)

        fibre_weight += 0.20 + (0.20 * severity)


    # Cholesterol requirement
    if cholesterol >= 200:

        severity = min((cholesterol - 200) / 40, 1)

        fibre_weight += 0.15 + (0.15 * severity)


    # -----------------------------------
    # 5. Normalize weights
    # -----------------------------------

    total_weight = (
        iron_weight
        + folate_weight
        + vitamin_c_weight
        + fibre_weight
    )

    if total_weight == 0:
        print("Unable to calculate nutritional weights.")
        return

    iron_weight /= total_weight
    folate_weight /= total_weight
    vitamin_c_weight /= total_weight
    fibre_weight /= total_weight


    print("\nPersonalized nutrient weights:")

    print(f"Iron       : {iron_weight:.3f}")
    print(f"Folate     : {folate_weight:.3f}")
    print(f"Vitamin C  : {vitamin_c_weight:.3f}")
    print(f"Fibre      : {fibre_weight:.3f}")


    # -----------------------------------
    # 6. Normalize food nutrients
    # -----------------------------------

    nutrients = [
        "Iron (mg)",
        folate_column,
        "Vitamin C (mg)",
        "Fibre (g)"
    ]

    for nutrient in nutrients:

        minimum = df[nutrient].min()
        maximum = df[nutrient].max()

        if maximum == minimum:
            df[nutrient + "_norm"] = 0
        else:
            df[nutrient + "_norm"] = (
                (df[nutrient] - minimum)
                / (maximum - minimum)
            )


    # -----------------------------------
    # 7. Calculate personalized score
    # -----------------------------------

    df["Score"] = (
        df["Iron (mg)_norm"] * iron_weight
        + df[folate_column + "_norm"] * folate_weight
        + df["Vitamin C (mg)_norm"] * vitamin_c_weight
        + df["Fibre (g)_norm"] * fibre_weight
    )


    # -----------------------------------
    # 8. Remove obvious non-food products
    # -----------------------------------

    unwanted_words = [
        "powder",
        "masala",
        "blend",
        "spice",
        "pickle",
        "sauce",
        "syrup",
        "tea",
        "coffee"
    ]

    def is_suitable_food(name):

        name = str(name).lower()

        for word in unwanted_words:
            if word in name:
                return False

        return True


    df = df[df["Dish Name"].apply(is_suitable_food)]


    # -----------------------------------
    # 9. Select Top 5
    # -----------------------------------

    recommendations = (
        df.sort_values(
            by="Score",
            ascending=False
        )
        .head(5)
    )


    # -----------------------------------
    # 10. Display recommendations
    # -----------------------------------

    print("\n==============================")
    print("TOP 5 RECOMMENDED FOODS")
    print("==============================")


    for index, row in recommendations.iterrows():

        print(
            f"\n{row['Dish Name']}"
            f"\n  Score     : {row['Score']:.3f}"
            f"\n  Iron      : {row['Iron (mg)']:.2f} mg"
            f"\n  Folate    : {row[folate_column]:.2f} µg"
            f"\n  Vitamin C : {row['Vitamin C (mg)']:.2f} mg"
            f"\n  Fibre     : {row['Fibre (g)']:.2f} g"
        )