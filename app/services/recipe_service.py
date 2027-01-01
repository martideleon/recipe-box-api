from app.models import recipe_to_dict, get_recipe_by_id, get_all_recipes, get_my_recipes as get_my_recipes_service, create_recipe as create_recipe_sv, delete_recipe as delete_recipe_sv, update_recipe as update_recipe_sv
from app.models_orm import Recipe

def get_recipe_detail(recipe_id):
    row = get_recipe_by_id(recipe_id)
    if row is None:
        return None
    return recipe_to_dict(row)

def get_my_recipes(user_id):
    recipes = get_my_recipes_service(user_id)
    return [recipe_to_dict(recipe) for recipe in recipes]

def list_all_recipes():
    rows = get_all_recipes()
    return [recipe_to_dict(row) for row in rows]

def delete_recipe(recipe_id):
    del_result = delete_recipe_sv(recipe_id)
    return del_result

def create_recipe(user_id, data):
    new_recipe = create_recipe_sv(user_id, data)
    if new_recipe == None:
        return None
    return recipe_to_dict(new_recipe)

def update_recipe(recipe_id, data):
    updated_row, error = update_recipe_sv(recipe_id, data)
    if updated_row == None:
        return None, error
    return recipe_to_dict(updated_row), None
    