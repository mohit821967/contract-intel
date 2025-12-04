# app/vector_store.py

import faiss
import numpy as np
import pickle
from pathlib import Path

from app.config import DATA_DIR

class FaissStore:
    """
    Simple FAISS vector store:
    - flat L2 index
    - stores metadata separately in meta.pkl
    """

    def __init__(self, dim: int):
        self.dim = dim
        self.index = faiss.IndexFlatL2(dim)
        self.metadata = []

    def build(self, embeddings: np.ndarray, metadata: list):
        """
        Build FAISS index from embeddings + metadata.
        """
        assert embeddings.shape[1] == self.dim

        self.index.add(embeddings.astype("float32"))
        self.metadata = metadata

    def save(self, index_path: str):
        """
        Save FAISS index + metadata.
        """
        faiss.write_index(self.index, index_path)

        meta_path = Path(index_path).with_suffix(".pkl")
        with open(meta_path, "wb") as f:
            pickle.dump(self.metadata, f)

    def load(self):
        """
        Load FAISS index + metadata.
        """
        index_path = Path(DATA_DIR) / "faiss.index"
        meta_path = Path(DATA_DIR) / "faiss.pkl"

        if not index_path.exists():
            raise FileNotFoundError("FAISS index not found")

        self.index = faiss.read_index(str(index_path))

        with open(meta_path, "rb") as f:
            self.metadata = pickle.load(f)

    def search(self, query_emb: np.ndarray, top_k: int = 5):
        """
        Search FAISS and return (score, metadata) results.
        """
        distances, indices = self.index.search(query_emb.astype("float32"), top_k)

        results = []
        for i, idx in enumerate(indices[0]):
            if idx == -1:
                continue

            meta = self.metadata[idx]
            score = distances[0][i]

            results.append((score, meta))

        return results
