# backend/app/schemas.py
from pydantic import BaseModel
from typing import List

class Evidence(BaseModel):
    chunk: str
    source: str
    score: float

class AnalyzeResponse(BaseModel):
    summary: str
    risk_flags: List[str]
    confidence: float
    evidences: List[Evidence]
