from flask import Blueprint, jsonify, request, current_app, g
from app.models import get_all_recipes, recipe_to_dict, get_recipe_by_id
from app.services.recipe_service import get_recipe_detail, list_all_recipes, delete_recipe as delete_recipe_service, create_recipe as create_recipe_service, update_recipe as update_recipe_service, get_my_recipes as get_my_recipes_sv
from app.middleware import owner_or_admin_required, login_required
from app.db import get_db
import sqlite3
import jwt

recipes_bp = Blueprint("recipes", __name__)

@recipes_bp.route("/", methods=["GET"])
def list_recipes():
    recipes = list_all_recipes()
    return jsonify(recipes), 200

@recipes_bp.route("/<int:recipe_id>", methods=["GET"])
def get_recipe(recipe_id):
    recipe = get_recipe_detail(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404 
    return jsonify(recipe), 200

@recipes_bp.route("/mine", methods=["GET"])
@login_required
def get_my_recipes():
    db = get_db()
    user_id = g.user_id
    my_recipes = get_my_recipes_sv(db, user_id)
    return jsonify(my_recipes)

@recipes_bp.route("/", methods=["POST"])
@login_required
def create_recipe():
    user_id = g.user_id
    
    data = request.get_json(silent=True)
    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400
    db = get_db()

    new_recipe = create_recipe_service(db, user_id, data)
    if new_recipe == None:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    
    return jsonify(new_recipe), 201

@recipes_bp.route("/<int:recipe_id>", methods=["PATCH"])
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
    
    updated_row = update_recipe_service(db, recipe_id, fields, values)
    if updated_row == None:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    return jsonify(updated_row)

@recipes_bp.route("/<int:recipe_id>", methods=["DELETE"])
@owner_or_admin_required
def delete_recipe(recipe_id):    
    db = get_db()
    
    deletion = delete_recipe_service(db, recipe_id)
    if deletion == False:
        return jsonify({"error": "recipe not found"}), 404
    else:
        return "", 204