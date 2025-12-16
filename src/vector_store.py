# src/vector_store.py
import numpy as np
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
import hashlib

@dataclass
class MemoryRecord:
    id: str
    content: str
    metadata: Dict[str, Any]
    embedding: Optional[np.ndarray] = None
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

class SimpleVectorStore:
    """Lightweight vector store with fixed-size hashing-based embeddings"""

    def __init__(self, embedding_dim: int = 256):
        self.memories: List[MemoryRecord] = []
        self.embeddings: List[np.ndarray] = []
        self.embedding_dim = embedding_dim

    def add_memory(self, content: str, metadata: Dict[str, Any], embedding: Optional[np.ndarray] = None):
        """Add a memory record to the store"""
        memory_id = hashlib.md5(f"{content}{datetime.now()}".encode()).hexdigest()

        if embedding is None:
            embedding = self._simple_embedding(content)
        else:
            # ensure provided embedding has correct shape
            arr = np.asarray(embedding)
            if arr.shape != (self.embedding_dim,):
                # try to re-hash content instead
                embedding = self._simple_embedding(content)

        record = MemoryRecord(
            id=memory_id,
            content=content,
            metadata=metadata,
            embedding=embedding,
            timestamp=datetime.now()
        )

        self.memories.append(record)
        self.embeddings.append(embedding)
        return memory_id

    def search(self, query: str, top_k: int = 5, by_topic: Optional[str] = None):
        """Search memories by similarity or topic"""
        query_embedding = self._simple_embedding(query)
        similarities = []

        for idx, memory in enumerate(self.memories):
            # Filter by topic if specified
            if by_topic and memory.metadata.get('topic') != by_topic:
                continue

            if memory.embedding is None:
                continue

            # Defensive shape check
            if memory.embedding.shape != query_embedding.shape:
                continue

            similarity = self._cosine_similarity(query_embedding, memory.embedding)
            similarities.append((similarity, memory))

        similarities.sort(key=lambda x: x[0], reverse=True)
        return [mem for _, mem in similarities[:top_k]]

    def search_by_keyword(self, keyword: str):
        """Search memories by keyword"""
        results = []
        keyword_l = keyword.lower()
        for memory in self.memories:
            if keyword_l in memory.content.lower():
                results.append(memory)
            elif keyword_l in str(memory.metadata.get('topic', '')).lower():
                results.append(memory)
        return results

    def _simple_embedding(self, text: str) -> np.ndarray:
        """Create a fixed-size embedding using token hashing (deterministic)"""
        vec = np.zeros(self.embedding_dim, dtype=float)
        for token in text.lower().split():
            idx = int(hashlib.md5(token.encode()).hexdigest(), 16) % self.embedding_dim
            vec[idx] += 1.0
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec /= norm
        return vec

    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors"""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot_product / (norm1 * norm2)
