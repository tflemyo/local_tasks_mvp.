
from flask import Flask, render_template, request, redirect, url_for
import os
import sqlite3

app = Flask(__name__)

DB_FILE = "database.db"

def init_db():
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                contact TEXT,
                category TEXT,
                zip TEXT,
                details TEXT,
                status TEXT DEFAULT 'new'
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS pros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                skills TEXT,
                city TEXT,
                zip TEXT,
                licensed INTEGER,
                insured INTEGER,
                contact TEXT
            )
        ''')
        conn.commit()

@app.before_first_request
def setup():
    init_db()

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/hire", methods=["GET", "POST"])
def hire():
    if request.method == "POST":
        name = request.form.get("name","").strip()
        contact = request.form.get("contact","").strip()
        category = request.form.get("category","").strip()
        zip_code = request.form.get("zip","").strip()
        details = request.form.get("details","").strip()
        with sqlite3.connect(DB_FILE) as conn:
            c = conn.cursor()
            c.execute(
                "INSERT INTO jobs (name, contact, category, zip, details, status) VALUES (?, ?, ?, ?, ?, ?)",
                (name, contact, category, zip_code, details, "new"),
            )
            conn.commit()
        return redirect(url_for("thanks"))
    return render_template("hire.html")

@app.route("/thanks")
def thanks():
    return render_template("thanks.html")

@app.route("/pros", methods=["GET", "POST"])
def pros():
    if request.method == "POST":
        name = request.form.get("name","").strip()
        skills = request.form.get("skills","").strip()
        city = request.form.get("city","").strip()
        zip_code = request.form.get("zip","").strip()
        licensed = 1 if request.form.get("licensed") else 0
        insured = 1 if request.form.get("insured") else 0
        contact = request.form.get("contact","").strip()
        with sqlite3.connect(DB_FILE) as conn:
            c = conn.cursor()
            c.execute(
                "INSERT INTO pros (name, skills, city, zip, licensed, insured, contact) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (name, skills, city, zip_code, licensed, insured, contact),
            )
            conn.commit()
        return redirect(url_for("joined"))
    return render_template("pros.html")

@app.route("/joined")
def joined():
    return render_template("joined.html")

@app.route("/admin")
def admin():
    pw = request.args.get("pw", "")
    if not pw or pw != os.getenv("ADMIN_PASSWORD", ""):
        return render_template("unauthorized.html"), 403
    q_zip = request.args.get("zip", "").strip()
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        if q_zip:
            c.execute("SELECT id, name, contact, category, zip, details, status FROM jobs WHERE zip=? ORDER BY id DESC", (q_zip,))
        else:
            c.execute("SELECT id, name, contact, category, zip, details, status FROM jobs ORDER BY id DESC")
        jobs = c.fetchall()
        c.execute("SELECT id, name, skills, city, zip, licensed, insured, contact FROM pros ORDER BY id DESC")
        pros = c.fetchall()
    return render_template("admin.html", jobs=jobs, pros=pros, pw=pw, q_zip=q_zip)

@app.route("/admin/update_status", methods=["POST"])
def update_status():
    pw = request.args.get("pw", "")
    if not pw or pw != os.getenv("ADMIN_PASSWORD", ""):
        return "Unauthorized", 403
    job_id = request.form.get("job_id")
    status = request.form.get("status","new")
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("UPDATE jobs SET status=? WHERE id=?", (status, job_id))
        conn.commit()
    return redirect(url_for("admin", pw=pw))

@app.route("/invoice/<int:job_id>")
def invoice(job_id):
    stripe_link = os.getenv("STRIPE_PAYMENT_LINK", "#")
    return render_template("invoice.html", job_id=job_id, stripe_link=stripe_link)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
