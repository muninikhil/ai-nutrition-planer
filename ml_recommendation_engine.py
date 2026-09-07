import pandas as pd
import os
import pickle


def recommend_foods_ml(hemoglobin, hba1c, cholesterol):

    folder = os.path.dirname(os.path.abspath(__file__))

    # Load trained ML model
    model_path = os.path.join(
        folder,
        "food_suitability_regression_model.pkl"
    )

    # Load feature list
    features_path = os.path.join(
        folder,
        "regression_model_features.pkl"
    )

    # Load food dataset
    food_path = os.path.join(
        folder,
        "food_nutrition_filtered.csv"
    )

    with open(model_path, "rb") as file:
        model = pickle.load(file)

    with open(features_path, "rb") as file:
        features = pickle.load(file)

    df = pd.read_csv(food_path)

    # Find Folate column
    folate_column = [
        col for col in df.columns
        if "Folate" in col
    ][0]

    # =================================
    # BLOOD REPORT ANALYSIS
    # =================================

    print("\n==============================")
    print("BLOOD REPORT ANALYSIS")
    print("==============================")

    print("Hemoglobin        :", hemoglobin)
    print("HbA1c             :", hba1c)
    print("Total Cholesterol :", cholesterol)

    # Determine nutritional requirements
    needs = []

    if hemoglobin < 12:
        needs.extend([
            "Iron",
            "Folate",
            "Vitamin C"
        ])

    if hba1c >= 5.7:
        needs.append("Fibre")

    if cholesterol >= 200:
        needs.append("Fibre")

    # Remove duplicate requirements
    needs = list(dict.fromkeys(needs))

    print("\nNutritional requirements:")

    if len(needs) == 0:
        print("No targeted nutritional requirement identified.")
    else:
        print(needs)

    # =================================
    # PREPARE DATA FOR ML MODEL
    # =================================

    df["Hemoglobin"] = hemoglobin
    df["HbA1c"] = hba1c
    df["Total_Cholesterol"] = cholesterol

    X = df[features]

    # =================================
    # ML PREDICTION
    # =================================

    df["ML_Raw_Score"] = model.predict(X)

    # =================================
    # REMOVE UNWANTED FOODS
    # =================================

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

    df = df[
        df["Dish Name"].apply(is_suitable_food)
    ]

    # =================================
    # NORMALIZE SCORE TO 0-100
    # =================================

    min_score = df["ML_Raw_Score"].min()
    max_score = df["ML_Raw_Score"].max()

    if max_score == min_score:
        df["Food_Suitability_Score"] = 100
    else:
        df["Food_Suitability_Score"] = (
            (df["ML_Raw_Score"] - min_score)
            / (max_score - min_score)
        ) * 100

    # =================================
    # RANK FOODS
    # =================================

    recommendations = df.sort_values(
        by="Food_Suitability_Score",
        ascending=False
    ).head(5)

    # =================================
    # DISPLAY RESULTS
    # =================================

    print("\n==============================")
    print("ML-BASED FOOD RECOMMENDATION")
    print("==============================")

    for rank, (_, row) in enumerate(
        recommendations.iterrows(),
        start=1
    ):

        print(f"\n{rank}. {row['Dish Name']}")

        print(
            f"   Food Suitability Score : "
            f"{row['Food_Suitability_Score']:.1f} / 100"
        )

        print(
            f"   Iron      : "
            f"{row['Iron (mg)']:.2f} mg"
        )

        print(
            f"   Folate    : "
            f"{row[folate_column]:.2f} µg"
        )

        print(
            f"   Vitamin C : "
            f"{row['Vitamin C (mg)']:.2f} mg"
        )

        print(
            f"   Fibre     : "
            f"{row['Fibre (g)']:.2f} g"
        )