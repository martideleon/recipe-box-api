from flask import Blueprint, jsonify, request, current_app
import sqlite3
import jwt

recipes_bp = Blueprint("recipes", __name__)

@recipes_bp.route("/", methods=["GET"])
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])

@recipes_bp.route("/<int:recipe_id>", methods=["GET"])
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))


# @recipes_bp.route("/", methods=["POST"])
# def create_recipe():
#     auth_header = request.headers.get("Authorization", "")
#     if not auth_header.startswith("Bearer "):
#         return jsonify({"error": "missing or invalid Authorization header"}), 401

#     token = auth_header.removeprefix("Bearer ").strip()

#     JWT_SECRET=current_app.config["JWT_SECRET"]
#     JWT_ALGORITHM=current_app.config["JWT_ALGORITHM"]

#     try:
#         payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
#     except jwt.ExpiredSignatureError:
#         return jsonify({"error": "token expired, please log in again"}), 401
#     except jwt.InvalidTokenError:
#         return jsonify({"error": "invalid token"}), 401
    

#     user_id = payload.get("sub")
#     if user_id is None:
#         return jsonify({"error": "token missing sub claim"}), 401
    
#     data = request.get_json(silent=True)
#     if not data or not data.get("title") or not data.get("ingredients"):
#         return jsonify({"error": "title and ingredients are required"}), 400
#     db = get_db()
#     try:
#         cur = db.execute(
#             "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
#             " VALUES (?, ?, ?, ?, ?)",
#             (
#                 data["title"],
#                 data["ingredients"],
#                 data.get("instructions", ""),
#                 1 if data.get("is_public", True) else 0,
#                 user_id
#             ),
#         )
#         db.commit()
#     except sqlite3.IntegrityError:
#         return jsonify({"error": "a recipe with that title already exists"}), 409
#     row = db.execute(
#         "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
#     ).fetchone()
#     return jsonify(recipe_to_dict(row)), 201