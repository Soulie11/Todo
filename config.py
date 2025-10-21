import os
from dotenv import load_dotenv

load_dotenv()

def _get_db_uri():
    # prefer DATABASE_URL, fallback to SQLALCHEMY_DATABASE_URI
    return os.getenv("DATABASE_URL") or os.getenv("SQLALCHEMY_DATABASE_URI")

class Settings:
    SQLALCHEMY_DATABASE_URI = _get_db_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False
