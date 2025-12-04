# scripts/index_chunks.py

import pickle
import numpy as np
from pathlib import Path

from app.db.database import SessionLocal
from app.db.models import Chunk

from app.embeddings import embed_texts
from app.vector_store import FaissStore

from app.config import DATA_DIR

def build_index():
    print("📄 Loading chunks from DB...")

    db = SessionLocal()
    chunks = db.query(Chunk).all()

    if not chunks:
        print("❌ No chunks found. Run /ingest first.")
        return

    texts = []
    metadata = []

    print(f"🔢 Found {len(chunks)} chunks. Embedding...")

    for c in chunks:
        texts.append(c.text)
        metadata.append({
            "chunk_id": c.id,
            "document_id": c.document_id,
            "page_number": c.page_number,
            "char_start": c.char_start,
            "char_end": c.char_end,
            "text": c.text
        })

    # Generate embeddings in batches
    batch_size = 64
    all_embs = []

    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        batch_embs = embed_texts(batch)
        all_embs.append(batch_embs)

        print(f"✓ Embedded batch {i // batch_size + 1}")

    embeddings = np.vstack(all_embs)

    print("🧠 Building FAISS index...")

    store = FaissStore(dim=embeddings.shape[1])
    store.build(embeddings, metadata)

    # Save FAISS + metadata
    Path(DATA_DIR).mkdir(parents=True, exist_ok=True)

    faiss_path = Path(DATA_DIR) / "faiss.index"
    meta_path = Path(DATA_DIR) / "meta.pkl"

    store.save(str(faiss_path))
    with open(meta_path, "wb") as f:
        pickle.dump(metadata, f)

    print("✅ Index built successfully!")
    print(f"📦 Saved index to: {faiss_path}")
    print(f"📦 Saved metadata to: {meta_path}")


if __name__ == "__main__":
    build_index()
