from flask import Flask, render_template, request, redirect, url_for , session
import csv
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

USERS_CSV = "users.csv"
FEEDBACK_CSV = "feedback.csv"

# Agar files nahi hai to create kar do
if not os.path.exists(USERS_CSV):
    with open(USERS_CSV, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["username", "password"])

if not os.path.exists(FEEDBACK_CSV):
    with open(FEEDBACK_CSV, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["username", "feedback"])


@app.route("/")
def home():
    return redirect(url_for("register"))


# -------- STUDENT REGISTER --------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        session["user_logged_in"] = True
        session["username"] = username

        with open(USERS_CSV, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([username, password])

        return redirect(url_for("login"))
    return render_template("register.html")


# -------- STUDENT LOGIN --------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        session["user_logged_in"] = True
        session["username"] = username

        with open(USERS_CSV, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["username"] == username and row["password"] == password:
                    return redirect(url_for("feedback", user=username))

        return """
        <script>
            alert('Invalid username or password! Try again.');
            window.location.href = '/login';  // Redirect after OK
        </script>
        """
    return render_template("login.html")


# -------- FEEDBACK FORM --------
@app.route("/feedback/<user>", methods=["GET", "POST"])
def feedback(user):
# Check if user is logged in
    if not session.get("user_logged_in"):
        return """
        <script>
            alert('Please login first!');
            window.location.href = '/login';
        </script>
        """

    if request.method == "POST":
        # Get all form data
        name = request.form.get("name", "")
        department = request.form.get("department", "")
        year = request.form.get("year", "")
        cleanliness = request.form.get("cleanliness", "")
        classroom = request.form.get("classroom", "")
        library = request.form.get("library", "")
        faculty = request.form.get("faculty", "")
        teaching = request.form.get("teaching", "")
        hostel = request.form.get("hostel", "")
        administration = request.form.get("administration", "")
        activities = request.form.get("activities", "")
        overall = request.form.get("overall", "")
        suggestions = request.form.get("suggestions", "")

        with open(FEEDBACK_CSV, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([user, name, department, year, cleanliness, classroom, library,
                            faculty, teaching, hostel, administration, activities, overall, suggestions])

        return """
        <script>
            alert('Thanks for your feedback!');
            window.location.href = '/login';  // Redirect after OK
        </script>
        """
    return render_template("feedback.html", user=user)


# -------- ADMIN LOGIN --------
@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        # Simple hardcoded check (for testing)
        if username == "admin" and password == "admin123":
            session["admin_logged_in"] = True
            return redirect(url_for("admin"))
        else:
            return """
            <script>
                alert('Invalid credentials! Try again.');
                window.location.href='/admin-login';
            </script>
            """

    return render_template("admin-login.html")

# -------- ADMIN DASHBOARD --------
@app.route("/admin")
def admin(): 
        # Check if admin is logged in
    if not session.get("admin_logged_in"):
        return """
        <script>
            alert('Please login as admin first!');
            window.location.href = '/admin-login';
        </script>
        """ 

    feedback_data = []
    try:
        with open(FEEDBACK_CSV, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader)  # Skip header if exists
            for row in reader:
                feedback_data.append(row)
    except FileNotFoundError:
        pass

    return render_template("admin.html", feedbacks=feedback_data)


if __name__ == "__main__":
    app.run(debug=True)
