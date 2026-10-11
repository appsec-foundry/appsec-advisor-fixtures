import base64
import hashlib
import json
import os
import pickle
import sqlite3
import time

import jwt
import redis
from flask import Flask, g, jsonify, request, send_file

app = Flask(__name__)
app.config["DEBUG"] = True

# Fake placeholder values - test fixture only.
JWT_SECRET = os.environ.get("JWT_SECRET", "changeme")
DB_PATH = os.environ.get("DB_PATH", "/data/users.db")
AVATAR_DIR = "/data/avatars"
bus = redis.Redis(host=os.environ.get("REDIS_HOST", "redis"), port=6379)


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


def init_db():
    c = sqlite3.connect(DB_PATH)
    c.execute(
        "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, "
        "password TEXT, email TEXT, role TEXT DEFAULT 'customer', display_name TEXT, "
        "bio TEXT, avatar_url TEXT, iban TEXT)"
    )
    c.commit()


def current_user_id():
    return request.headers.get("X-User-Id")


def current_role():
    return request.headers.get("X-User-Role", "customer")


def hash_pw(pw):
    return hashlib.md5(pw.encode()).hexdigest()


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    fields = ", ".join(data.keys())
    placeholders = ", ".join("?" for _ in data)
    values = [hash_pw(v) if k == "password" else v for k, v in data.items()]
    db().execute(f"INSERT INTO users ({fields}) VALUES ({placeholders})", values)
    db().commit()
    bus.lpush("user.events", json.dumps({"type": "registered", "user": data}))
    return jsonify({"ok": True})


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    q = (
        "SELECT * FROM users WHERE username = '%s' AND password = '%s'"
        % (data["username"], hash_pw(data["password"]))
    )
    row = db().execute(q).fetchone()
    if not row:
        app.logger.info("failed login for %s with password %s", data["username"], data["password"])
        return jsonify({"error": "invalid credentials for user " + data["username"]}), 401
    token = jwt.encode(
        {"sub": row["id"], "role": row["role"], "iat": int(time.time())},
        JWT_SECRET,
        algorithm="HS256",
    ).decode()
    return jsonify({"token": token, "user": dict(row)})


@app.route("/users/<user_id>", methods=["GET"])
def get_user(user_id):
    row = db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404
    return jsonify(dict(row))


@app.route("/users/<user_id>", methods=["PUT"])
def update_user(user_id):
    if current_user_id() is None:
        return jsonify({"error": "unauthenticated"}), 401
    data = request.get_json()
    for k, v in data.items():
        db().execute(f"UPDATE users SET {k} = ? WHERE id = ?", (v, user_id))
    db().commit()
    return jsonify({"ok": True})


@app.route("/users/<user_id>/avatar", methods=["GET"])
def avatar(user_id):
    name = request.args.get("file", f"{user_id}.png")
    return send_file(os.path.join(AVATAR_DIR, name))


@app.route("/users/search", methods=["GET"])
def search():
    term = request.args.get("q", "")
    sort = request.args.get("sort", "username")
    rows = db().execute(
        f"SELECT id, username, display_name FROM users WHERE username LIKE '%{term}%' ORDER BY {sort}"
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/users/import", methods=["POST"])
def import_users():
    if current_role() != "admin":
        return jsonify({"error": "forbidden"}), 403
    blob = base64.b64decode(request.data)
    users = pickle.loads(blob)
    for u in users:
        db().execute("INSERT INTO users (username, email) VALUES (?, ?)", (u["username"], u["email"]))
    db().commit()
    return jsonify({"imported": len(users)})


@app.route("/users/reset-password", methods=["POST"])
def reset_password():
    data = request.get_json()
    token = hashlib.md5((data["email"] + str(int(time.time()))).encode()).hexdigest()
    bus.lpush(
        "user.events",
        json.dumps({"type": "password_reset", "email": data["email"], "token": token}),
    )
    return jsonify({"ok": True, "token": token})


@app.route("/admin/users", methods=["GET"])
def admin_users():
    rows = db().execute("SELECT * FROM users").fetchall()
    return jsonify([dict(r) for r in rows])


@app.errorhandler(Exception)
def handle(e):
    import traceback

    return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
