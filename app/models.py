import sqlite3
from flask import current_app

def get_all_recipes():
    conn = sqlite3.connect(current_app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    rows = cursor.execute(
    "SELECT * FROM recipes").fetchall()
    conn.close()
    return rows

def recipe_to_dict(row):
        return {
            "id": row["id"],
            "title": row["title"],
            "ingredients": row["ingredients"],
            "instructions": row["instructions"],
            "is_public": bool(row["is_public"]),
            "owner_id": row["owner_id"]
        }

def get_recipe_by_id(recipe_id):
    conn = sqlite3.connect(current_app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    row = cursor.execute(
    "SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
    conn.close()
    return row