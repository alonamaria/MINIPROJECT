from flask import Flask, render_template, request, redirect, url_for
from datetime import date
import webbrowser
import threading

app = Flask(__name__)

# Single-user health history
saved_records = []

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "admin":
            return redirect(url_for("bmi"))
        else:
            return "Invalid Login! Use admin / admin"
    return render_template("login.html")


# ---------------- BMI FORM ----------------
@app.route("/bmi", methods=["GET", "POST"])
def bmi():
    if request.method == "POST":
        age = int(request.form["age"])
        height = float(request.form["height"])
        weight = float(request.form["weight"])
        gender = request.form["gender"]

        bmi_value = weight / ((height / 100) ** 2)

        if gender == "male":
            bmr = 88.36 + (13.4 * weight) + (4.8 * height) - (5.7 * age)
        else:
            bmr = 447.6 + (9.2 * weight) + (3.1 * height) - (4.3 * age)

        if bmi_value < 18.5:
            category = "Underweight"
        elif bmi_value < 25:
            category = "Normal"
        elif bmi_value < 30:
            category = "Overweight"
        else:
            category = "Obese"

        return render_template(
            "result.html",
            weight=weight,
            height=height,
            age=age,
            gender=gender,
            bmi=round(bmi_value, 2),  
            bmr=round(bmr, 2),         
            category=category
        )

    return render_template("index.html")


# ---------------- SAVE RECORD ----------------
@app.route("/save", methods=["POST"])
def save():
    today = date.today().strftime("%d-%m-%Y")

    saved_records.append({
        "date": today,
        "weight": request.form["weight"],
        "bmi": request.form["bmi"],
        "bmr": request.form["bmr"],
        "category": request.form["category"]
    })

    return redirect(url_for("records"))


# ---------------- RECORDS ----------------
@app.route("/records")
def records():
    return render_template("records.html", records=saved_records)


# ---------------- PLAN PAGE ----------------
@app.route("/plan", methods=["GET", "POST"])
def plan():
    height = request.args.get("height")
    age = request.args.get("age")
    gender = request.args.get("gender")

    # ---------------- IDEAL WEIGHT, BMI & BMR ----------------
    ideal_min = ideal_max = ideal_bmr = ideal_bmi = None

    if height and age and gender:
        height_m = float(height) / 100
        age = int(age)

        # Ideal BMI range
        ideal_bmi = "18.5 - 24.9"

        # Ideal weight range based on height
        ideal_min = round(18.5 * (height_m ** 2), 1)
        ideal_max = round(24.9 * (height_m ** 2), 1)

        # Ideal BMR based on average ideal weight
        ideal_weight = (ideal_min + ideal_max) / 2
        if gender == "male":
            ideal_bmr = round(88.36 + (13.4 * ideal_weight) + (4.8 * float(height)) - (5.7 * age), 2)
        else:
            ideal_bmr = round(447.6 + (9.2 * ideal_weight) + (3.1 * float(height)) - (4.3 * age), 2)

    # ---------------- GENERATE PLAN ----------------
    plan = None
    if request.method == "POST":
        diet = request.form["diet"]
        workout_type = request.form["workout"]

        # Diet options
        if diet == "Veg":
            meals = {
                "Monday": ("Oats + Banana", "Rice + Dal + Veg", "Chapati + Paneer"),
                "Tuesday": ("Poha", "Veg Biryani", "Soup + Salad"),
                "Wednesday": ("Upma", "Rice + Sambar", "Chapati + Veg Curry"),
                "Thursday": ("Smoothie", "Curd Rice", "Paneer Salad"),
                "Friday": ("Idli + Chutney", "Veg Fried Rice", "Soup"),
                "Saturday": ("Paratha + Curd", "Rice + Dal", "Light Salad"),
                "Sunday": ("Fruits", "Cheat Meal", "Light Dinner")
            }
        else:
            meals = {
                "Monday": ("Eggs + Toast", "Chicken + Rice", "Grilled Fish"),
                "Tuesday": ("Omelette", "Chicken Biryani", "Soup + Salad"),
                "Wednesday": ("Boiled Eggs", "Fish Curry + Rice", "Chapati + Chicken"),
                "Thursday": ("Smoothie + Eggs", "Rice + Chicken", "Salad"),
                "Friday": ("Egg Sandwich", "Grilled Chicken", "Soup"),
                "Saturday": ("Paratha + Egg", "Chicken Rice", "Light Dinner"),
                "Sunday": ("Fruits + Eggs", "Cheat Meal", "Light Dinner")
            }

        # Workout options
        if workout_type == "Home":
            workouts = {
                "Monday": "Yoga + Stretching",
                "Tuesday": "Abs Workout",
                "Wednesday": "Full Body HIIT",
                "Thursday": "Yoga + Meditation",
                "Friday": "Leg Workout",
                "Saturday": "Light Cardio",
                "Sunday": "Rest"
            }
        elif workout_type == "Gym":
            workouts = {
                "Monday": "Chest + Triceps",
                "Tuesday": "Back + Biceps",
                "Wednesday": "Leg Day",
                "Thursday": "Shoulders",
                "Friday": "Abs + Cardio",
                "Saturday": "Full Body",
                "Sunday": "Rest"
            }
        else:  # Walking
            workouts = {
                "Monday": "30 min Walk",
                "Tuesday": "40 min Walk",
                "Wednesday": "45 min Walk",
                "Thursday": "30 min Walk",
                "Friday": "50 min Walk",
                "Saturday": "60 min Walk",
                "Sunday": "Light Walk"
            }

        # Combine plan
        plan = {}
        for day in meals:
            plan[day] = {
                "Breakfast": meals[day][0],
                "Lunch": meals[day][1],
                "Dinner": meals[day][2],
                "Workout": workouts[day]
            }

    return render_template(
        "plan.html",
        ideal_bmi=ideal_bmi,
        ideal_min=ideal_min,
        ideal_max=ideal_max,
        ideal_bmr=ideal_bmr,
        plan=plan
    )


# -------- AUTO OPEN BROWSER --------
def open_browser():
    webbrowser.open_new("http://127.0.0.1:5000/")


if __name__ == "__main__":
    threading.Timer(1.5, open_browser).start()
    app.run(debug=True)