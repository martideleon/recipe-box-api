import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__))) # folder of folder of config
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")

class Config:
    DEBUG = False
    DATABASE = os.path.join(INSTANCE_DIR, "recipes.db")   # shared default; we can override later if needed
    JWT_SECRET = os.environ.get("JWT_SECRET")

    if not JWT_SECRET:
        raise RuntimeError("JWT_SECRET environment variable is required but missing")
    JWT_ALGORITHM = "HS256"

    # NEW: allow override for migrations
    MIGRATIONS_DATABASE = os.environ.get("MIGRATIONS_DATABASE")

    if MIGRATIONS_DATABASE:
        if os.path.isabs(MIGRATIONS_DATABASE):
            DATABASE = MIGRATIONS_DATABASE
        else:
            DATABASE = os.path.join(BASE_DIR, MIGRATIONS_DATABASE)
    else:
        DATABASE = os.path.join(INSTANCE_DIR, "recipes.db")

    SQLALCHEMY_DATABASE_URI = "sqlite:///" + DATABASE
    SQLALCHEMY_TRACK_MODIFICATIONS = False

class DevelopmentConfig(Config):
    DEBUG = True              # dev has debug on

class TestingConfig(Config):
    DEBUG = False             # usually off; db may change later
    DATABASE = os.path.join(INSTANCE_DIR, "test_recipes.db")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + DATABASE

class ProductionConfig(Config):
    DEBUG = False             # stays off in prod