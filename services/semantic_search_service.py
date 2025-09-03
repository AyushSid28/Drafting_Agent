import logging
import math
import os
from typing import List, Tuple


class SemanticSearchService:
    """
    Lightweight semantic search over short texts.

    - Uses OpenAI embeddings if OPENAI_API_KEY is available
    - Falls back to token Jaccard similarity if embeddings are unavailable
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.api_key = os.getenv("OPENAI_API_KEY")
        self._openai_client = None
        if self.api_key:
            try:
                import openai
                self._openai_client = openai.OpenAI(api_key=self.api_key)
            except Exception as exc:
                self.logger.warning(f"OpenAI embeddings unavailable, falling back to token similarity: {exc}")
                self._openai_client = None

    def _embed_texts_openai(self, texts: List[str]) -> List[List[float]]:
        assert self._openai_client is not None
        # Use small embedding model for cost-efficiency
        model = "text-embedding-3-small"
        response = self._openai_client.embeddings.create(model=model, input=texts)
        return [d.embedding for d in response.data]

    @staticmethod
    def _cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
        dot = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a))
        norm_b = math.sqrt(sum(b * b for b in vec_b))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        return [t for t in text.lower().split() if t]

    @classmethod
    def _jaccard(cls, a: str, b: str) -> float:
        sa = set(cls._tokenize(a))
        sb = set(cls._tokenize(b))
        if not sa or not sb:
            return 0.0
        inter = len(sa & sb)
        union = len(sa | sb)
        return inter / union if union else 0.0

    def search(self, query: str, corpus: List[str], top_k: int = 5) -> List[Tuple[int, float]]:
        """
        Return top_k (index, score) pairs for items in corpus by similarity to query.
        """
        if not corpus:
            return []

        # Try embeddings first
        if self._openai_client is not None:
            try:
                query_vec = self._embed_texts_openai([query])[0]
                corpus_vecs = self._embed_texts_openai(corpus)
                scored = [(idx, self._cosine_similarity(query_vec, vec)) for idx, vec in enumerate(corpus_vecs)]
                scored.sort(key=lambda x: x[1], reverse=True)
                return scored[:top_k]
            except Exception as exc:
                self.logger.warning(f"Embedding search failed, falling back to token similarity: {exc}")

        # Fallback: simple token Jaccard
        scored = [(idx, self._jaccard(query, text)) for idx, text in enumerate(corpus)]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]


