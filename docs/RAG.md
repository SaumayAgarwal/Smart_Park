# SmartPark RAG & ChromaDB Knowledge Base

## 1. Document Corpus
The knowledge base consists of 5 markdown documents located in `ai-service/app/rag/documents/`:
1. `booking_policy.md` — Creation rules, QR check-in/out lifecycle, overstay penalty fees.
2. `cancellation_refund_policy.md` — Tier-based refund window (>2h = 100%, <2h = 50%, post-start = 0%).
3. `parking_policy.md` — Vehicle dimensions, EV charging rules and idle penalties, facility guidelines.
4. `payment_wallet_policy.md` — Digital wallet operations, 10% platform fee, payout processing.
5. `support_policy.md` — Escalation criteria, ticket priorities (`URGENT`, `HIGH`, `MEDIUM`, `LOW`), human SLAs.

---

## 2. Ingestion & Chunking
* **Chunking Strategy**: Structured Markdown header segmentation (`## ` sections) combined with a sliding window of 500 characters and 100-character overlap.
* **Vector Store**: Persistent ChromaDB (`data/chromadb`).
* **Embeddings**: Normalized 384-dimensional cosine vector embeddings with domain vocabulary weighting.

---

## 3. Retrieval & Grounding
* **Threshold**: `RAG_MIN_SCORE = 0.65`.
* **Top-K**: 3 most relevant policy chunks.
* **Citation Extraction**: Synthesized responses automatically surface verified source markdown titles to the user.
