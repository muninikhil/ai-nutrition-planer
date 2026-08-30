import os
import json

# ================================================================
# STEP 8 - USER PROFILE + BMR / TDEE CALCULATOR
# ================================================================

print("=" * 75)
print("             AI NUTRITION & DIET PLANNING")
print("                 USER PROFILE SYSTEM")
print("=" * 75)

# ================================================================
# PATHS
# ================================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "datasets",
    "processed"
)

OUTPUT_FILE = os.path.join(
    OUTPUT_DIR,
    "user_profile.json"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)

# ================================================================
# INPUT HELPERS
# ================================================================

def get_positive_number(prompt, integer=False):

    while True:

        try:

            value = input(prompt).strip()

            if integer:
                value = int(value)
            else:
                value = float(value)

            if value <= 0:

                print("Please enter a value greater than 0.")

                continue

            return value

        except ValueError:

            print("Invalid input. Please enter a number.")


def get_choice(prompt, choices):

    while True:

        value = input(prompt).strip()

        if value in choices:

            return value

        print(
            "Invalid choice. Please select:",
            ", ".join(choices.keys())
        )


# ================================================================
# USER DETAILS
# ================================================================

print("\n" + "=" * 75)
print("                      USER DETAILS")
print("=" * 75)

name = input(
    "\nEnter your name: "
).strip()

if not name:

    name = "User"

age = get_positive_number(
    "Enter your age: ",
    integer=True
)

while age < 13 or age > 100:

    print(
        "Please enter an age between 13 and 100."
    )

    age = get_positive_number(
        "Enter your age: ",
        integer=True
    )

# ================================================================
# GENDER
# ================================================================

print("\nGender:")

print("1. Male")
print("2. Female")

while True:

    gender_choice = input(
        "Enter choice (1/2): "
    ).strip()

    if gender_choice == "1":

        gender = "Male"
        break

    elif gender_choice == "2":

        gender = "Female"
        break

    else:

        print(
            "Please enter 1 or 2."
        )

# ================================================================
# HEIGHT / WEIGHT
# ================================================================

height_cm = get_positive_number(
    "\nEnter height in cm: "
)

weight_kg = get_positive_number(
    "Enter weight in kg: "
)

# ================================================================
# ACTIVITY LEVEL
# ================================================================

print("\n" + "=" * 75)
print("                    ACTIVITY LEVEL")
print("=" * 75)

print(
    """
1. Sedentary
   Little or no exercise

2. Lightly Active
   Exercise 1-3 days/week

3. Moderately Active
   Exercise 3-5 days/week

4. Very Active
   Exercise 6-7 days/week

5. Extra Active
   Very hard exercise / physical job
"""
)

activity_data = {

    "1": {
        "name": "Sedentary",
        "factor": 1.20
    },

    "2": {
        "name": "Lightly Active",
        "factor": 1.375
    },

    "3": {
        "name": "Moderately Active",
        "factor": 1.55
    },

    "4": {
        "name": "Very Active",
        "factor": 1.725
    },

    "5": {
        "name": "Extra Active",
        "factor": 1.90
    }
}

while True:

    activity_choice = input(
        "Enter activity choice (1-5): "
    ).strip()

    if activity_choice in activity_data:

        activity_name = activity_data[
            activity_choice
        ]["name"]

        activity_factor = activity_data[
            activity_choice
        ]["factor"]

        break

    print(
        "Please enter a number from 1 to 5."
    )

# ================================================================
# FITNESS GOAL
# ================================================================

print("\n" + "=" * 75)
print("                       FITNESS GOAL")
print("=" * 75)

print(
    """
1. Weight Loss
2. Maintain Weight
3. Muscle Gain
"""
)

goal_data = {

    "1": {
        "name": "Weight Loss",
        "calorie_adjustment": -0.15
    },

    "2": {
        "name": "Maintain Weight",
        "calorie_adjustment": 0.00
    },

    "3": {
        "name": "Muscle Gain",
        "calorie_adjustment": 0.10
    }
}

while True:

    goal_choice = input(
        "Enter goal choice (1-3): "
    ).strip()

    if goal_choice in goal_data:

        goal_name = goal_data[
            goal_choice
        ]["name"]

        calorie_adjustment = goal_data[
            goal_choice
        ]["calorie_adjustment"]

        break

    print(
        "Please enter 1, 2 or 3."
    )

# ================================================================
# FOOD CATEGORY
# ================================================================

print("\n" + "=" * 75)
print("                    FOOD PREFERENCE")
print("=" * 75)

print(
    """
1. Vegan
2. Vegetarian
3. Eggetarian
4. Non-Vegetarian
"""
)

food_data = {

    "1": "Vegan",
    "2": "Vegetarian",
    "3": "Eggetarian",
    "4": "Non-Vegetarian"
}

while True:

    food_choice = input(
        "Enter food preference (1-4): "
    ).strip()

    if food_choice in food_data:

        food_preference = food_data[
            food_choice
        ]

        break

    print(
        "Please enter a number from 1 to 4."
    )

# ================================================================
# NUMBER OF MEALS
# ================================================================

print("\n" + "=" * 75)
print("                    MEAL PREFERENCE")
print("=" * 75)

print(
    """
1. 3 meals
2. 4 meals
3. 5 meals
"""
)

meal_options = {
    "1": 3,
    "2": 4,
    "3": 5
}

while True:

    meal_choice = input(
        "Enter choice (1-3): "
    ).strip()

    if meal_choice in meal_options:

        meals_per_day = meal_options[
            meal_choice
        ]

        break

    print(
        "Please enter 1, 2 or 3."
    )

# ================================================================
# BMR CALCULATION
# ================================================================
#
# Mifflin-St Jeor equation
#
# Male:
# BMR = 10W + 6.25H - 5A + 5
#
# Female:
# BMR = 10W + 6.25H - 5A - 161
#
# W = weight in kg
# H = height in cm
# A = age
#
# ================================================================

if gender == "Male":

    bmr = (
        10 * weight_kg
        +
        6.25 * height_cm
        -
        5 * age
        +
        5
    )

else:

    bmr = (
        10 * weight_kg
        +
        6.25 * height_cm
        -
        5 * age
        -
        161
    )

# ================================================================
# TDEE
# ================================================================

tdee = (
    bmr
    *
    activity_factor
)

# ================================================================
# GOAL CALORIES
# ================================================================

goal_calories = (
    tdee
    *
    (
        1
        +
        calorie_adjustment
    )
)

# ================================================================
# SAFETY FLOOR
# ================================================================
#
# This is only a software safeguard against producing an
# extremely low calorie target.
#
# It is not a medical recommendation.
#
# ================================================================

if gender == "Male":

    minimum_calories = 1500

else:

    minimum_calories = 1200

goal_calories = max(
    goal_calories,
    minimum_calories
)

# ================================================================
# MACRO TARGETS
# ================================================================
#
# These are initial planning targets for the recommendation
# algorithm.
#
# Protein:
#   1.6 g/kg for muscle gain
#   1.4 g/kg for weight loss
#   1.2 g/kg for maintenance
#
# Fat:
#   approximately 25% of calories
#
# Carbohydrates:
#   remaining calories
#
# ================================================================

if goal_name == "Muscle Gain":

    protein_per_kg = 1.6

elif goal_name == "Weight Loss":

    protein_per_kg = 1.4

else:

    protein_per_kg = 1.2

protein_target = (
    weight_kg
    *
    protein_per_kg
)

fat_calories = (
    goal_calories
    *
    0.25
)

fat_target = (
    fat_calories
    /
    9
)

protein_calories = (
    protein_target
    *
    4
)

remaining_calories = (
    goal_calories
    -
    protein_calories
    -
    fat_calories
)

if remaining_calories < 0:

    remaining_calories = 0

carbohydrate_target = (
    remaining_calories
    /
    4
)

# ================================================================
# DAILY MEAL CALORIE TARGETS
# ================================================================

meal_distribution = {

    3: {
        "Breakfast": 0.30,
        "Lunch": 0.40,
        "Dinner": 0.30
    },

    4: {
        "Breakfast": 0.25,
        "Lunch": 0.35,
        "Snack": 0.15,
        "Dinner": 0.25
    },

    5: {
        "Breakfast": 0.25,
        "Mid-Morning Snack": 0.10,
        "Lunch": 0.30,
        "Evening Snack": 0.10,
        "Dinner": 0.25
    }
}

distribution = meal_distribution[
    meals_per_day
]

meal_targets = {}

for meal, percentage in distribution.items():

    meal_targets[meal] = round(
        goal_calories * percentage,
        2
    )

# ================================================================
# CREATE USER PROFILE
# ================================================================

profile = {

    "user": {

        "name": name,

        "age": age,

        "gender": gender,

        "height_cm": round(
            height_cm,
            2
        ),

        "weight_kg": round(
            weight_kg,
            2
        )
    },

    "activity": {

        "level": activity_name,

        "factor": activity_factor
    },

    "goal": {

        "goal": goal_name,

        "calorie_adjustment":
            calorie_adjustment
    },

    "food_preference":
        food_preference,

    "meals_per_day":
        meals_per_day,

    "nutrition_targets": {

        "bmr": round(
            bmr,
            2
        ),

        "tdee": round(
            tdee,
            2
        ),

        "daily_calories": round(
            goal_calories,
            2
        ),

        "protein_g": round(
            protein_target,
            2
        ),

        "carbohydrates_g": round(
            carbohydrate_target,
            2
        ),

        "fat_g": round(
            fat_target,
            2
        )
    },

    "meal_calorie_targets":
        meal_targets
}

# ================================================================
# SAVE PROFILE
# ================================================================

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        profile,
        file,
        indent=4,
        ensure_ascii=False
    )

# ================================================================
# DISPLAY RESULTS
# ================================================================

print("\n" + "=" * 75)
print("                 USER PROFILE CREATED")
print("=" * 75)

print(
    "\nName:",
    name
)

print(
    "Age:",
    age
)

print(
    "Gender:",
    gender
)

print(
    "Height:",
    height_cm,
    "cm"
)

print(
    "Weight:",
    weight_kg,
    "kg"
)

print(
    "Activity:",
    activity_name
)

print(
    "Goal:",
    goal_name
)

print(
    "Food preference:",
    food_preference
)

print(
    "Meals per day:",
    meals_per_day
)

# ================================================================
# NUTRITION RESULTS
# ================================================================

print("\n" + "=" * 75)
print("                  NUTRITION TARGETS")
print("=" * 75)

print(
    f"\nBMR:              {bmr:.2f} kcal/day"
)

print(
    f"TDEE:             {tdee:.2f} kcal/day"
)

print(
    f"Daily Calories:   {goal_calories:.2f} kcal/day"
)

print(
    f"Protein:          {protein_target:.2f} g/day"
)

print(
    f"Carbohydrates:    {carbohydrate_target:.2f} g/day"
)

print(
    f"Fat:              {fat_target:.2f} g/day"
)

# ================================================================
# MEAL TARGETS
# ================================================================

print("\n" + "=" * 75)
print("                    MEAL TARGETS")
print("=" * 75)

for meal, calories in meal_targets.items():

    print(
        f"{meal:<20} {calories:.2f} kcal"
    )

# ================================================================
# SAVE LOCATION
# ================================================================

print("\n" + "=" * 75)
print("                           DONE")
print("=" * 75)

print("\nProfile saved to:")

print(
    OUTPUT_FILE
)

print("\nNext step:")

print(
    "Connect this user profile to the recipe database."
)

print(
    "Then build the personalized recommendation algorithm."
)