import sqlite3

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from database.db import create_user, get_user_by_email, init_db, seed_db

app = Flask(__name__)
app.secret_key = "spendly-dev-secret-change-in-production"  # tighten before deploy

# Initialise DB tables and seed demo data on startup
with app.app_context():
    init_db()
    seed_db()


# ------------------------------------------------------------------ #
# Public routes                                                       #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


# ------------------------------------------------------------------ #
# Auth — Registration (Step 2)                                        #
# ------------------------------------------------------------------ #

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name             = request.form.get("name", "").strip()
        email            = request.form.get("email", "").strip()
        password         = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Server-side validation
        if not all([name, email, password, confirm_password]):
            flash("All fields are required.")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.")
            return render_template("register.html")

        try:
            create_user(name, email, password)
        except sqlite3.IntegrityError:
            flash("Email already registered.")
            return render_template("register.html")

        flash("Account created! Please sign in.")
        return redirect(url_for("login"))

    return render_template("register.html")


# ------------------------------------------------------------------ #
# Auth — Login + Logout (Step 3)                                      #
# ------------------------------------------------------------------ #

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        user = get_user_by_email(email)

        # Generic error — never reveal which field was wrong
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password.")
            return render_template("login.html")

        session["user_id"] = user["id"]
        return redirect(url_for("landing"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))


# ------------------------------------------------------------------ #
# Protected routes                                                    #
# ------------------------------------------------------------------ #

@app.route("/profile")
def profile():
    # Auth guard — redirect unauthenticated users to /login
    if not session.get("user_id"):
        return redirect(url_for("login"))

    # Hardcoded context — no DB calls in Step 4
    user = {
        "name": "Priya Sharma",
        "email": "priya@example.com",
        "initials": "PS",
        "member_since": "January 2024",
    }

    stats = {
        "total_spent": "₹28,450",
        "transaction_count": 34,
        "top_category": "Food & Dining",
    }

    transactions = [
        {"date": "28 Aug 2026", "description": "Swiggy Order",        "category": "Food & Dining",  "amount": "₹340"},
        {"date": "26 Aug 2026", "description": "Metro Monthly Pass",   "category": "Transport",      "amount": "₹800"},
        {"date": "24 Aug 2026", "description": "Amazon — Headphones",  "category": "Shopping",       "amount": "₹2,199"},
        {"date": "22 Aug 2026", "description": "Electricity Bill",     "category": "Utilities",      "amount": "₹1,240"},
        {"date": "20 Aug 2026", "description": "BookMyShow — Movie",   "category": "Entertainment",  "amount": "₹450"},
    ]

    categories = [
        {"name": "Food & Dining",  "amount": "₹9,800",  "percent": 34},
        {"name": "Shopping",       "amount": "₹7,200",  "percent": 25},
        {"name": "Transport",      "amount": "₹4,100",  "percent": 14},
        {"name": "Utilities",      "amount": "₹3,600",  "percent": 13},
        {"name": "Entertainment",  "amount": "₹2,350",  "percent": 8},
        {"name": "Other",          "amount": "₹1,400",  "percent": 5},
    ]

    return render_template(
        "profile.html",
        user=user,
        stats=stats,
        transactions=transactions,
        categories=categories,
    )


# ------------------------------------------------------------------ #
# Placeholder routes — implement in later steps                       #
# ------------------------------------------------------------------ #

@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    app.run(debug=True, port=5001)
