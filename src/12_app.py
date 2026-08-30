import os
import json
import subprocess
import sys

import pandas as pd
import streamlit as st


# ================================================================
# AI NUTRITION & DIET PLANNING
# STEP 12 - STREAMLIT WEB APPLICATION
# ================================================================

st.set_page_config(
    page_title="AI Nutrition & Diet Planner",
    page_icon="🥗",
    layout="wide"
)


# ================================================================
# PATHS
# ================================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

PROCESSED_DIR = os.path.join(
    BASE_DIR,
    "datasets",
    "processed"
)

PROFILE_FILE = os.path.join(
    PROCESSED_DIR,
    "user_profile.json"
)

RECIPE_FILE = os.path.join(
    PROCESSED_DIR,
    "recommendation_recipes.csv"
)

WEEKLY_PLAN_FILE = os.path.join(
    PROCESSED_DIR,
    "weekly_diet_plan.csv"
)

WEEKLY_SUMMARY_FILE = os.path.join(
    PROCESSED_DIR,
    "weekly_diet_summary.json"
)

OPTIMIZER_FILE = os.path.join(
    BASE_DIR,
    "src",
    "11_weekly_meal_optimizer.py"
)


# ================================================================
# PAGE STYLE
# ================================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 42px;
        font-weight: 700;
        text-align: center;
        margin-bottom: 5px;
    }

    .subtitle {
        text-align: center;
        font-size: 18px;
        margin-bottom: 30px;
    }

    .meal-card {
        padding: 18px;
        border-radius: 15px;
        border: 1px solid #dddddd;
        margin-bottom: 10px;
    }

    .meal-title {
        font-size: 22px;
        font-weight: 700;
    }

    .recipe-name {
        font-size: 18px;
        font-weight: 600;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ================================================================
# HEADER
# ================================================================

st.markdown(
    '<div class="main-title">'
    '🥗 AI Nutrition & Diet Planner'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Personalized Indian meal planning using AI & nutrition data'
    '</div>',
    unsafe_allow_html=True
)


# ================================================================
# SIDEBAR
# ================================================================

st.sidebar.title("👤 User Profile")


name = st.sidebar.text_input(
    "Name",
    value="Nikhil"
)


age = st.sidebar.number_input(
    "Age",
    min_value=10,
    max_value=100,
    value=20
)


gender = st.sidebar.selectbox(
    "Gender",
    [
        "Male",
        "Female"
    ]
)


height = st.sidebar.number_input(
    "Height (cm)",
    min_value=100.0,
    max_value=250.0,
    value=156.0
)


weight = st.sidebar.number_input(
    "Weight (kg)",
    min_value=20.0,
    max_value=250.0,
    value=54.0
)


activity = st.sidebar.selectbox(
    "Activity Level",
    [
        "Sedentary",
        "Lightly Active",
        "Moderately Active",
        "Very Active",
        "Extra Active"
    ]
)


# Daily water estimate: 35 ml/kg + activity adjustment.
water_activity_extra = {
    "Sedentary": 0,
    "Lightly Active": 250,
    "Moderately Active": 500,
    "Very Active": 750,
    "Extra Active": 1000
}

daily_water_ml = (
    weight * 35
    + water_activity_extra.get(activity, 0)
)

daily_water_liters = daily_water_ml / 1000
weekly_water_liters = daily_water_liters * 7


goal = st.sidebar.selectbox(
    "Fitness Goal",
    [
        "Weight Loss",
        "Maintain Weight",
        "Muscle Gain"
    ]
)


food_preference = st.sidebar.selectbox(
    "Food Preference",
    [
        "Vegan",
        "Vegetarian",
        "Eggetarian",
        "Non-Vegetarian"
    ]
)


# ================================================================
# NON-VEGETARIAN FOOD PREFERENCES
# ================================================================

nonveg_preferences = []

if food_preference == "Non-Vegetarian":

    st.sidebar.subheader(
        "🍗 Non-Veg Preferences"
    )

    st.sidebar.caption(
        "Select the non-vegetarian foods you eat."
    )

    chicken = st.sidebar.checkbox(
        "🍗 Chicken",
        value=True
    )

    mutton = st.sidebar.checkbox(
        "🥩 Mutton",
        value=False
    )

    fish = st.sidebar.checkbox(
        "🐟 Fish",
        value=False
    )

    prawns = st.sidebar.checkbox(
        "🍤 Prawns / Seafood",
        value=False
    )

    all_nonveg = st.sidebar.checkbox(
        "🍖 All Non-Veg",
        value=False
    )

    if all_nonveg:

        nonveg_preferences = [
            "Chicken",
            "Mutton",
            "Fish",
            "Prawns/Seafood"
        ]

    else:

        if chicken:
            nonveg_preferences.append(
                "Chicken"
            )

        if mutton:
            nonveg_preferences.append(
                "Mutton"
            )

        if fish:
            nonveg_preferences.append(
                "Fish"
            )

        if prawns:
            nonveg_preferences.append(
                "Prawns/Seafood"
            )

    # Require at least one selection

    if len(nonveg_preferences) == 0:

        st.sidebar.warning(
            "Please select at least one "
            "non-vegetarian food."
        )


meals_per_day = st.sidebar.selectbox(
    "Meals Per Day",
    [
        3,
        4,
        5
    ],
    index=1
)


# ================================================================
# BMR CALCULATION
# ================================================================

if gender == "Male":

    bmr = (
        10 * weight
        + 6.25 * height
        - 5 * age
        + 5
    )

else:

    bmr = (
        10 * weight
        + 6.25 * height
        - 5 * age
        - 161
    )


# ================================================================
# ACTIVITY MULTIPLIER
# ================================================================

activity_multiplier = {

    "Sedentary": 1.2,

    "Lightly Active": 1.375,

    "Moderately Active": 1.55,

    "Very Active": 1.725,

    "Extra Active": 1.9
}


tdee = (
    bmr
    * activity_multiplier[activity]
)


# ================================================================
# CALORIE TARGET
# ================================================================

if goal == "Weight Loss":

    target_calories = tdee * 0.85

elif goal == "Muscle Gain":

    target_calories = tdee * 1.10

else:

    target_calories = tdee


# ================================================================
# MACRO CALCULATION
# ================================================================

if goal == "Muscle Gain":

    protein = weight * 1.6

    fat = (
        target_calories * 0.25
    ) / 9

    remaining_calories = (
        target_calories
        - protein * 4
        - fat * 9
    )

    carbs = (
        remaining_calories / 4
    )


elif goal == "Weight Loss":

    protein = weight * 1.6

    fat = (
        target_calories * 0.25
    ) / 9

    remaining_calories = (
        target_calories
        - protein * 4
        - fat * 9
    )

    carbs = (
        remaining_calories / 4
    )


else:

    protein = weight * 1.4

    fat = (
        target_calories * 0.30
    ) / 9

    remaining_calories = (
        target_calories
        - protein * 4
        - fat * 9
    )

    carbs = (
        remaining_calories / 4
    )


# ================================================================
# DAILY FIBER TARGET
# ================================================================
# Fiber target = 14 g per 1,000 kcal.
fiber = (
    target_calories * 14.0 / 1000.0
)


# ================================================================
# FOOD PREFERENCE
# ================================================================

def get_allowed_categories(
    preference
):

    if preference == "Vegan":

        return [
            "Vegan"
        ]

    elif preference == "Vegetarian":

        return [
            "Vegetarian",
            "Vegan"
        ]

    elif preference == "Eggetarian":

        return [
            "Eggetarian",
            "Vegetarian",
            "Vegan"
        ]

    else:

        return [
            "Non-Vegetarian",
            "Eggetarian",
            "Vegetarian",
            "Vegan"
        ]


allowed_categories = get_allowed_categories(
    food_preference
)


# ================================================================
# CORRECT COMMON FOOD CLASSIFICATION FOR DISPLAY
# ================================================================

def correct_food_category(
    recipe_name,
    category
):

    recipe = str(
        recipe_name
    ).lower()

    current_category = str(
        category
    ).strip()

    # Meat / fish / chicken etc.

    meat_words = [

        "chicken",
        "mutton",
        "fish",
        "prawn",
        "prawns",
        "shrimp",
        "lamb",
        "beef",
        "pork",
        "goat",
        "keema",
        "gosht",
        "meat"
    ]

    for word in meat_words:

        if word in recipe:

            return "Non-Vegetarian"


    # Eggs

    egg_words = [

        "egg",
        "eggs",
        "omelette",
        "omelet"
    ]

    for word in egg_words:

        if word in recipe:

            return "Eggetarian"


    # Dairy products

    dairy_words = [

        "yogurt",
        "yoghurt",
        "curd",
        "dahi",
        "milk",
        "paneer",
        "cheese",
        "butter",
        "ghee",
        "cream",
        "kefir",
        "lassi",
        "buttermilk",
        "whey"
    ]

    for word in dairy_words:

        if word in recipe:

            return "Vegetarian"


    return current_category


# ================================================================
# GENERATE PLAN
# ================================================================

def generate_plan():

    # ------------------------------------------------------------
    # Check optimizer
    # ------------------------------------------------------------

    if not os.path.exists(
        OPTIMIZER_FILE
    ):

        return False, (
            "Optimizer file not found:\n"
            + OPTIMIZER_FILE
        )


    # ------------------------------------------------------------
    # Create user profile
    # ------------------------------------------------------------

    profile = {

        "user": {

            "name": name,

            "age": age,

            "gender": gender,

            "height_cm": height,

            "weight_kg": weight
        },

        "activity": {

            "level": activity,

            "multiplier":
                activity_multiplier[
                    activity
                ]
        },

        "goal": {

            "goal": goal
        },

       "food_preference":
    food_preference,

        "nonveg_preferences":
    nonveg_preferences,

        "meals_per_day":
    meals_per_day,
    
        "nutrition_targets": {

            "bmr":
                round(
                    bmr,
                    2
                ),

            "tdee":
                round(
                    tdee,
                    2
                ),

            "daily_calories":
                round(
                    target_calories,
                    2
                ),

            "protein_g":
                round(
                    protein,
                    2
                ),

            "carbohydrates_g":
                round(
                    carbs,
                    2
                ),

            "fat_g":
                round(
                    fat,
                    2
                ),

            "fiber_g":
                round(
                    fiber,
                    2
                )
        },

        "meal_calorie_targets": {

            "Breakfast":
                round(
                    target_calories * 0.25,
                    2
                ),

            "Lunch":
                round(
                    target_calories * 0.35,
                    2
                ),

            "Snack":
                round(
                    target_calories * 0.15,
                    2
                ),

            "Dinner":
                round(
                    target_calories * 0.25,
                    2
                )
        }
    }


    # ------------------------------------------------------------
    # SAVE USER PROFILE
    # ------------------------------------------------------------

    try:

        with open(
            PROFILE_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                profile,
                file,
                indent=4,
                ensure_ascii=False
            )

    except Exception as error:

        return False, (
            "Could not save user profile:\n"
            + str(error)
        )


    # ------------------------------------------------------------
    # UTF-8 ENVIRONMENT
    # ------------------------------------------------------------

    env = os.environ.copy()

    env[
        "PYTHONIOENCODING"
    ] = "utf-8"

    env[
        "PYTHONUTF8"
    ] = "1"


    # ------------------------------------------------------------
    # RUN WEEKLY OPTIMIZER
    # ------------------------------------------------------------

    try:

        result = subprocess.run(

            [
                sys.executable,
                OPTIMIZER_FILE
            ],

            cwd=BASE_DIR,

            capture_output=True,

            text=True,

            encoding="utf-8",

            errors="replace",

            env=env
        )

    except Exception as error:

        return False, (
            "Could not start optimizer:\n"
            + str(error)
        )


    # ------------------------------------------------------------
    # CHECK RESULT
    # ------------------------------------------------------------

    if result.returncode != 0:

        error_message = (
            result.stdout
            + "\n"
            + result.stderr
        )

        return False, error_message


    return True, result.stdout


# ================================================================
# RESET & GENERATE BUTTON
# ================================================================

st.sidebar.divider()

st.sidebar.subheader(
    "🔄 Generate New Plan"
)


generate_clicked = st.sidebar.button(
    "🔄 Reset & Generate Plan",
    use_container_width=True
)


if generate_clicked:

    with st.spinner(
        "Generating your personalized 7-day plan..."
    ):

        success, output = generate_plan()


    if success:

        st.success(
            "✅ New personalized plan generated successfully!"
        )

        st.rerun()

    else:

        st.error(
            "❌ Could not generate the plan."
        )

        st.error(
            "The optimizer returned an error:"
        )

        st.code(
            output,
            language="text"
        )


# ================================================================
# TABS
# ================================================================

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "👤 My Profile",
        "🎯 Nutrition Targets",
        "📅 Weekly Plan",
        "📊 Weekly Summary"
    ]
)


# ================================================================
# TAB 1 - PROFILE
# ================================================================

with tab1:

    st.header(
        "👤 Your Profile"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Name",
            name
        )

        st.metric(
            "Age",
            f"{age} years"
        )

    with col2:

        st.metric(
            "Height",
            f"{height:.0f} cm"
        )

        st.metric(
            "Weight",
            f"{weight:.1f} kg"
        )

    with col3:

        st.metric(
            "Goal",
            goal
        )

        st.metric(
            "Food Preference",
            food_preference
        )

    st.divider()

    st.subheader(
        "🍽️ Preferences"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.info(
            f"Food preference: **{food_preference}**"
        )

    with col2:

        st.info(
            f"Meals per day: **{meals_per_day}**"
        )

    st.warning(
        "Change your details and click "
        "**🔄 Reset & Generate Plan** "
        "to create a fresh weekly plan."
    )

    st.info(
        f"💧 **Daily Water Goal:** "
        f"{daily_water_liters:.2f} L/day "
        f"({daily_water_ml:.0f} ml)"
    )


# ================================================================
# TAB 2 - NUTRITION TARGETS
# ================================================================

with tab2:

    st.header(
        "🎯 Daily Nutrition Targets"
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "BMR",
            f"{bmr:.0f} kcal"
        )

    with col2:

        st.metric(
            "TDEE",
            f"{tdee:.0f} kcal"
        )

    with col3:

        st.metric(
            "Daily Calories",
            f"{target_calories:.0f} kcal"
        )

    with col4:

        st.metric(
            "Protein",
            f"{protein:.1f} g"
        )

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Carbohydrates",
            f"{carbs:.1f} g"
        )

    with col2:

        st.metric(
            "Fat",
            f"{fat:.1f} g"
        )

    with col3:

        st.metric(
            "Fiber",
            f"{fiber:.1f} g"
        )

    st.metric(
        "💧 Water",
        f"{daily_water_liters:.2f} L/day"
    )

    nutrition_df = pd.DataFrame({

        "Nutrient": [

            "Calories",
            "Protein",
            "Carbohydrates",
            "Fat",
            "Fiber",
            "Water"
        ],

        "Daily Target": [

            f"{target_calories:.2f} kcal",

            f"{protein:.2f} g",

            f"{carbs:.2f} g",

            f"{fat:.2f} g",

            f"{fiber:.2f} g",

            f"{daily_water_liters:.2f} L"
        ]
    })

    st.dataframe(
        nutrition_df,
        use_container_width=True,
        hide_index=True
    )


# ================================================================
# LOAD WEEKLY PLAN
# ================================================================

weekly_plan = None


if os.path.exists(
    WEEKLY_PLAN_FILE
):

    try:

        weekly_plan = pd.read_csv(
            WEEKLY_PLAN_FILE,
            encoding="utf-8-sig"
        )

    except Exception as error:

        st.error(
            "Could not load weekly plan:"
        )

        st.error(
            str(error)
        )


# ================================================================
# CORRECT DISPLAY CATEGORIES
# ================================================================

if weekly_plan is not None:

    if (
        "RecipeName"
        in weekly_plan.columns
        and
        "Food_Category"
        in weekly_plan.columns
    ):

        weekly_plan[
            "Food_Category"
        ] = weekly_plan.apply(

            lambda row:

            correct_food_category(

                row[
                    "RecipeName"
                ],

                row[
                    "Food_Category"
                ]
            ),

            axis=1
        )


# ================================================================
# TAB 3 - WEEKLY PLAN
# ================================================================

with tab3:

    st.header(
        "📅 Your 7-Day Personalized Diet Plan"
    )

    if weekly_plan is None:

        st.warning(
            "No weekly plan found."
        )

        st.info(
            "Click "
            "**🔄 Reset & Generate Plan** "
            "from the sidebar."
        )

    else:

        days = [

            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday"
        ]

        selected_day = st.selectbox(
            "Select Day",
            days
        )

        day_data = weekly_plan[
            weekly_plan[
                "Day"
            ]
            ==
            selected_day
        ]

        st.subheader(
            f"🍽️ {selected_day}"
        )


        for _, row in day_data.iterrows():

            meal = row[
                "Meal"
            ]

            recipe = row[
                "RecipeName"
            ]

            category = row[
                "Food_Category"
            ]

            calories = float(
                row[
                    "Calories"
                ]
            )

            protein_value = float(
                row[
                    "Protein_g"
                ]
            )

            carbs_value = float(
                row[
                    "Carbohydrates_g"
                ]
            )

            fat_value = float(
                row[
                    "Fat_g"
                ]
            )

            fiber_value = float(
                row[
                    "Fiber_g"
                ]
            )


            # ----------------------------------------------------
            # CATEGORY ICON
            # ----------------------------------------------------

            if category == "Non-Vegetarian":

                icon = "🍗"

            elif category == "Eggetarian":

                icon = "🥚"

            elif category == "Vegan":

                icon = "🌱"

            else:

                icon = "🥬"


            st.markdown(
                f"""
                <div class="meal-card">

                <div class="meal-title">
                {meal}
                </div>

                <div class="recipe-name">
                🍴 {recipe}
                </div>

                <br>

                <b>{icon} Category:</b>
                {category}

                </div>
                """,
                unsafe_allow_html=True
            )


            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:

                st.metric(
                    "Calories",
                    f"{calories:.0f} kcal"
                )

            with col2:

                st.metric(
                    "Protein",
                    f"{protein_value:.1f} g"
                )

            with col3:

                st.metric(
                    "Carbs",
                    f"{carbs_value:.1f} g"
                )

            with col4:

                st.metric(
                    "Fat",
                    f"{fat_value:.1f} g"
                )

            with col5:

                st.metric(
                    "Fiber",
                    f"{fiber_value:.1f} g"
                )

            st.divider()


        # --------------------------------------------------------
        # DOWNLOAD
        # --------------------------------------------------------

        csv_data = weekly_plan.to_csv(
            index=False
        ).encode(
            "utf-8"
        )

        st.download_button(
            label="📥 Download Weekly Plan",
            data=csv_data,
            file_name="weekly_diet_plan.csv",
            mime="text/csv",
            use_container_width=True
        )


# ================================================================
# TAB 4 - SUMMARY
# ================================================================

with tab4:

    st.header(
        "📊 Weekly Nutrition Summary"
    )

    st.metric(
        "💧 Weekly Water Target",
        f"{weekly_water_liters:.2f} L"
    )

    if weekly_plan is None:

        st.warning(
            "Generate a weekly plan first."
        )

    else:

        total_calories = weekly_plan[
            "Calories"
        ].sum()

        total_protein = weekly_plan[
            "Protein_g"
        ].sum()

        total_carbs = weekly_plan[
            "Carbohydrates_g"
        ].sum()

        total_fat = weekly_plan[
            "Fat_g"
        ].sum()

        total_fiber = weekly_plan[
            "Fiber_g"
        ].sum()


        weekly_target_calories = (
            target_calories * 7
        )

        weekly_target_protein = (
            protein * 7
        )

        weekly_target_carbs = (
            carbs * 7
        )

        weekly_target_fat = (
            fat * 7
        )

        weekly_target_fiber = (
            fiber * 7
        )


        # --------------------------------------------------------
        # METRICS
        # --------------------------------------------------------

        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:

            st.metric(
                "Weekly Calories",
                f"{total_calories:.0f}",
                f"{total_calories - weekly_target_calories:+.0f}"
            )

        with col2:

            st.metric(
                "Weekly Protein",
                f"{total_protein:.1f} g",
                f"{total_protein - weekly_target_protein:+.1f} g"
            )

        with col3:

            st.metric(
                "Weekly Carbs",
                f"{total_carbs:.1f} g",
                f"{total_carbs - weekly_target_carbs:+.1f} g"
            )

        with col4:

            st.metric(
                "Weekly Fat",
                f"{total_fat:.1f} g",
                f"{total_fat - weekly_target_fat:+.1f} g"
            )

        with col5:

            st.metric(
                "Weekly Fiber",
                f"{total_fiber:.1f} g",
                f"{total_fiber - weekly_target_fiber:+.1f} g"
            )


        st.divider()


        # --------------------------------------------------------
        # SUMMARY TABLE
        # --------------------------------------------------------

        summary_df = pd.DataFrame({

            "Nutrient": [

                "Calories",
                "Protein",
                "Carbohydrates",
                "Fat",
                "Fiber"
            ],

            "Weekly Target": [

                f"{weekly_target_calories:.2f} kcal",

                f"{weekly_target_protein:.2f} g",

                f"{weekly_target_carbs:.2f} g",

                f"{weekly_target_fat:.2f} g",

                f"{weekly_target_fiber:.2f} g"
            ],

            "Weekly Actual": [

                f"{total_calories:.2f} kcal",

                f"{total_protein:.2f} g",

                f"{total_carbs:.2f} g",

                f"{total_fat:.2f} g",

                f"{total_fiber:.2f} g"
            ]
        })


        st.dataframe(
            summary_df,
            use_container_width=True,
            hide_index=True
        )


        # --------------------------------------------------------
        # DAILY CALORIE CHART
        # --------------------------------------------------------

        st.subheader(
            "📈 Daily Calories"
        )

        daily_calories_data = (

            weekly_plan

            .groupby(
                "Day"
            )[

                "Calories"

            ]

            .sum()

            .reindex(

                [
                    "Monday",
                    "Tuesday",
                    "Wednesday",
                    "Thursday",
                    "Friday",
                    "Saturday",
                    "Sunday"
                ]
            )
        )

        st.bar_chart(
            daily_calories_data
        )


        # --------------------------------------------------------
        # MEAL VARIETY
        # --------------------------------------------------------

        st.subheader(
            "🥗 Meal Variety"
        )

        unique_recipes = weekly_plan[
            "RecipeName"
        ].nunique()

        total_meals = len(
            weekly_plan
        )

        variety = (

            unique_recipes
            /
            max(
                total_meals,
                1
            )
            *
            100
        )

        st.progress(
            min(
                variety / 100,
                1.0
            )
        )

        st.write(
            f"**{unique_recipes} of "
            f"{total_meals} meals are unique "
            f"({variety:.1f}% variety).**"
        )


# ================================================================
# FOOTER
# ================================================================

st.divider()

st.caption(
    "AI Nutrition & Diet Planning | "
    "Personalized Indian Meal Recommendation System"
)