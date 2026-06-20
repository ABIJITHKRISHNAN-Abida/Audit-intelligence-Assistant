# backend/app/embeddings_store.py
from typing import List, Tuple
import numpy as np

# Try to import chromadb; if not available, use a simple in-memory store (and optional faiss)
try:
    import chromadb
    from chromadb.config import Settings
    _HAS_CHROMA = True
except Exception:
    _HAS_CHROMA = False

try:
    import faiss
    _HAS_FAISS = True
except Exception:
    _HAS_FAISS = False

class InMemoryStore:
    def __init__(self, dim=1536):
        self.dim = dim
        self.texts: List[str] = []
        self.vectors = None  # numpy array

    def add(self, texts: List[str], vectors: List[List[float]]):
        self.texts.extend(texts)
        vecs = np.array(vectors).astype('float32')
        if self.vectors is None:
            self.vectors = vecs
        else:
            self.vectors = np.vstack([self.vectors, vecs])

    def query(self, vector: List[float], top_k: int = 3) -> List[Tuple[str, float]]:
        if self.vectors is None or len(self.texts) == 0:
            return []
        vec = np.array([vector]).astype('float32')
        # cosine similarity
        from numpy.linalg import norm
        scores = (self.vectors @ vec.T).flatten()
        norms = (norm(self.vectors, axis=1) * norm(vec))
        with np.errstate(divide='ignore', invalid='ignore'):
            cos = np.nan_to_num(scores / norms)
        top_idx = np.argsort(-cos)[:top_k]
        return [(self.texts[i], float(cos[i])) for i in top_idx]

class ChromaStore:
    def __init__(self, persist_directory: str = ".chromadb", collection_name: str = "audit_chunks"):
        import chromadb
        from chromadb.config import Settings
        self.client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=persist_directory))
        # create or get collection
        self.collection = self.client.get_or_create_collection(collection_name)

    def add(self, texts: List[str], vectors: List[List[float]]):
        ids = [f"chunk_{i}" for i in range(len(texts))]
        metadatas = [{"source": f"chunk_{i}"} for i in range(len(texts))]
        self.collection.add(documents=texts, embeddings=vectors, ids=ids, metadatas=metadatas)

    def query(self, vector: List[float], top_k: int = 3) -> List[Tuple[str, float]]:
        res = self.collection.query(query_embeddings=[vector], n_results=top_k, include=["documents","metadatas","distances"])
        docs = res.get("documents", [[]])[0]
        metadatas = res.get("metadatas", [[]])[0]
        dists = res.get("distances", [[]])[0]
        results = []
        for i in range(len(docs)):
            src = metadatas[i].get("source", "") if isinstance(metadatas[i], dict) else ""
            results.append((docs[i], float(dists[i])))
        return results

# choose store implementation at import time
if _HAS_CHROMA:
    DefaultStore = ChromaStore
else:
    DefaultStore = InMemoryStore
