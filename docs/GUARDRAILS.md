# SmartPark Deterministic Guardrails & Human-in-the-Loop Architecture

## 1. Multi-Layer Guardrail Pipeline

```
User Input
    │
    ▼
1. ToolInputValidator (Sanitization, Injection Redaction, Integer IDs)
    │
    ▼
2. AuthorizationGuard (Pre-flight RBAC & Cross-User Isolation)
    │
    ▼
3. RiskEngine (Deterministic Risk Classification: LOW / MEDIUM / HIGH)
    │
    ▼
4. ConfirmationStateMachine (HITL Pause & Resume Gate, 300s TTL, Idempotency)
    │
    ▼
5. Tool Execution (Node.js Backend REST API with JWT & Idempotency Key)
    │
    ▼
6. ResultValidator (State Transition Verification: e.g. status === "CANCELLED")
    │
    ▼
User Response
```

---

## 2. Confirmation State Machine
* **States**: `NONE` → `PENDING_CONFIRMATION` → `CONFIRMED` → `EXECUTING` → `COMPLETED` / `FAILED` / `EXPIRED`.
* **Parameter Integrity**: Computes SHA-256 hash of `userId:action:resourceId:params` to prevent prompt tampering between confirmation request and execution.
* **Idempotency Key**: Auto-generates unique `idem_action_resourceId_timestamp` headers to prevent duplicate financial charges or double cancellations.
