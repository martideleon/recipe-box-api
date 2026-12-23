"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import sqlite3
import os
import jwt

from flask import Flask, g, jsonify, request, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
import jwt
from dotenv import load_dotenv
from functools import wraps
from .config import DevelopmentConfig, TestingConfig, ProductionConfig

load_dotenv()
config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}

def create_app(config_name):
    app = Flask(__name__)
    app.config.from_object(config_map[config_name])


    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(current_app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys = ON")
        return g.db


    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()


    def recipe_to_dict(row):
        return {
            "id": row["id"],
            "title": row["title"],
            "ingredients": row["ingredients"],
            "instructions": row["instructions"],
            "is_public": bool(row["is_public"]),
            "owner_id": row["owner_id"]
        }

    def hash_password(plain_password: str) -> str:
        return generate_password_hash(plain_password)


    def verify_password(stored_hash: str, candidate_password: str) -> bool:
        return check_password_hash(stored_hash, candidate_password)

    def owner_or_admin_required(f):
        @wraps(f)
        def wrapper(recipe_id, *args, **kwargs):
            auth_header = request.headers.get("Authorization","")
            if not auth_header.startswith("Bearer "):
                return jsonify({"error": "missing or invalid Authorization header"}), 401

            token = auth_header.removeprefix("Bearer ").strip()

            try:
                payload = jwt.decode(token, current_app.config["JWT_SECRET"], algorithms=[current_app.config["JWT_ALGORITHM"]])
            except jwt.InvalidTokenError:
                return jsonify({"error": "invalid token"}), 401
            
            user_id = payload.get("sub")
            role = payload.get("role")
            if user_id is None:
                return jsonify({"error": "token missing sub claim"}), 401
            
            db = get_db()
            row = db.execute(
                "SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
            if row is None:
                return jsonify({"error": "recipe not found"}), 404
            
            owner_id = row["owner_id"]
            is_owner = str(owner_id) == str(user_id)
            is_admin = role == 'admin'
        
            if not (is_owner or is_admin):
                return jsonify({"error": "you do not own this recipe"}), 403

            # checks passed - call and return original route
            return f(recipe_id, *args, **kwargs)
        
        return wrapper

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    @app.post("/login")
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

    @app.get("/recipes")
    def list_recipes():
        rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
        return jsonify([recipe_to_dict(r) for r in rows])


    @app.get("/recipes/<int:recipe_id>")
    def get_recipe(recipe_id):
        row = get_db().execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()
        if row is None:
            return jsonify({"error": "recipe not found"}), 404
        return jsonify(recipe_to_dict(row))


    @app.post("/recipes")
    def create_recipe():
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "missing or invalid Authorization header"}), 401

        token = auth_header.removeprefix("Bearer ").strip()

        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token expired, please log in again"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "invalid token"}), 401
        

        user_id = payload.get("sub")
        if user_id is None:
            return jsonify({"error": "token missing sub claim"}), 401
        
        data = request.get_json(silent=True)
        if not data or not data.get("title") or not data.get("ingredients"):
            return jsonify({"error": "title and ingredients are required"}), 400
        db = get_db()
        try:
            cur = db.execute(
                "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    data["title"],
                    data["ingredients"],
                    data.get("instructions", ""),
                    1 if data.get("is_public", True) else 0,
                    user_id
                ),
            )
            db.commit()
        except sqlite3.IntegrityError:
            return jsonify({"error": "a recipe with that title already exists"}), 409
        row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
        return jsonify(recipe_to_dict(row)), 201

    @app.post("/register")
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


    @app.patch("/recipes/<int:recipe_id>")
    @owner_or_admin_required
    def update_recipe(recipe_id):
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "a JSON body is required"}), 400
        fields, values = [], []
        for column in ("title", "ingredients", "instructions"):
            if column in data:
                fields.append(f"{column} = ?")
                values.append(data[column])
        if "is_public" in data:
            fields.append("is_public = ?")
            values.append(1 if data["is_public"] else 0)
        if not fields:
            return jsonify({"error": "nothing to update"}), 400
        values.append(recipe_id)

        db = get_db()
        
    
        try:
            cur = db.execute(
                f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values
            )
            db.commit()
        except sqlite3.IntegrityError:
            return jsonify({"error": "a recipe with that title already exists"}), 409
        
        updated_row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()
        return jsonify(recipe_to_dict(updated_row))



    @app.delete("/recipes/<int:recipe_id>")
    @owner_or_admin_required
    def delete_recipe(recipe_id):    
        db = get_db()
        
        cur = db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
        db.commit()
    
        return "", 204
    return app

if __name__ == "__main__":
    app.run(debug=True)

  