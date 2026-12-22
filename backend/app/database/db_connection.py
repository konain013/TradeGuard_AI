
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from app.core.config import MONGO_URI, DATABASE_NAME

try:
    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=5000
    )

    client.admin.command("ping")

    db = client[DATABASE_NAME]

    print("MongoDB connection established successfully.")

except PyMongoError as error:
    print(f"MongoDB Connection Error: {error}")
    raise
