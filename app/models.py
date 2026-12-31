import sqlite3
from flask import current_app
from app.models_orm import Recipe

def get_all_recipes():
    rows = Recipe.query.all()
    return rows

def recipe_to_dict(recipe):
        return {
            "id": recipe.id,
            "title": recipe.title,
            "ingredients": recipe.ingredients,
            "instructions": recipe.instructions,
            "is_public": recipe.is_public,
            "owner_id": recipe.owner_id
        }

def get_recipe_by_id(recipe_id):
    row = Recipe.query.filter_by(id=recipe_id).first()
    return row