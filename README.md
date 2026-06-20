# Audit Intelligence Assistant (Demo)

## Overview
Ingest audit PDFs and produce executive summaries, risk flags, and evidence citations using a RAG + generative model approach. Backend: FastAPI. Frontend: React (Vite).

## Quick start (local)

### Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
# Optionally set OPENAI_API_KEY for real model
export OPENAI_API_KEY="sk-..."
uvicorn app.main:app --reload --port 8000
