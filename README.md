# 📄 Contract Intelligence API  
AI Developer Assignment – Debt Collection – Contract Analysis  

A production-ish API that ingests PDFs, extracts structured contract fields, performs RAG-based question answering, streams responses, and detects risky clauses.  
Runs locally using **FastAPI + SQLite + FAISS**.

---

# 🚀 Features

| Capability | Description |
|------------|-------------|
| **/ingest** | Upload 1..n PDFs → extract text → chunk → store in SQLite |
| **/extract** | Extract structured fields (parties, dates, term, governing law...) via regex + LLM fallback |
| **/ask** | RAG QA using SentenceTransformer + FAISS index (embeddings stored in `data/`) |
| **/ask/stream** | SSE token streaming answer |
| **/audit** | Risky clause detection (auto-renewal <30 days, unlimited liability, broad indemnity) |
| **Admin** | `/healthz`, `/metrics`, `/docs` |
| **Local Dev** | SQLite only, no external DB required |
| **Final Packaging** | Optional Dockerfile + docker-compose |

---

# 📁 Project Structure

