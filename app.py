from flask import Flask, render_template, request, redirect, url_for, session
import joblib
import os

from db_connection import get_connection
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "fake_job_detection_secret_key"

# Load Machine Learning model
MODEL_PATH = os.path.join("model", "fake_job_model.pkl")

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError("Model file not found! Run train_model.py first.")

model = joblib.load(MODEL_PATH)


# Registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not username or not email or not password:
            return "Please fill in all fields."

        hashed_password = generate_password_hash(password)

        conn = get_connection()

        if conn is None:
            return "Database connection failed."

        try:
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO Users (Username, Email, Password)
                VALUES (?, ?, ?)
                """,
                (username, email, hashed_password)
            )

            conn.commit()

            return redirect(url_for("login"))

        except Exception as error:
            return f"Registration failed: {error}"

        finally:
            conn.close()

    return render_template("register.html")


# Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        conn = get_connection()

        if conn is None:
            return "Database connection failed."

        try:
            cursor = conn.cursor()

            cursor.execute(
                "SELECT Username, Password FROM Users WHERE Email = ?",
                (email,)
            )

            user = cursor.fetchone()

            if user and check_password_hash(user[1], password):
                session["username"] = user[0]
                return redirect(url_for("dashboard"))

            return "Invalid email or password."

        finally:
            conn.close()

    return render_template("login.html")


# Dashboard
@app.route("/dashboard")
def dashboard():

    if "username" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        username=session["username"]
    )


# Home / Job Detection Page
@app.route("/")
def home():

    if "username" not in session:
        return redirect(url_for("login"))

    return render_template(
        "index.html",
        username=session["username"]
    )


# Fake Job Prediction
@app.route("/predict", methods=["POST"])
def predict():

    if "username" not in session:
        return redirect(url_for("login"))

    job_description = request.form.get(
        "job_description", ""
    ).strip()

    if not job_description:
        return "Please enter a job description."

    try:

        prediction = model.predict([job_description])[0]

        probabilities = model.predict_proba([job_description])[0]

        fake_index = list(model.classes_).index(1)

        fake_probability = probabilities[fake_index] * 100

        if prediction == 1:
            result = "Potentially Fake Job"
            risk = "High"
        else:
            result = "Likely Legitimate Job"
            risk = "Lower"

        return render_template(
            "result.html",
            prediction=result,
            confidence=round(fake_probability, 2),
            risk=risk
        )

    except Exception as error:
        return f"Prediction error: {error}"


# Logout
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# Run Flask
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )