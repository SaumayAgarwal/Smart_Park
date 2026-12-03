import logging
from typing import List, Dict, Any, Optional
from app.config import settings
from app.rag.ingestion import (
    get_chroma_client,
    get_embedding_function,
    get_or_reset_collection,
    ingest_all_documents,
    COLLECTION_NAME,
)

logger = logging.getLogger("smartpark-rag-retriever")

class PolicyRetriever:
    """
    Semantic Policy Retriever querying ChromaDB with score normalization and threshold filtering.
    """
    def __init__(self):
        self.client = get_chroma_client()
        self.emb_fn = get_embedding_function()
        self._ensure_collection()

    def _ensure_collection(self):
        try:
            ingest_all_documents()
            self.collection = get_or_reset_collection(self.client)
        except Exception as e:
            logger.error(f"Error initializing Chroma collection: {str(e)}")
            ingest_all_documents()
            self.collection = get_or_reset_collection(self.client)

    def retrieve(
        self,
        query: str,
        top_k: int = 3,
        min_score: Optional[float] = None,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieves top_k most relevant policy chunks matching the query.
        Normalizes distance into similarity score and filters below min_score threshold.
        """
        if not query or not query.strip():
            return []

        threshold = min_score if min_score is not None else settings.RAG_MIN_SCORE
        where_filter = {"category": category} if category else None

        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                where=where_filter,
                include=["documents", "metadatas", "distances"]
            )
        except Exception as e:
            logger.error(f"Chroma query failed: {str(e)}")
            return []

        if not results or not results.get("documents") or not results["documents"][0]:
            return []

        docs_list = results["documents"][0]
        metas_list = results["metadatas"][0] if results.get("metadatas") else [{}] * len(docs_list)
        dists_list = results["distances"][0] if results.get("distances") else [0.0] * len(docs_list)

        retrieved = []
        for doc, meta, dist in zip(docs_list, metas_list, dists_list):
            # Cosine similarity for cosine distance in range [0, 2]: similarity = 1 - (dist / 2)
            similarity = max(0.0, min(1.0, 1.0 - (float(dist) / 2.0))) if dist is not None else 1.0
            
            if dist is not None and dist > 1.0:
                similarity = 1.0 / (1.0 + float(dist))

            if similarity >= threshold or threshold <= 0.0:
                retrieved.append({
                    "content": doc,
                    "source": meta.get("source", "smartpark_policy.md"),
                    "category": meta.get("category", "general"),
                    "topic": meta.get("topic", "Policy"),
                    "score": round(similarity, 4),
                })

        return retrieved

# Singleton instance
policy_retriever = PolicyRetriever()
