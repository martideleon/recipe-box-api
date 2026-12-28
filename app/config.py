import os

class Config:
    DEBUG = False
    DATABASE = "recipes.db"   # shared default; we can override later if needed
    JWT_SECRET = os.environ.get("JWT_SECRET")

    if not JWT_SECRET:
        raise RuntimeError("JWT_SECRET environment variable is required but missing")
    JWT_ALGORITHM = "HS256"


class DevelopmentConfig(Config):
    DEBUG = True              # dev has debug on

class TestingConfig(Config):
    DEBUG = False             # usually off; db may change later
    DATABASE = "test_recipes.db"

class ProductionConfig(Config):
    DEBUG = False             # stays off in prod