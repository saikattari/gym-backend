import bcrypt
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)

# DB connect
conn = sqlite3.connect("gym.db", check_same_thread=False)
cursor = conn.cursor()

# USERS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password BLOB
)
""")

# CONTACT TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT
)
""")

# ✅ REGISTER
@app.route("/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    # 🔐 hash password
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    cursor.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        (username, hashed)
    )
    conn.commit()

    return jsonify({"message": "User registered ✅"})


@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    user = cursor.fetchone()

    if user:
        stored_password = user[2]

        # 🔥 ensure bytes
        if isinstance(stored_password, str):
            stored_password = stored_password.encode('utf-8')

        if bcrypt.checkpw(password.encode('utf-8'), stored_password):
            return jsonify({"message": "Login success 🔥"})
        else:
            return jsonify({"message": "Invalid credentials ❌"})
    else:
        return jsonify({"message": "User not found ❌"})


# HOME
@app.route("/")
def home():
    return "Backend Running"


# CONTACT FORM
@app.route("/contact", methods=["POST"])
def contact():
    data = request.json
    name = data.get("name")
    email = data.get("email")

    cursor.execute(
        "INSERT INTO contacts (name, email) VALUES (?, ?)",
        (name, email)
    )
    conn.commit()

    return jsonify({"message": "Saved in DB 🔥"})


# VIEW USERS
@app.route("/users")
def users():
    cursor.execute("SELECT * FROM users")
    return str(cursor.fetchall())


# VIEW CONTACTS
@app.route("/contacts")
def contacts():
    cursor.execute("SELECT * FROM contacts")
    return str(cursor.fetchall())

# ✅ UPDATE PASSWORD
@app.route("/update-password", methods=["PUT"])
def update_password():
    data = request.json
    username = data.get("username")
    new_password = data.get("password")

    # hash new password
    hashed = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())

    cursor.execute("UPDATE users SET password=? WHERE username=?", (hashed, username))
    conn.commit()

    if cursor.rowcount > 0:
        return jsonify({"message": "Password updated ✅"})
    else:
        return jsonify({"message": "User not found ❌"}), 404


# ✅ DELETE USER
@app.route("/delete-user", methods=["DELETE"])
def delete_user():
    data = request.json
    username = data.get("username")

    cursor.execute("DELETE FROM users WHERE username=?", (username,))
    conn.commit()

    if cursor.rowcount > 0:
        return jsonify({"message": "User deleted 🗑️"})
    else:
        return jsonify({"message": "User not found ❌"}), 404


# ALWAYS LAST
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)