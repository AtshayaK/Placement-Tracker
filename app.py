import sqlite3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

def get_db():
    db = sqlite3.connect("tracker.db")
    db.row_factory = sqlite3.Row   # lets us use column names
    return db

def init_db():
    db = get_db()
    db.execute("""CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company TEXT NOT NULL,
        role TEXT NOT NULL,
        status TEXT NOT NULL,
        date TEXT NOT NULL)""")
    db.commit()
    db.close()

@app.route("/", methods=["GET", "POST"])
def home():
    db = get_db()
    if request.method == "POST":   # the form was submitted
        f = request.form
        db.execute("INSERT INTO applications (company, role, status, date) VALUES (?, ?, ?, ?)",
                   (f["company"], f["role"], f["status"], f["date"]))
        db.commit()
        db.close()
        return redirect("/")
    rows = db.execute("SELECT * FROM applications ORDER BY date DESC").fetchall()
    db.close()
    return render_template("index.html", applications=rows)

init_db()

if __name__ == "__main__":
    app.run(debug=True)