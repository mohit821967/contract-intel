# app/embeddings.py
from sentence_transformers import SentenceTransformer
import numpy as np
import threading

# Load model once (thread-safe-ish)
_MODEL_LOCK = threading.Lock()
_MODEL = None

def get_model(name: str = "all-MiniLM-L6-v2"):
    global _MODEL
    with _MODEL_LOCK:
        if _MODEL is None:
            _MODEL = SentenceTransformer(name)
    return _MODEL

def embed_texts(texts):
    """
    texts: list[str]
    returns: numpy.ndarray shape (n, dim)
    """
    model = get_model()
    emb = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    # normalize for cosine similarity
    norms = np.linalg.norm(emb, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    emb = emb / norms
    return emb
