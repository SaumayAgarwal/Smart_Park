# SmartPark AI Operations & Support Agent — Architecture

## 1. System Overview

SmartPark AI is an enterprise-grade agentic operations, RAG knowledge retrieval, and tier-1 customer support orchestrator designed to operate safely inside the SmartPark marketplace.

```
+-------------------------------------------------------------------------+
|                              Client Layer                               |
|              React Frontend (Vite) + AI Floating Chat Widget            |
+------------------------------------+------------------------------------+
                                     | (JWT Authenticated REST)
                                     v
+-------------------------------------------------------------------------+
|                        Node.js / Express Gateway                        |
|   - Verifies JWT Signature & Authenticates Caller Identity              |
|   - Injects Trusted User Context (ID, Role, WalletBalance)              |
|   - Mounts /api/ai/chat security reverse proxy                          |
+------------------------------------+------------------------------------+
                                     | (Forward with User Context & Token)
                                     v
+-------------------------------------------------------------------------+
|                  FastAPI LangGraph AI Agent Orchestrator                |
|                                                                         |
|   LangChain  --> ChatGoogleGenerativeAI (Gemini 3.8 Flash) / ChatOpenAI |
|   LangGraph  --> Deterministic StateGraph Workflow & Edge Routing       |
|                                                                         |
|   +---------------+      +---------------+      +-------------------+   |
|   | load_context  | ---> |  planner_node | ---> |  rag_retriever    |   |
|   +---------------+      +-------+-------+      +---------+---------+   |
|                                  |                        |             |
|                                  v                        v             |
|                          +---------------+        (Loop to Planner)     |
|                          | guardrail_node|                              |
|                          +-------+-------+                              |
|                                  |                                      |
|              +-------------------+-------------------+                  |
|              | (Requires HITL)                       | (Pre-Approved)   |
|              v                                       v                  |
|     +------------------+                   +--------------------+       |
|     |  responder_node  |                   | tool_executor_node |       |
|     | (Ask User Conf.) |                   +---------+----------+       |
|     +------------------+                             |                  |
|                                                      v                  |
|                                            +--------------------+       |
|                                            |result_validator_nd |       |
|                                            +---------+----------+       |
|                                                      |                  |
|                                                      v                  |
|                                              (Loop to Planner)          |
+------------------------------------+------------------------------------+
                                     |
                +--------------------+--------------------+
                |                                         |
                v                                         v
+-------------------------------+       +---------------------------------+
|   ChromaDB Vector Store       |       |  Redis Session & Memory Store   |
|   - 5 Markdown Policy Docs    |       |  - 24-hr Conversation History   |
|   - Semantic Cosine Index     |       |  - Confirmation State Machines  |
+-------------------------------+       +---------------------------------+
```

---

## 2. Core Separation of Responsibilities

* **LangChain**: AI/LLM building blocks (`ChatOpenAI`, structured output schemas `PlannerDecision` and `ResponderOutput`, prompt templates, token embeddings).
* **LangGraph**: Deterministic workflow state machine (`AgentState`, conditional edge routers, max iteration guards, multi-step reasoning cycles).
* **Node.js Express Backend**: The sole authoritative gatekeeper for database mutations, financial balances, Razorpay charges, and Prisma models.

---

## 3. Telemetry & Observability
* **Prometheus Metrics Endpoint**: `GET /metrics` exposes request counters, latency histograms, LLM token usages, tool execution counts, and guardrail blocks.
* **Structured JSON Audit Logger**: Emits end-to-end trace logs for compliance and observability.
