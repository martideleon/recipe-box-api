from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import check_password_hash  # and hash_password if you had a helper
from datetime import datetime, timedelta, timezone
import sqlite3
import jwt

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not data or not data.get("username") or not data.get("password"):
        return jsonify({"error": "username and password are required"}), 400
    db = get_db()

    hashed_password = hash_password(data["password"])
    
    try:
        cur = db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (data["username"], hashed_password),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a user with that username already exists"}), 409
    row = db.execute(
        "SELECT * FROM users WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify({"id": row["id"], "username": row["username"]}), 201

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not data or not data.get("username") or not data.get("password"):
        return jsonify({"error": "username and password are required"}), 400
    db = get_db()
    row = db.execute(
        "SELECT * FROM users WHERE username = ?", (data["username"],)
    ).fetchone()
    if row is None or not check_password_hash(row["password_hash"], data["password"]):
        return jsonify({"error": "invalid username or password"}), 401

    user_id = row["id"]
    payload = {"sub": str(user_id), "role": str(row["role"]), "exp": datetime.now(timezone.utc) + timedelta(hours=1)}

    token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")
    return jsonify({
        "token": token,
        "user": {
            "id": user_id,
            "username": row["username"]
        },
            }), 200