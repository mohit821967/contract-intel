# app/main.py

from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import PlainTextResponse, StreamingResponse
from pathlib import Path
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
import shutil
import uuid
import logging

from app.logging_utils import redacted_log
from app.config import DATA_DIR

# DB / Models
from app.db.database import SessionLocal
from app.db.models import Document, Chunk

# PDF + Chunking
from app.pdf_parser import parse_pdf
from app.chunker import chunk_text

# RAG Components
from app.embeddings import embed_texts
from app.vector_store import FaissStore

from app.pdf_parser import parse_pdf



app = FastAPI(title="Contract Intelligence API", version="0.3.0")

# Metrics
INGEST_COUNT = Counter("ingest_requests_total", "Total number of ingest requests")
EXTRACT_COUNT = Counter("extract_requests_total", "Total number of extract requests")
ASK_COUNT = Counter("ask_requests_total", "Total number of ask requests")
AUDIT_COUNT = Counter("audit_requests_total", "Total number of audit requests")

logger = logging.getLogger("contract_intel")
logging.basicConfig(level=logging.INFO)

Path(DATA_DIR).mkdir(parents=True, exist_ok=True)

########################################################
# ROOT ROUTE
########################################################
@app.get("/", tags=["root"])
async def root():
    return {
        "message": "Contract Intelligence API is running",
        "swagger": "/docs",
        "health": "/healthz"
    }

########################################################
# HEALTH & METRICS
########################################################
@app.get("/healthz", tags=["admin"])
async def healthz():
    return {"status": "ok"}

@app.get("/metrics", include_in_schema=False)
async def metrics():
    resp = generate_latest()
    return PlainTextResponse(resp.decode("utf-8"), media_type=CONTENT_TYPE_LATEST)


########################################################
# INGEST ENDPOINT (PDF → DB + Chunks)
########################################################
@app.post("/ingest", tags=["ingest"])
async def ingest(files: list[UploadFile] = File(...)):
    INGEST_COUNT.inc()
    db = SessionLocal()

    stored_docs = []

    for upload in files:
        document_id = str(uuid.uuid4())
        safe_name = f"{document_id}_{upload.filename}"
        out_path = Path(DATA_DIR) / safe_name

        # Save PDF
        with out_path.open("wb") as buffer:
            shutil.copyfileobj(upload.file, buffer)

        logger.info(redacted_log(f"Saved file: {safe_name}"))

        # Parse PDF
        full_text, pages = parse_pdf(str(out_path))

        # Save document record
        new_doc = Document(
            id=document_id,
            filename=upload.filename,
            stored_path=str(out_path),
            num_pages=len(pages),
            text_length=len(full_text)
        )
        db.add(new_doc)
        db.commit()

        # Chunking
        chunks = chunk_text(pages)
        for ch in chunks:
            db_chunk = Chunk(
                id=ch["id"],
                document_id=document_id,
                page_number=ch["page_number"],
                char_start=ch["char_start"],
                char_end=ch["char_end"],
                text=ch["text"]
            )
            db.add(db_chunk)

        db.commit()
        stored_docs.append(document_id)

    return {"document_ids": stored_docs}



########################################################
# EXTRACTION ENDPOINT (Regex + AI Fallback)
########################################################
@app.post("/extract", tags=["extract"])
async def extract(document_id: str):
    EXTRACT_COUNT.inc()

    db = SessionLocal()
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        return {"error": "document_id not found"}

    # Parse again (or store text in DB next time)
    full_text, _ = parse_pdf(doc.stored_path)

    # Apply extraction rules + AI fallback
    from app.extractors.extractor import run_extraction
    fields = run_extraction(full_text)

    return {
        "document_id": document_id,
        "fields": fields
    }



########################################################
# RAG ASK ENDPOINT (REAL IMPLEMENTATION)
########################################################
@app.post("/ask", tags=["rag"])
async def ask(question: str, document_ids: list[str] = [], top_k: int = 5):
    ASK_COUNT.inc()

    # Load FAISS index
    store = FaissStore(dim=384)   # MiniLM-L6-v2 = 384 dims
    try:
        store.load()
    except Exception as e:
        return {
            "error": "Embedding index not found. Run scripts/index_chunks.py first.",
            "detail": str(e)
        }

    # Embed question
    q_emb = embed_texts([question])  # shape (1, 384)

    # Search in FAISS
    results = store.search(q_emb, top_k=top_k)

    # Filter if document_ids are provided
    if document_ids:
        results = [r for r in results if r[1]["document_id"] in document_ids]

    # Prepare answer
    answer_parts = []
    citations = []

    for score, meta in results:
        snippet = meta["text"]
        answer_parts.append(snippet)

        citations.append({
            "document_id": meta["document_id"],
            "chunk_id": meta["chunk_id"],
            "page_number": meta["page_number"],
            "char_start": meta["char_start"],
            "char_end": meta["char_end"],
            "score": score,
            "snippet": snippet
        })

    final_answer = "\n\n---\n\n".join(answer_parts) if answer_parts else "No relevant content found."

    return {
        "question": question,
        "answer": final_answer,
        "citations": citations
    }



########################################################
# AUDIT ENDPOINT (Risk Detection Engine)
########################################################
@app.post("/audit", tags=["audit"])
async def audit(document_id: str, use_fallback: bool = True):
    """
    Detect risky clauses:
    - Auto-renewal short notice
    - Unlimited liability
    - Broad indemnity
    Returns severity + evidence spans
    """
    AUDIT_COUNT.inc()

    db = SessionLocal()
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        return {"error": "document_id not found"}

    # Load full text
    full_text, _ = parse_pdf(doc.stored_path)

    from app.audit.auditor import audit_document
    findings = audit_document(full_text, use_fallback=use_fallback)

    return {
        "document_id": document_id,
        "total_findings": len(findings),
        "findings": findings
    }



########################################################
# STREAMING SSE ENDPOINT (Placeholder)
########################################################
@app.get("/ask/stream", tags=["rag"])
async def ask_stream(request: Request, question: str, top_k: int = 5):
    """
    Real-time streaming answer:
    1. Load FAISS
    2. Retrieve top chunks
    3. Create context
    4. Stream final answer token-by-token
    """

    # --- 1) Load FAISS index
    store = FaissStore(dim=384)
    try:
        store.load()
    except Exception as e:
        async def error_stream():
            yield f"data: Error: embedding index missing. {str(e)}\n\n"
        return StreamingResponse(error_stream(), media_type="text/event-stream")

    # --- 2) Embed question
    q_emb = embed_texts([question])
    results = store.search(q_emb, top_k=top_k)

    # --- 3) Build RAG context
    rag_context = "\n\n".join([meta["text"] for _, meta in results])
    combined_prompt = f"Context:\n{rag_context}\n\nQuestion: {question}\nAnswer:"

    # --- 4) Return live streaming tokens
    from app.streamer import fake_token_stream

    async def stream():
        yield "event: start\ndata: streaming_started\n\n"
        async for token in fake_token_stream(combined_prompt):
            yield token
        yield "event: end\ndata: completed\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream")
