"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import sqlite3
import os
import jwt

from flask import Flask, g, jsonify, request, current_app
from werkzeug.security import check_password_hash
from app.services.auth_service import hash_password, verify_password
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from functools import wraps
from .config import DevelopmentConfig, TestingConfig, ProductionConfig
from app.db import init_db
from app.middleware import owner_or_admin_required
from app.extensions import db


load_dotenv()
config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}

def create_app(config_name):
    app = Flask(__name__)
    app.config.from_object(config_map[config_name])
    # register Blueprints
    from app.routes.recipes import recipes_bp
    from app.routes.auth import auth_bp
    app.register_blueprint(recipes_bp, url_prefix="/recipes")
    app.register_blueprint(auth_bp, url_prefix="")

    # ensure tables exist
    init_db(app)

    db.init_app(app)
    
    from . import models_orm

    return app


  