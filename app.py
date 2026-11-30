from flask import Flask, render_template_string, request, redirect, url_for, session
import sqlite3
import os
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")

DB_PATH = "feedback.db"

# Set your admin dashboard password via an environment variable on Render.
# Locally it falls back to "changeme123" — change this before deploying!
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "changeme123")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            submitted_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return wrapper


# ---------- Public feedback form ----------

FEEDBACK_FORM_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Feedback Form</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: Arial, sans-serif; max-width: 480px; margin: 60px auto; padding: 0 20px; }
        h1 { font-size: 22px; }
        label { display: block; margin-top: 14px; font-weight: bold; }
        input, textarea { width: 100%; padding: 8px; margin-top: 4px; box-sizing: border-box; }
        button { margin-top: 20px; padding: 10px 18px; background: #2563eb; color: white; border: none; border-radius: 4px; cursor: pointer; }
        .success { background: #ecfdf5; border: 1px solid #10b981; padding: 12px; border-radius: 4px; margin-bottom: 16px; }
    </style>
</head>
<body>
    <h1>Send us feedback</h1>
    {% if submitted %}
        <div class="success">Thanks! Your feedback was submitted.</div>
    {% endif %}
    <form method="POST">
        <label>Name</label>
        <input type="text" name="name" required>
        <label>Email</label>
        <input type="email" name="email" required>
        <label>Message</label>
        <textarea name="message" rows="5" required></textarea>
        <button type="submit">Submit</button>
    </form>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def feedback_form():
    submitted = False
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        if name and email and message:
            conn = sqlite3.connect(DB_PATH)
            conn.execute(
                "INSERT INTO feedback (name, email, message, submitted_at) VALUES (?, ?, ?, ?)",
                (name, email, message, datetime.utcnow().isoformat())
            )
            conn.commit()
            conn.close()
            submitted = True

    return render_template_string(FEEDBACK_FORM_HTML, submitted=submitted)


# ---------- Admin login ----------

LOGIN_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Admin Login</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: Arial, sans-serif; max-width: 360px; margin: 100px auto; padding: 0 20px; }
        input { width: 100%; padding: 8px; margin-top: 10px; box-sizing: border-box; }
        button { margin-top: 16px; padding: 10px 18px; background: #2563eb; color: white; border: none; border-radius: 4px; cursor: pointer; }
        .error { color: #dc2626; margin-top: 10px; }
    </style>
</head>
<body>
    <h2>Admin Dashboard Login</h2>
    <form method="POST">
        <input type="password" name="password" placeholder="Admin password" required>
        <button type="submit">Log in</button>
    </form>
    {% if error %}<p class="error">Incorrect password.</p>{% endif %}
</body>
</html>
"""


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = False
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["is_admin"] = True
            return redirect(url_for("admin_dashboard"))
        error = True
    return render_template_string(LOGIN_HTML, error=error)


@app.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect(url_for("admin_login"))


# ---------- Admin dashboard ----------

DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Feedback Dashboard</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; }
        table { width: 100%; border-collapse: collapse; margin-top: 16px; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; font-size: 14px; }
        th { background: #f3f4f6; }
        a.logout { float: right; }
    </style>
</head>
<body>
    <a class="logout" href="{{ url_for('admin_logout') }}">Log out</a>
    <h1>Feedback submissions ({{ entries|length }})</h1>
    <table>
        <tr><th>#</th><th>Name</th><th>Email</th><th>Message</th><th>Submitted (UTC)</th></tr>
        {% for e in entries %}
        <tr>
            <td>{{ e[0] }}</td>
            <td>{{ e[1] }}</td>
            <td>{{ e[2] }}</td>
            <td>{{ e[3] }}</td>
            <td>{{ e[4] }}</td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""


@app.route("/admin")
@login_required
def admin_dashboard():
    conn = sqlite3.connect(DB_PATH)
    entries = conn.execute(
        "SELECT id, name, email, message, submitted_at FROM feedback ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return render_template_string(DASHBOARD_HTML, entries=entries)


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
