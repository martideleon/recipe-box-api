from app.db import get_db
import jwt
from functools import wraps
from flask import jsonify, request, current_app, g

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

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization","")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "missing or invalid Authorization header"}), 401

        token = auth_header.removeprefix("Bearer ").strip()

        try:
            payload = jwt.decode(token, current_app.config["JWT_SECRET"], algorithms=[current_app.config["JWT_ALGORITHM"]])
        except jwt.InvalidTokenError:
            return jsonify({"error": "invalid token"}), 401
        
        user_id = payload.get("sub")
        if user_id is None:
            return jsonify({"error": "token missing sub claim"}), 401

        g.user_id = user_id

        return f(*args, **kwargs)
    return wrapper