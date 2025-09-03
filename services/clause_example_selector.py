from typing import Dict, Any, List
from services.semantic_search_service import SemanticSearchService
from services.openai_service import OpenAIService


class ClauseExampleSelector:
    """
    Selects few-shot example clauses from the clause library using multiple strategies:
    - Semantic similarity against the current clause intent
    - Keyword overlap fallback
    """

    def __init__(self):
        self.search = SemanticSearchService()

    @staticmethod
    def _keyword_score(text: str, keywords: List[str]) -> int:
        text_l = text.lower()
        return sum(1 for kw in keywords if kw.lower() in text_l)

    def select_examples(
        self,
        clause_library: Dict[str, List[Dict[str, Any]]],
        article_key: str,
        intent_text: str,
        max_examples: int = 3,
        use_llm_rerank: bool = True
    ) -> List[Dict[str, Any]]:
        if not clause_library or article_key not in clause_library:
            return []

        clauses = clause_library[article_key]
        corpus = [c.get("full_text", "") for c in clauses]
        # Semantic search
        ranked = self.search.search(intent_text, corpus, top_k=max_examples * 2)
        top_indices = [i for i, _ in ranked]
        picked = [clauses[i] for i in top_indices if i < len(clauses)]

        # If not enough, add keyword-based
        if len(picked) < max_examples:
            # Build a simple keyword list from intent_text
            keywords = [w for w in intent_text.split() if len(w) > 3]
            scored = [
                (idx, self._keyword_score(c.get("full_text", ""), keywords))
                for idx, c in enumerate(clauses)
            ]
            scored.sort(key=lambda x: x[1], reverse=True)
            for idx, _ in scored:
                if clauses[idx] not in picked:
                    picked.append(clauses[idx])
                if len(picked) >= max_examples:
                    break

        # Optional: LLM re-rank to choose the best-fitting examples
        if use_llm_rerank and picked:
            try:
                llm = OpenAIService()
                if llm.is_api_available():
                    list_block = "\n\n".join([
                        f"[{i}] {c.get('category', '')} :: {c.get('full_text','')[:800]}" for i, c in enumerate(picked)
                    ])
                    prompt = (
                        "You are assisting in selecting few-shot examples for a clause drafting task. "
                        "Given the drafting intent and candidate clauses, choose the TOP N candidates that best match the intent.\n\n"
                        f"INTENT: {intent_text}\n\nCANDIDATES:\n{list_block}\n\n"
                        f"Return ONLY a JSON array of the best {max_examples} indices (0-based) from the candidates list."
                    )
                    raw = llm.generate_completion(prompt, temperature=0.0, max_tokens=200)
                    import json
                    indices = json.loads(raw)
                    # Defensive checks
                    indices = [i for i in indices if isinstance(i, int) and 0 <= i < len(picked)]
                    if indices:
                        picked = [picked[i] for i in indices][:max_examples]
            except Exception:
                # Ignore LLM rerank errors
                pass

        return picked[:max_examples]


