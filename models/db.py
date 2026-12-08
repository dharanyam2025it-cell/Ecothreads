import pymongo
from flask import current_app, g
from config import Config

def get_db():
    """Returns the MongoDB database instance attached to Flask app context."""
    if 'db' not in g:
        client = pymongo.MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=3000)
        g.db_client = client
        g.db = client[Config.DB_NAME]
    return g.db

def get_mongo_client():
    """Standalone client connection helper (useful for scripts outside Flask app context)."""
    client = pymongo.MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=3000)
    return client[Config.DB_NAME]
