from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import check_password_hash  # and hash_password if you had a helper
from datetime import datetime, timedelta, timezone
import sqlite3
import jwt
from app.db import get_db
from app.services.auth_service import hash_password, verify_password, authenticate_user, register_new_user

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not data or not data.get("username") or not data.get("password"):
        return jsonify({"error": "username and password are required"}), 400
    db = get_db()

    new_user = register_new_user(db, data["username"], data["password"])
    if new_user == None:
        return jsonify({"error": "a user with that username already exists"}), 409
    else:
        return jsonify({"id": new_user["id"], "username": new_user["username"]}), 201

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not data or not data.get("username") or not data.get("password"):
        return jsonify({"error": "username and password are required"}), 400

    db = get_db()

    user, error = authenticate_user(db, data["username"], data["password"])
    if error == "user-not-found":
        return jsonify({"error": "user not found"}), 404
    elif error == "wrong-password":
        return jsonify({"error": "incorrect password"}), 401
    else:
        user_id = user["id"]
        payload = {"sub": str(user_id), "role": str(user["role"]), "exp": datetime.now(timezone.utc) + timedelta(hours=1)}

        token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")
        return jsonify({
            "token": token,
            "user": {
                "id": user_id,
                "username": user["username"]
            },
                }), 200