from pymongo import MongoClient
from pymongo.database import Database

mongo_client: MongoClient | None = None
db: Database | None = None


def init_db(app) -> None:
    global mongo_client, db

    if app.config.get("MONGO_CLIENT"):
        mongo_client = app.config["MONGO_CLIENT"]
    else:
        mongo_client = MongoClient(app.config["MONGO_URI"])

    db = mongo_client[app.config["MONGO_DB_NAME"]]


def get_db() -> Database:
    if db is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return db
