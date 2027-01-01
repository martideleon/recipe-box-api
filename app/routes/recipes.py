from flask import Blueprint, jsonify, request, current_app, g
from app.models import get_all_recipes, recipe_to_dict, get_recipe_by_id
from app.services.recipe_service import get_recipe_detail, list_all_recipes, delete_recipe as delete_recipe_service, create_recipe as create_recipe_service, update_recipe as update_recipe_service, get_my_recipes as get_my_recipes_sv
from app.middleware import owner_or_admin_required, login_required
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
    user_id = g.user_id
    my_recipes = get_my_recipes_sv(user_id)
    return jsonify(my_recipes)

@recipes_bp.route("/", methods=["POST"])
@login_required
def create_recipe():
    user_id = g.user_id
    
    data = request.get_json(silent=True)
    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400

    new_recipe = create_recipe_service(user_id, data)
    if new_recipe == None:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    
    return jsonify(new_recipe), 201

@recipes_bp.route("/<int:recipe_id>", methods=["PATCH"])
@owner_or_admin_required
def update_recipe(recipe_id):
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    updated_row, error = update_recipe_service(recipe_id, data)
    if error == "recipe-not-found":
        return jsonify({"error": "recipe not found"}), 404
    if error == "duplicate-title":
        return jsonify({"error": "a recipe with that title already exists"}), 409
    return jsonify(updated_row)

@recipes_bp.route("/<int:recipe_id>", methods=["DELETE"])
@owner_or_admin_required
def delete_recipe(recipe_id):    
    deletion = delete_recipe_service(recipe_id)
    if deletion == False:
        return jsonify({"error": "recipe not found"}), 404
    else:
        return "", 204