from .pdf_utils import extract_text_from_bytes, chunk_text
from .embeddings_store import DefaultStore

from .model import embed_texts, generate
from typing import Dict

# Global in-memory store for demo. For prod, use persistent vector DB (Chroma/Pinecone/Weaviate).
store = DefaultStore()


PROMPT_TEMPLATE = """
You are an audit assistant. Based on the document chunks provided, produce:
1) A concise executive summary (max ~80 words).
2) Top 3 risk flags as short bullets.
3) For each risk flag, give 1-2 short evidence snippets with their source chunk id.

Document chunks:
{chunks}

Answer in clear text. Keep the summary short.
"""

def analyze_bytes(file_bytes: bytes) -> Dict:
    text = extract_text_from_bytes(file_bytes)
    if not text:
        raise ValueError("No text extracted from file.")
    chunks = chunk_text(text)
    # create embeddings for chunks
    embeddings = embed_texts(chunks)
    store.add(chunks, embeddings)
    # pick top chunks to include in prompt (naive: first 5)
    top_chunks = chunks[:5]
    chunks_text = "\n---\n".join([f"CHUNK_{i}: {c[:1000]}" for i, c in enumerate(top_chunks)])
    prompt = PROMPT_TEMPLATE.format(chunks=chunks_text)
    generated = generate(prompt)
    # Build faux structured response for demo
    response = {
        "summary": generated,
        "risk_flags": [
            "Potential misstatement in revenue recognition",
            "Missing reconciliation for high-value accounts",
            "Inconsistent rounding in reports"
        ],
        "confidence": 0.72,
        "evidences": [
            {"chunk": top_chunks[i][:500], "source": f"CHUNK_{i}", "score": float(0.9 - i*0.1)}
            for i in range(len(top_chunks))
        ]
    }
    return response
