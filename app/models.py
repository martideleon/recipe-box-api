from flask import current_app
from app.models_orm import Recipe, User
from app.extensions import db
from sqlalchemy.exc import IntegrityError

def get_all_recipes():
    rows = Recipe.query.all()
    return rows

def recipe_to_dict(recipe):
        return {
            "id": recipe.id,
            "title": recipe.title,
            "ingredients": recipe.ingredients,
            "instructions": recipe.instructions,
            "cook_time": recipe.cook_time,
            "is_public": recipe.is_public,
            "user_id": recipe.user_id
        }

def get_recipe_by_id(recipe_id):
    row = Recipe.query.filter_by(id=recipe_id).first()
    return row

def get_my_recipes(user_id):
    user = User.query.get(user_id)
    rows = user.recipes
    return rows

def create_recipe(user_id, data):
    recipe = Recipe(
        title=data["title"],
        ingredients=data["ingredients"],
        instructions=data.get("instructions", ""),
        is_public=data.get("is_public", True),
        user_id=user_id,
    )
    db.session.add(recipe)
    try:
        db.session.commit()
    except IntegrityError:
         db.session.rollback()
         return None
    return recipe

def delete_recipe(recipe_id):
    victim = Recipe.query.filter_by(id=recipe_id).first()
    if victim is None:
         return False

    db.session.delete(victim)
    db.session.commit()
    return True

def update_recipe(recipe_id, data):
    target = Recipe.query.filter_by(id=recipe_id).first()
    if target is None:
         return None, "recipe-not-found"

    if "title" in data:
        target.title = data["title"]

    if "ingredients" in data:
        target.ingredients = data["ingredients"]

    if "instructions" in data:
        target.instructions = data["instructions"]

    if "is_public" in data:
        target.is_public = data["is_public"]
    
    try:
        db.session.commit()
    except IntegrityError:
        return None, "duplicate-title"

    return target, None