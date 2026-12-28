import os
from pathlib import Path
from datetime import datetime, timezone
from pymongo import MongoClient
from dotenv import load_dotenv

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

# Connect to MongoDB
MONGODB_URL = os.getenv(
    "MONGODB_URL",
    "mongodb://localhost:27017/"
)

client = MongoClient(
    MONGODB_URL,
    serverSelectionTimeoutMS=5000
)

# Select database and collection
db = client["bike_sharing_db"]
records_collection = db["records"]

# Save a record
def save_record(
    record_type,
    user_request,
    response,
    prediction=None,
    sources=None
):
    record = {
        "record_type": record_type,
        "user_request": user_request,
        "response": response,
        "prediction": prediction,
        "sources": sources or [],
        "created_at": datetime.now(timezone.utc)
    }
    result = records_collection.insert_one(record)
    return str(result.inserted_id)
