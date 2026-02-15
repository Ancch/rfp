import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/rfp_agent")
JWT_SECRET = os.getenv("JWT_SECRET", "secret")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_ENVIRONMENT = os.getenv("PINECONE_ENVIRONMENT")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "rfp-knowledge")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LYZR_API_KEY = os.getenv("LYZR_API_KEY")