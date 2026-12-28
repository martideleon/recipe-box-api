from werkzeug.security import generate_password_hash, check_password_hash
from flask import request

def hash_password(plain_password: str) -> str:
    return generate_password_hash(plain_password)

def verify_password(stored_hash: str, candidate_password: str) -> bool:
    return check_password_hash(stored_hash, candidate_password)

def register_new_user(db, username, password):
    hashed_password = hash_password(password)
    
    try:
        cur = db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, hashed_password),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return None
    row = db.execute(
        "SELECT * FROM users WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return row

def authenticate_user(db, username, password):
    row = db.execute(
        "SELECT id, username, role, password_hash FROM users WHERE username = ?", (username,)
    ).fetchone()
    if row is None:
        return None, "user-not-found" 
    if not check_password_hash(row["password_hash"], password):
        return None, "wrong-password"
    return row, None

