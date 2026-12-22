import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")

MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME")

if not MONGO_URI:
    raise ValueError(
        "MongoDB Configuration Error: Connection URI is missing."
    )

if not DATABASE_NAME:
    raise ValueError(
        "MongoDB Configuration Error: Database name is missing."
    )