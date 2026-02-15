import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "users.db")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

app = Flask(__name__)
app.secret_key = "change-this-to-any-random-string"
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB limit

os.makedirs(UPLOAD_DIR, exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            firstname TEXT NOT NULL,
            lastname TEXT NOT NULL,
            email TEXT NOT NULL,
            address TEXT NOT NULL,
            uploaded_filename TEXT,
            uploaded_wordcount INTEGER
        )
    """)
    conn.commit()
    conn.close()

def get_user_by_username(username):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT username, password, firstname, lastname, email, address, uploaded_filename, uploaded_wordcount
        FROM users WHERE username = ?
    """, (username,))
    row = c.fetchone()
    conn.close()
    return row

def update_upload_info(username, filename, wordcount):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        UPDATE users
        SET uploaded_filename = ?, uploaded_wordcount = ?
        WHERE username = ?
    """, (filename, wordcount, username))
    conn.commit()
    conn.close()

@app.route("/")
def home():
    return redirect(url_for("register_page"))

@app.route("/register", methods=["GET"])
def register_page():
    return render_template("register.html")

@app.route("/register", methods=["POST"])
def register_submit():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    firstname = request.form.get("firstname", "").strip()
    lastname = request.form.get("lastname", "").strip()
    email = request.form.get("email", "").strip()
    address = request.form.get("address", "").strip()

    if not all([username, password, firstname, lastname, email, address]):
        flash("Please fill all fields.")
        return redirect(url_for("register_page"))

    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("""
            INSERT INTO users (username, password, firstname, lastname, email, address)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (username, password, firstname, lastname, email, address))
        conn.commit()
        conn.close()
    except sqlite3.IntegrityError:
        flash("Username already exists. Please choose another.")
        return redirect(url_for("register_page"))

    return redirect(url_for("profile", username=username))

@app.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login_submit():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()

    user = get_user_by_username(username)
    if not user:
        flash("User not found.")
        return redirect(url_for("login_page"))

    if password != user[1]:
        flash("Invalid password.")
        return redirect(url_for("login_page"))

    return redirect(url_for("profile", username=username))

@app.route("/profile/<username>", methods=["GET"])
def profile(username):
    user = get_user_by_username(username)
    if not user:
        flash("User not found.")
        return redirect(url_for("register_page"))

    # user tuple indices:
    # 0 username, 1 password, 2 firstname, 3 lastname, 4 email, 5 address, 6 uploaded_filename, 7 uploaded_wordcount
    return render_template("profile.html", user=user)

@app.route("/upload/<username>", methods=["POST"])
def upload_file(username):
    user = get_user_by_username(username)
    if not user:
        flash("User not found.")
        return redirect(url_for("register_page"))

    if "file" not in request.files:
        flash("No file part.")
        return redirect(url_for("profile", username=username))

    f = request.files["file"]
    if f.filename == "":
        flash("No selected file.")
        return redirect(url_for("profile", username=username))

    # Assignment expects Limerick.txt, but we won't hard-fail if name differs.
    filename = f.filename

    save_path = os.path.join(app.config["UPLOAD_FOLDER"], f"{username}__{filename}")
    f.save(save_path)

    # word count
    try:
        with open(save_path, "r", encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
        wordcount = len(text.split())
    except Exception:
        wordcount = None

    update_upload_info(username, os.path.basename(save_path), wordcount if wordcount is not None else 0)
    flash(f"Uploaded successfully. Word count: {wordcount}")
    return redirect(url_for("profile", username=username))

@app.route("/download/<username>", methods=["GET"])
def download_file(username):
    user = get_user_by_username(username)
    if not user:
        flash("User not found.")
        return redirect(url_for("register_page"))

    uploaded_filename = user[6]
    if not uploaded_filename:
        flash("No file uploaded yet.")
        return redirect(url_for("profile", username=username))

    return send_from_directory(app.config["UPLOAD_FOLDER"], uploaded_filename, as_attachment=True)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)


