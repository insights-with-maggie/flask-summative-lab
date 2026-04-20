from datetime import timedelta

class Config:
    SQLALCHEMY_DATABASE_URI = "sqlite:///app.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET_KEY = "super-secret-key-change-this"

    # Token lasts 1 day
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=1)