from app.models import recipe_to_dict, get_recipe_by_id, get_all_recipes
import sqlite3

def get_recipe_detail(recipe_id):
    row = get_recipe_by_id(recipe_id)
    if row is None:
        return None
    return recipe_to_dict(row)

def get_my_recipes(db, user_id):
    recipes = db.execute("SELECT * FROM recipes WHERE owner_id = ?", (user_id)).fetchall()
    return [recipe_to_dict(recipe) for recipe in recipes]

def list_all_recipes():
    rows = get_all_recipes()
    return [recipe_to_dict(row) for row in rows]

def delete_recipe(db, recipe_id):
    cur = db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()
    # True if one or more rows deleted, False if zero
    return cur.rowcount > 0

def create_recipe(db, user_id, data):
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
        return None
    new_recipe = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
    return recipe_to_dict(new_recipe)

def update_recipe(db, recipe_id, fields, values):
    try:
        cur = db.execute(
            f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values
        )
        db.commit()
    except sqlite3.IntegrityError:
        return None
    
    updated_row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    return recipe_to_dict(updated_row)
    