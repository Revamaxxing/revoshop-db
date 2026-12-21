import os

from dotenv import load_dotenv

load_dotenv()


def _database_url():
    url = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:your_password@localhost:5432/revoshop_db",
    )
    # Some hosting services give "postgres://..."; SQLAlchemy needs "postgresql://..."
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return url


class Config:
    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"


class TestConfig:
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = "test-secret-key"