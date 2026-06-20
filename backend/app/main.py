# backend/app/main.py
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from starlette.concurrency import run_in_threadpool
from .pipeline import analyze_bytes

app = FastAPI(title="Audit Intelligence Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/analyze")
async def analyze(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    documents = []

    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {file.filename}"
            )

        data = await file.read()

        # Run AI pipeline per document
        analysis = await run_in_threadpool(analyze_bytes, data)

        documents.append({
            "filename": file.filename,
            "analysis": analysis
        })

    return {
        "mode": "per_document",
        "documents": documents
    }
