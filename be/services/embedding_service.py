import pinecone
from sentence_transformers import SentenceTransformer
from config import PINECONE_API_KEY, PINECONE_ENVIRONMENT, PINECONE_INDEX_NAME
import hashlib
import logging

# Lazy initialization
_model = None
_index = None
_pinecone_available = True  # flag to avoid repeated failures

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer('all-MiniLM-L6-v2')
    return _model

def get_index():
    global _index, _pinecone_available
    if _index is None and _pinecone_available:
        try:
            if not PINECONE_API_KEY or not PINECONE_ENVIRONMENT:
                logging.warning("Pinecone API key or environment not set")
                _pinecone_available = False
                return None
            pinecone.init(api_key=PINECONE_API_KEY, environment=PINECONE_ENVIRONMENT)
            # Check if index exists (list_indexes may fail if environment is wrong)
            if PINECONE_INDEX_NAME not in pinecone.list_indexes():
                pinecone.create_index(PINECONE_INDEX_NAME, dimension=384, metric="cosine")
            _index = pinecone.Index(PINECONE_INDEX_NAME)
        except Exception as e:
            logging.error(f"Pinecone initialization failed: {e}")
            _pinecone_available = False
            return None
    return _index

def embed_text(text: str):
    return get_model().encode(text).tolist()

def store_rfp_chunks(rfp_id: str, chunks: list):
    index = get_index()
    if index is None:
        logging.warning("Pinecone not available, skipping vector storage")
        return
    vectors = []
    for i, chunk in enumerate(chunks):
        vec = embed_text(chunk)
        vector_id = f"{rfp_id}_{i}"
        vectors.append((vector_id, vec, {"rfp_id": rfp_id, "chunk_index": i, "text": chunk}))
    index.upsert(vectors)

def retrieve_relevant_chunks(query: str, rfp_id: str = None, top_k: int = 5):
    index = get_index()
    if index is None:
        logging.warning("Pinecone not available, returning empty chunks")
        return []
    query_vec = embed_text(query)
    filter_dict = {"rfp_id": rfp_id} if rfp_id else None
    results = index.query(vector=query_vec, top_k=top_k, include_metadata=True, filter=filter_dict)
    return [match["metadata"]["text"] for match in results["matches"]]