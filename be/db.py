from pymongo import MongoClient
from config import MONGODB_URI

client = MongoClient(MONGODB_URI)
db = client['rfp_agent']  # explicitly use database name from URI

users_collection = db.users
rfps_collection = db.rfps
proposals_collection = db.proposals