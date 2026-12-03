import os
import glob
import logging
import hashlib
from typing import List, Dict, Any, Optional
import numpy as np
import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb import Documents, EmbeddingFunction, Embeddings
from app.config import settings

logger = logging.getLogger("smartpark-rag-ingestion")

COLLECTION_NAME = "smartpark_policies"

class FastPolicyEmbeddingFunction(EmbeddingFunction):
    """
    Lightweight deterministic semantic embedding function for fast, offline, and reliable RAG vector search.
    Generates normalized 384-dimensional vector embeddings with domain keyword sensitivity.
    """
    def __init__(self):
        self.vocab = [
            "booking", "cancel", "cancellation", "refund", "wallet", "penalty", "hour", "start",
            "time", "payment", "razorpay", "qr", "gate", "checkin", "checkout", "active", "completed",
            "parking", "spot", "space", "owner", "driver", "ev", "charging", "idle", "fee", "vehicle",
            "support", "ticket", "dispute", "escalation", "urgent", "high", "medium", "low", "lockout",
            "commission", "payout", "rules", "policy", "terms", "condition", "reconciliation",
            "overstay", "late", "departure", "extension", "extend", "slot", "grace", "minute",
            "overnight", "towing", "damage", "minimum", "maximum", "duration", "hourly", "rate",
            "upi", "card", "bank", "withdraw", "sla", "human", "double", "charge", "speed", "valuables"
        ]
        self.stem_map = {
            "bookings": "booking",
            "booked": "booking",
            "overstaying": "overstay",
            "overstayed": "overstay",
            "overstays": "overstay",
            "departures": "departure",
            "departing": "departure",
            "extensions": "extension",
            "extended": "extend",
            "extending": "extend",
            "slots": "slot",
            "spots": "spot",
            "spaces": "space",
            "penalties": "penalty",
            "fees": "fee",
            "hours": "hour",
            "minutes": "minute",
            "refunds": "refund",
            "refunded": "refund",
            "cancelled": "cancel",
            "cancelling": "cancel",
            "cancellations": "cancellation",
            "payments": "payment",
            "charges": "charge",
            "charged": "charge",
            "rules": "rules",
            "policies": "policy",
            "tickets": "ticket",
            "cards": "card",
            "drivers": "driver",
            "owners": "owner",
            "vehicles": "vehicle",
            "damaged": "damage",
            "exceeded": "overstay",
            "exceeding": "overstay",
        }
        self.dim = 384

    def name(self) -> str:
        return "fast_policy_embedding"

    def __call__(self, input: Documents) -> Embeddings:
        embeddings = []
        for text in input:
            vec = np.zeros(self.dim, dtype=np.float32)
            words = text.lower().replace("#", " ").replace("*", " ").replace("-", " ").split()
            seen_vocab = set()
            for w in words:
                clean_w = w.strip(".,;:?!'\"()[]{}")
                norm_w = self.stem_map.get(clean_w, clean_w)
                if norm_w in self.vocab and norm_w not in seen_vocab:
                    seen_vocab.add(norm_w)
                    idx = (self.vocab.index(norm_w) * 7) % self.dim
                    vec[idx] += 3.5
                h = int(hashlib.md5(norm_w.encode()).hexdigest(), 16)
                for k in range(4):
                    pos = (h + k * 97) % self.dim
                    sign = 1.0 if ((h >> k) & 1) else -1.0
                    vec[pos] += sign * 0.5
            norm = np.linalg.norm(vec)
            if norm > 0:
                vec = vec / norm
            embeddings.append(vec.tolist())
        return embeddings

_EMBEDDING_FN = FastPolicyEmbeddingFunction()

def get_embedding_function() -> EmbeddingFunction:
    return _EMBEDDING_FN

def get_chroma_client() -> chromadb.ClientAPI:
    """Initializes and returns persistent ChromaDB client."""
    os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
    return chromadb.PersistentClient(
        path=settings.CHROMA_PERSIST_DIR,
        settings=ChromaSettings(anonymized_telemetry=False)
    )

def get_or_reset_collection(client: chromadb.ClientAPI) -> Any:
    """Safely retrieves or recreates the policy collection."""
    emb_fn = get_embedding_function()
    try:
        return client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=emb_fn,
            metadata={"hnsw:space": "cosine"}
        )
    except Exception:
        try:
            client.delete_collection(name=COLLECTION_NAME)
        except Exception:
            pass
        return client.create_collection(
            name=COLLECTION_NAME,
            embedding_function=emb_fn,
            metadata={"hnsw:space": "cosine"}
        )

def chunk_markdown_file(file_path: str, chunk_size: int = 500, overlap: int = 100) -> List[Dict[str, Any]]:
    """
    Parses and chunks markdown documents by sections and sliding window.
    Attaches source, category, and section title metadata.
    """
    filename = os.path.basename(file_path)
    category = filename.replace("_policy.md", "").replace(".md", "")
    
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    sections = text.split("\n## ")
    chunks = []
    
    for i, section in enumerate(sections):
        if not section.strip():
            continue
            
        header = f"Section {i}"
        content = section.strip()
        if i > 0:
            lines = section.split("\n", 1)
            header = lines[0].strip()
            content = lines[1].strip() if len(lines) > 1 else header

        if i == 0 and len(content) < 80:
            continue

        if len(content) <= chunk_size:
            chunks.append({
                "content": f"## {header}\n{content}",
                "source": filename,
                "category": category,
                "topic": header,
                "chunk_id": f"{filename}_{i}_0",
            })
        else:
            step = chunk_size - overlap
            for start_idx in range(0, len(content), step):
                chunk_slice = content[start_idx:start_idx + chunk_size]
                if len(chunk_slice.strip()) < 30:
                    continue
                chunks.append({
                    "content": f"## {header} (Part {start_idx // step + 1})\n{chunk_slice}",
                    "source": filename,
                    "category": category,
                    "topic": header,
                    "chunk_id": f"{filename}_{i}_{start_idx // step}",
                })

    return chunks

def ingest_all_documents(docs_dir: Optional[str] = None) -> int:
    """
    Loads all markdown policy documents, generates chunks, and populates ChromaDB vector store.
    """
    if not docs_dir:
        docs_dir = os.path.join(os.path.dirname(__file__), "documents")

    md_files = glob.glob(os.path.join(docs_dir, "*.md"))
    if not md_files:
        logger.warning(f"No markdown documents found in {docs_dir}")
        return 0

    client = get_chroma_client()
    collection = get_or_reset_collection(client)

    all_chunks = []
    for fpath in md_files:
        chunks = chunk_markdown_file(fpath)
        all_chunks.extend(chunks)

    if not all_chunks:
        return 0

    ids = [c["chunk_id"] for c in all_chunks]
    documents = [c["content"] for c in all_chunks]
    metadatas = [
        {
            "source": c["source"],
            "category": c["category"],
            "topic": c["topic"]
        }
        for c in all_chunks
    ]

    try:
        existing_ids = collection.get(include=[])["ids"]
        stale_ids = [cid for cid in existing_ids if cid not in set(ids)]
        if stale_ids:
            collection.delete(ids=stale_ids)
    except Exception:
        pass

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )

    logger.info(f"Successfully indexed {len(all_chunks)} chunks across {len(md_files)} documents into ChromaDB.")
    return len(all_chunks)

if __name__ == "__main__":
    count = ingest_all_documents()
    print(f"Ingested {count} chunks into ChromaDB knowledge base.")
