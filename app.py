from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os
import logging
from pathlib import Path
from datetime import date

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-for-deployment")
app.logger.setLevel(logging.INFO)

# Render's free filesystem is temporary. Set DATABASE_PATH if using persistent storage.
DB_PATH = os.environ.get("DATABASE_PATH", str(Path(__file__).with_name("expenses.db")))

CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Education", "Health", "Other"]

def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    with connect_db() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL,
                notes TEXT DEFAULT ''
            )
        """)
        con.commit()

@app.route("/")
def index():
    selected_category = request.args.get("category", "").strip()
    with connect_db() as con:
        if selected_category in CATEGORIES:
            expenses = con.execute(
                "SELECT * FROM expenses WHERE category=? ORDER BY expense_date DESC, id DESC",
                (selected_category,)
            ).fetchall()
        else:
            expenses = con.execute(
                "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC"
            ).fetchall()
        total = con.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses").fetchone()[0]
        count = con.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
        month_total = con.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE strftime('%Y-%m', expense_date)=?",
            (date.today().strftime("%Y-%m"),)
        ).fetchone()[0]
    return render_template(
        "index.html", expenses=expenses, total=total, count=count,
        month_total=month_total, categories=CATEGORIES,
        selected_category=selected_category
    )

@app.route("/add", methods=["POST"])
def add_expense():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "")
    notes = request.form.get("notes", "").strip()
    expense_date = request.form.get("expense_date", "")
    try:
        amount = float(request.form.get("amount", ""))
        if not title or len(title) > 80:
            raise ValueError("Enter a title (maximum 80 characters).")
        if amount <= 0 or amount > 100000000:
            raise ValueError("Enter an amount greater than zero.")
        if category not in CATEGORIES:
            raise ValueError("Choose a valid category.")
        date.fromisoformat(expense_date)
        with connect_db() as con:
            con.execute(
                "INSERT INTO expenses (title, amount, category, expense_date, notes) VALUES (?, ?, ?, ?, ?)",
                (title, amount, category, expense_date, notes[:250])
            )
            con.commit()
        flash("Expense added successfully.", "success")
    except (ValueError, TypeError):
        flash("Please check the details and enter valid values.", "error")
    except sqlite3.Error:
        app.logger.exception("Database error while adding expense")
        flash("Something went wrong while saving. Please try again.", "error")
    return redirect(url_for("index"))

@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    try:
        with connect_db() as con:
            con.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
            con.commit()
        flash("Expense deleted.", "success")
    except sqlite3.Error:
        app.logger.exception("Database error while deleting expense")
        flash("Could not delete the expense.", "error")
    return redirect(url_for("index"))

@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
