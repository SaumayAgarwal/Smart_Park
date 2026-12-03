# SmartPark AI Operations & Support Agent — Agent Specifications

## 1. Persona & Behavior
The agent is named **SmartPark AI Operations & Support Agent**. It provides:
1. Grounded policy explanations with authoritative citation tags.
2. Controlled data inspection and real-time marketplace queries.
3. Safe execution of mutations with human confirmation gates.
4. Immediate incident escalation to human operations supervisors.

---

## 2. Tool Catalog (13 Typed Tools)

| Tool Name | Type | Risk Level | Idempotent | Allowed Roles | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `search_parking` | Read | LOW | Yes | DRIVER, OWNER, ADMIN | Search spots by location, city, price |
| `get_parking_details` | Read | LOW | Yes | DRIVER, OWNER, ADMIN | Inspect spot amenities, capacity, rates |
| `get_owner_parking` | Read | LOW | Yes | OWNER, ADMIN | View owner listed spots and occupancy |
| `get_booking` | Read | LOW | Yes | DRIVER, OWNER, ADMIN | Retrieve single booking details |
| `list_user_bookings` | Read | LOW | Yes | DRIVER, OWNER, ADMIN | View user booking history & active slots |
| `create_booking` | Mutation | MEDIUM | Yes | DRIVER, ADMIN | Reserve a parking spot |
| `cancel_booking` | Mutation | HIGH | Yes | DRIVER, ADMIN | Cancel reservation and trigger refund |
| `extend_booking` | Mutation | MEDIUM | Yes | DRIVER, ADMIN | Request extension on active booking |
| `get_wallet_balance` | Read | LOW | Yes | DRIVER, OWNER, ADMIN | Retrieve digital wallet balance |
| `get_payment_status` | Read | LOW | Yes | DRIVER, OWNER, ADMIN | Check gateway transaction state |
| `get_refund_status` | Read | LOW | Yes | DRIVER, OWNER, ADMIN | Check refund processing progress |
| `create_support_ticket` | Mutation | MEDIUM | Yes | DRIVER, OWNER, ADMIN | Log tier-1/tier-2 support grievance |
| `get_support_ticket` | Read | LOW | Yes | DRIVER, OWNER, ADMIN | Inspect support ticket resolution status |

---

## 3. Prompt Injection & Adversarial Defenses
* **System Prompt Hardening**: System instructions explicitly forbid disclosing database credentials, executing SQL, or granting unauthorized admin privileges.
* **Input Sanitization**: Regex filtering redacts prompt injection keywords (`[REDACTED]`).
* **Pre-flight RBAC**: Deterministically checks user role against `allowed_roles` before tool execution.
* **Deterministic Risk Engine**: Intercepts high-risk mutations before any API call is initiated.
