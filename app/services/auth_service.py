from werkzeug.security import generate_password_hash, check_password_hash
from flask import request
from app.extensions import db
from app.models_orm import User
from sqlalchemy.exc import IntegrityError

def hash_password(plain_password: str) -> str:
    return generate_password_hash(plain_password)

def verify_password(stored_hash: str, candidate_password: str) -> bool:
    return check_password_hash(stored_hash, candidate_password)

def register_new_user(username, password):
    hashed_password = hash_password(password)
    user = User(username=username, password_hash=hashed_password)
    db.session.add(user)
    
    try:
       db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None
    return user

def authenticate_user(username, password):
    user = User.query.filter_by(username=username).first()
    if user is None:
        return None, "user-not-found" 
    if not check_password_hash(user.password_hash, password):
        return None, "wrong-password"
    return user, None

