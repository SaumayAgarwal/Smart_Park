import pytest
import os
from app.rag.ingestion import chunk_markdown_file, ingest_all_documents
from app.rag.retriever import policy_retriever

def test_chunk_markdown_file():
    docs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app", "rag", "documents")
    cancellation_doc = os.path.join(docs_dir, "cancellation_refund_policy.md")
    assert os.path.exists(cancellation_doc)
    
    chunks = chunk_markdown_file(cancellation_doc)
    assert len(chunks) >= 3
    for c in chunks:
        assert c["source"] == "cancellation_refund_policy.md"
        assert c["category"] == "cancellation_refund"
        assert len(c["content"]) > 20
        assert "chunk_id" in c

def test_ingest_all_documents():
    count = ingest_all_documents()
    assert count >= 10

def test_retriever_cancellation_query():
    results = policy_retriever.retrieve("What is the refund if I cancel 3 hours before start?", top_k=3)
    assert len(results) > 0
    top_doc = results[0]
    assert "cancellation_refund_policy.md" in [r["source"] for r in results]
    assert top_doc["score"] >= 0.60
    assert "refund" in top_doc["content"].lower() or "cancel" in top_doc["content"].lower()

def test_retriever_ev_charging_query():
    results = policy_retriever.retrieve("EV charging rules and idle fee", top_k=3)
    assert len(results) > 0
    assert any("parking_policy.md" == r["source"] for r in results)

def test_retriever_empty_query():
    results = policy_retriever.retrieve("")
    assert len(results) == 0

def test_retriever_category_filter():
    results = policy_retriever.retrieve("support ticket response time", top_k=2, category="support")
    for r in results:
        assert r["category"] == "support"
