import json
import logging
import math
import os
import re
from typing import Any, Dict, List, Tuple
import httpx

logger = logging.getLogger(__name__)

# File path to persist indexed documents
DATA_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_FILE = os.path.join(DATA_DIR, "data", "vector_db_store.json")

def tokenize(text: str) -> List[str]:
    return re.findall(r"\w+", text.lower())

class LocalTFIDF:
    def __init__(self) -> None:
        self.vocab: Dict[str, int] = {}
        self.idf: Dict[str, float] = {}
        self.doc_vectors: List[List[float]] = []

    def fit_transform(self, documents: List[str]) -> None:
        if not documents:
            return
        doc_tokens = [tokenize(doc) for doc in documents]
        all_tokens = set(t for tokens in doc_tokens for t in tokens)
        self.vocab = {t: idx for idx, t in enumerate(all_tokens)}
        
        # Doc Frequency
        df = {t: 0 for t in self.vocab}
        for tokens in doc_tokens:
            for t in set(tokens):
                if t in df:
                    df[t] += 1
                    
        # IDF calculation
        N = len(documents)
        self.idf = {t: math.log(1 + (N / (1 + df[t]))) for t in self.vocab}
        
        # Calculate TF-IDF vectors
        self.doc_vectors = [self._vectorize(tokens) for tokens in doc_tokens]

    def _vectorize(self, tokens: List[str]) -> List[float]:
        if not self.vocab:
            return []
        tf: Dict[str, int] = {}
        for t in tokens:
            tf[t] = tf.get(t, 0) + 1
        
        vector = [0.0] * len(self.vocab)
        for t, count in tf.items():
            if t in self.vocab:
                vector[self.vocab[t]] = count * self.idf[t]
        return vector

    def calculate_similarity(self, query_text: str) -> List[float]:
        if not self.doc_vectors:
            return []
        q_tokens = tokenize(query_text)
        q_vector = self._vectorize(q_tokens)
        
        similarities = []
        for doc_vector in self.doc_vectors:
            sim = self._cosine_sim(q_vector, doc_vector)
            similarities.append(sim)
        return similarities

    def _cosine_sim(self, v1: List[float], v2: List[float]) -> float:
        dot = sum(a * b for a, b in zip(v1, v2))
        norm1 = math.sqrt(sum(a * a for a in v1))
        norm2 = math.sqrt(sum(b * b for b in v2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)

class VectorDB:
    def __init__(self) -> None:
        self.documents: List[Dict[str, Any]] = []
        self.embeddings: List[List[float]] = []
        self.tfidf = LocalTFIDF()
        self.hf_model = "sentence-transformers/all-MiniLM-L6-v2"
        self.hf_url = f"https://api-inference.huggingface.co/pipeline/feature-extraction/{self.hf_model}"

    def _get_hf_embedding(self, text: str) -> List[float]:
        """
        Queries Hugging Face Inference API for dense vector representations.
        """
        try:
            logger.info(f"Extracting HuggingFace embeddings for: {text[:30]}...")
            resp = httpx.post(self.hf_url, json={"inputs": text}, timeout=5.0)
            resp.raise_for_status()
            vector = resp.json()
            if isinstance(vector, list) and len(vector) > 0:
                # If returns list of list (sometimes returns nested based on pipeline config)
                if isinstance(vector[0], list):
                    vector = vector[0]
                return [float(x) for x in vector]
            raise ValueError("Invalid vector response format.")
        except Exception as e:
            logger.warning(f"Failed to fetch HF embedding: {e}. Falling back to TF-IDF.")
            raise

    def add_documents(self, docs: List[Dict[str, Any]]) -> None:
        """
        Adds and indexes new document metadata and content.
        """
        for doc in docs:
            # We index description + name
            content = f"{doc.get('kpi_name', '')} {doc.get('description', '')}"
            doc["_content"] = content
            self.documents.append(doc)
            
            # Attempt dense embedding, fallback to None
            try:
                emb = self._get_hf_embedding(content)
                self.embeddings.append(emb)
            except Exception:
                self.embeddings.append([])

        # Recalculate local TF-IDF index
        contents = [d["_content"] for d in self.documents]
        self.tfidf.fit_transform(contents)
        self.save()

    def query(self, query_text: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Retrieves top_k most similar documents based on cosine similarity.
        """
        if not self.documents:
            return []

        # Attempt Dense Embedding cosine similarity first
        try:
            q_emb = self._get_hf_embedding(query_text)
            scores = []
            for idx, emb in enumerate(self.embeddings):
                if emb and len(emb) == len(q_emb):
                    scores.append(self._dense_cosine_sim(q_emb, emb))
                else:
                    # Fallback to TF-IDF score for this doc if dense is missing
                    scores.append(-1.0)
            
            # If some dense embeddings are missing, fallback completely to TF-IDF
            if any(score == -1.0 for score in scores):
                raise ValueError("Missing dense vectors. Triggering local TF-IDF fallback.")
                
        except Exception:
            logger.info("Using local TF-IDF fallback similarity calculation.")
            scores = self.tfidf.calculate_similarity(query_text)

        # Zip documents with scores and rank
        scored_docs = list(zip(self.documents, scores))
        scored_docs.sort(key=lambda x: x[1], reverse=True)
        
        results = []
        for doc, score in scored_docs[:top_k]:
            doc_copy = doc.copy()
            doc_copy["similarity_score"] = float(score)
            results.append(doc_copy)
        return results

    def _dense_cosine_sim(self, v1: List[float], v2: List[float]) -> float:
        dot = sum(a * b for a, b in zip(v1, v2))
        norm1 = math.sqrt(sum(a * a for a in v1))
        norm2 = math.sqrt(sum(b * b for b in v2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)

    def save(self) -> None:
        """
        Persists index and document structures.
        """
        os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
        data = {
            "documents": self.documents,
            "embeddings": self.embeddings,
            "vocab": self.tfidf.vocab,
            "idf": self.tfidf.idf,
            "doc_vectors": self.tfidf.doc_vectors
        }
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load(self) -> None:
        """
        Loads persisted index files.
        """
        if not os.path.exists(DB_FILE):
            logger.info("Vector DB store file not found. Starting with empty database.")
            return
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.documents = data.get("documents", [])
            self.embeddings = data.get("embeddings", [])
            self.tfidf.vocab = data.get("vocab", {})
            self.tfidf.idf = data.get("idf", {})
            self.tfidf.doc_vectors = data.get("doc_vectors", [])
        except Exception as e:
            logger.error(f"Failed to load Vector DB: {e}")

# Global instance
vector_db = VectorDB()
vector_db.load()
