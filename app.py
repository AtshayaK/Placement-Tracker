import sqlite3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)
def valid(f):
    return (f["company"].strip() and f["role"].strip() and f["date"]
            and f["status"] in ["Applied", "Interview", "Selected", "Rejected"])

def get_db():
    db = sqlite3.connect("tracker.db")
    db.row_factory = sqlite3.Row   # lets us use column names
    return db
@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    db = get_db()
    db.execute("DELETE FROM applications WHERE id = ?", (id,))
    db.commit()
    db.close()
    return redirect("/")

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    db = get_db()
    if request.method == "POST":
        f = request.form
        db.execute("UPDATE applications SET company=?, role=?, status=?, date=? WHERE id=?",
                   (f["company"], f["role"], f["status"], f["date"], id))
        db.commit()
        db.close()
        return redirect("/")
        q = request.args.get("q", "")             # search text
    status = request.args.get("status", "")   # chosen filter
    rows = db.execute("""SELECT * FROM applications
        WHERE (company LIKE ? OR role LIKE ?) AND (? = '' OR status = ?)
        ORDER BY date DESC""", (f"%{q}%", f"%{q}%", status, status)).fetchall()
    counts = db.execute("""SELECT status, COUNT(*) AS total
        FROM applications GROUP BY status""").fetchall()
    db.close()
    return render_template("index.html", applications=rows,
                           counts=counts, q=q, status=status)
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
        if not valid(f):
            db.close()
            return "Please fill all fields correctly", 400
        db.execute("INSERT INTO applications (company, role, status, date) VALUES (?, ?, ?, ?)",
                   (f["company"], f["role"], f["status"], f["date"]))
        db.commit()
        db.close()
        return redirect("/")
    q = request.args.get("q", "")
    status = request.args.get("status", "")
    rows = db.execute("""SELECT * FROM applications
        WHERE (company LIKE ? OR role LIKE ?) AND (? = '' OR status = ?)
        ORDER BY date DESC""", (f"%{q}%", f"%{q}%", status, status)).fetchall()
    counts = db.execute("""SELECT status, COUNT(*) AS total
        FROM applications GROUP BY status""").fetchall()
    db.close()
    return render_template("index.html", applications=rows,
                           counts=counts, q=q, status=status)

init_db()

if __name__ == "__main__":
    app.run(debug=True)