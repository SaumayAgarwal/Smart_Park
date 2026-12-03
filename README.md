# 🚗 SmartPark — Smart Urban Parking & AI Operations Platform

<div align="center">

![SmartPark Banner](https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=1200&q=80)

**A full-stack, enterprise-grade AI-enabled parking marketplace & operations platform**  
built with FastAPI · LangChain · LangGraph · ChromaDB · Node.js · Express · Prisma · React 19 · MySQL · Redis · Apache Kafka · Prometheus · Docker

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2.40-blue?style=flat-square)](https://langchain-ai.github.io/langgraph/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-0.5.15-orange?style=flat-square)](https://www.trychroma.com/)
[![Node.js](https://img.shields.io/badge/Node.js-20.x-green?style=flat-square&logo=nodedotjs)](https://nodejs.org/)
[![Express](https://img.shields.io/badge/Express-4.x-black?style=flat-square&logo=express)](https://expressjs.com/)
[![Prisma](https://img.shields.io/badge/Prisma-5.x-blue?style=flat-square&logo=prisma)](https://www.prisma.io/)
[![React](https://img.shields.io/badge/React-19-blue?style=flat-square&logo=react)](https://react.dev/)
[![Apache Kafka](https://img.shields.io/badge/Apache%20Kafka-KRaft-black?style=flat-square&logo=apachekafka)](https://kafka.apache.org/)
[![Redis](https://img.shields.io/badge/Redis-7.2-red?style=flat-square&logo=redis)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker)](https://www.docker.com/)

</div>

---

## 📖 Overview

**SmartPark** connects **space owners** who want to monetise unused parking spots with **drivers** looking for hassle-free urban parking, powered by an autonomous, safety-critical **AI Operations & Support Agent**. The platform handles everything end-to-end — spot discovery, real-time availability, concurrency-safe booking, Razorpay & wallet split payments, QR check-in/out, event-driven notifications (Socket.IO, SMS, Emails), and an intelligent AI assistant capable of answering policy questions with ChromaDB RAG, executing controlled API operations, and enforcing deterministic human confirmation guardrails.

---

## 🤖 SmartPark AI Operations & Support Agent

SmartPark features a production-ready, interview-grade AI agent orchestrating operations:
* **LangChain + LangGraph Architecture**: LangChain handles LLM abstraction (Groq `openai/gpt-oss-120b` with automatic `openai/gpt-oss-20b` fallback via `ChatOpenAI`, plus optional Gemini/OpenAI providers, structured output schemas, and prompts) while LangGraph orchestrates the deterministic multi-step state graph workflow.
* **13 Typed SmartPark Tools**: Controlled read and mutation tools for parking search, spot details, owner management, booking creation/cancellation/extension, wallet checks, payment status, and support tickets.
* **Deterministic Guardrail Pipeline**:
  - **ToolInputValidator**: Prompt injection sanitization and schema parameter verification.
  - **AuthorizationGuard**: Pre-flight RBAC and cross-user data isolation.
  - **RiskEngine**: Automatic classification into `LOW`, `MEDIUM`, and `HIGH` risk tiers.
  - **ConfirmationStateMachine**: Human-in-the-Loop pause and resume gate (300s TTL, SHA-256 request hash, idempotency keys).
  - **ResultValidator**: Post-execution state verification before formulating verified responses.
* **Grounded RAG Knowledge Base**: 5 comprehensive policy documents indexed in ChromaDB vector store with normalized similarity scoring and citation tags.
* **35-Case Evaluation Suite**: Rigorous automated benchmark evaluating Intent Accuracy, Tool Selection, 100% Security Rejection, Confirmation Triggers, and Escalation.
* **Observability & Telemetry**: Prometheus metrics (`/metrics`) and structured JSON audit logging for full operational compliance.

---

## ✨ Key Features

### 🔐 Authentication & Verification
- **Stateless JWT Auth**: Token-based authentication with role guards (`DRIVER`, `OWNER`, `ADMIN`).
- **OTP Account Verification**: 6-digit verification code sent via Nodemailer (Gmail SMTP) & SMS.
- **Bcrypt Password Security**: Hashed credentials stored safely in MySQL.

### 🅿️ Parking Spot Management (Owner)
- **Spot Management**: Add, edit, or toggle spot availability with amenities (Covered, Security, EV Charging).
- **Interactive Geocoding**: Set precise coordinates with OpenStreetMap & Nominatim search autocomplete.
- **Real-Time Booking Feed**: Live Socket.IO alerts when a driver books your space.

### 📅 Booking & Concurrency Guard (Driver)
- **Time-Slot Availability Calendar**: Real-time checking of reserved slots to prevent range overlaps.
- **Spot-Level Redis Lock (`lock:spot:{id}`)**: Token-based distributed lock preventing race conditions during checkout.
- **Timezone Accurate**: IST (`Asia/Kolkata`) local date handling across client and server.

### 💳 Split Payments & Wallet
- **SmartPark Wallet**: Automated credits on booking cancellations or penalty compensations.
- **Razorpay Integration**: Native order creation and HMAC-SHA256 signature verification for UPI & Card payments.
- **Split Checkout**: Pay partially using wallet balance, with remaining amount seamlessly charged via Razorpay.

### ⚡ Event-Driven Architecture (Apache Kafka)
- **Decoupled Pipeline**: Asynchronous message bus for processing heavy post-booking tasks.
- **Topics**: `smartpark.booking.events` and `smartpark.payment.events`.
- **Consumer Group**: `smartpark-notification-group` handles async HTML receipt generation, SMS alerts, and Socket.IO pushes without blocking HTTP response loops (<50ms API latency).

### ↩️ Cancellation & Refund Policy

| Cancellation Timing | Driver Refund | Owner Compensation |
|---|---|---|
| > 2 hours before start | **100%** to wallet | ₹0 |
| < 2 hours before start | **50%** to wallet | **50%** penalty credited to owner wallet |
| After start time | ₹0 | **100%** credited to owner wallet |

### 📱 QR Verification & Check-in
- **Secure Encrypted Pass**: Unique QR token generated upon booking confirmation.
- **In-App Scanner**: Owner scans driver QR pass via camera scanner for check-in validation.

---

## 🛠️ Tech Stack

### Backend
- **Runtime**: Node.js v20 (Alpine)
- **Framework**: Express.js
- **ORM & DB Access**: Prisma ORM
- **Database**: MySQL 8.0
- **Cache & Distributed Locking**: Redis 7.2 (`ioredis`)
- **Event Streaming Broker**: Apache Kafka (KRaft mode, `kafkajs`)
- **Real-Time Engine**: Socket.IO 4.x
- **Mail & SMS**: Nodemailer (Gmail SMTP) & Fast2SMS / Twilio SDK
- **Payments**: Razorpay Node.js SDK

### Frontend
- **Framework**: React 19
- **Build Tool**: Vite 6
- **Real-Time Client**: Socket.IO Client 4.x
- **Interactive Maps**: Leaflet & React-Leaflet
- **Icons & UI**: Lucide React & Custom Design System

### Infrastructure
- **Orchestration**: Docker Compose
- **Web Server & Reverse Proxy**: Nginx 1.27 (Alpine)

---

## 🏗️ System Architecture

```text
                     ┌──────────────────────────────┐
                     │    Browser (React 19 + Vite)  │
                     │       Port 3000 (Nginx)       │
                     └──────────────┬───────────────┘
                                    │ HTTP / WebSocket (/socket.io/)
                     ┌──────────────▼───────────────┐
                     │         Nginx Reverse Proxy  │
                     │  /api/*       → backend:8080 │
                     │  /socket.io/* → backend:8080 │
                     └──────────────┬───────────────┘
                                    │
                     ┌──────────────▼───────────────┐
                     │    Node.js + Express API     │
                     │         Port 8080            │
                     └──────┬──────────┬────────────┘
                            │          │
            ┌───────────────▼──┐  ┌───▼──────────────┐
            │   MySQL 8.0      │  │    Redis 7.2       │
            │  (Prisma ORM)    │  │  Spot-Level      │
            │   Port 3307      │  │  Distributed Lock│
            └──────────────────┘  └──────────────────┘
                                         │
                     ┌───────────────────▼──────────┐
                     │    Apache Kafka (KRaft)       │
                     │  Topic: smartpark.booking    │
                     │  Async Email / SMS Pipeline  │
                     └──────────────────────────────┘
```

---

## 🚀 Quick Start with Docker

### 1. Clone the Repository
```bash
git clone https://github.com/Neeteshsingh660/SmartPark.git
cd SmartPark
```

### 2. Configure Environment Variables
Create a `.env` file in the project root:
```env
# Database & Cache
DATABASE_URL="mysql://root:your_db_password@mysql:3306/smartpark_db"
REDIS_HOST="redis"
REDIS_PORT=6379
KAFKA_BROKER="kafka:9092"

# Security & Credentials
JWT_SECRET="your_custom_jwt_secret_key"
MAIL_USERNAME="your_email@gmail.com"
MAIL_PASSWORD="your_gmail_app_password"
RAZORPAY_KEY_ID="rzp_test_xxxxxx"
RAZORPAY_KEY_SECRET="xxxxxx"
FAST2SMS_API_KEY="your_fast2sms_api_key"

# AI Operations Agent (Groq default, Gemini/OpenAI optional)
LLM_PROVIDER=groq
GROQ_MODEL=openai/gpt-oss-120b
GROQ_API_KEY="your_groq_api_key"
AI_SERVICE_URL="http://ai-service:8000"
```

### 3. Build & Launch the Application
```bash
docker compose up --build -d
```

This starts 6 containers:
| Container Name | Service | Access Port |
|---|---|---|
| `smartpark-mysql` | MySQL 8.0 Database | `3307` |
| `smartpark-redis` | Redis Cache & Distributed Lock | `6380` |
| `smartpark-kafka` | Apache Kafka Broker | `9094` |
| `smartpark-backend` | Node.js Express API & Socket.IO | `8080` |
| `smartpark-ai-service` | FastAPI LangGraph Groq AI Agent | `8000` |
| `smartpark-frontend` | React UI + Nginx Reverse Proxy | `3001` |

### 4. Access the Application
- Web UI: [http://localhost:3001](http://localhost:3001)
- Backend API: [http://localhost:8080](http://localhost:8080)
- AI Service Docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- Prometheus Metrics: [http://localhost:8000/metrics](http://localhost:8000/metrics)

---

## 📂 Project Structure

```text
SmartPark/
├── backend/                      # Node.js + Express + Prisma API
│   ├── prisma/
│   │   └── schema.prisma         # MySQL database schema definition
│   ├── src/
│   │   ├── config/               # DB, Redis, Kafka, Mailer, Razorpay, Seed
│   │   ├── controllers/          # Auth, Booking, Payment, Parking, Admin
│   │   ├── kafka/                # Producer & Consumer event pipeline
│   │   ├── middleware/           # Auth JWT middleware & Role guards
│   │   ├── routes/               # Express API endpoints
│   │   ├── services/             # LockService, OtpService, EmailService, SmsService
│   │   ├── socket/               # Socket.IO event handler & room manager
│   │   └── server.js             # HTTP server entrypoint
│   ├── Dockerfile
│   └── package.json
│
├── frontend/                     # React 19 + Vite frontend
│   ├── src/
│   │   ├── components/           # Auth, Driver, Owner, Admin, Landing, Common
│   │   ├── context/              # AuthContext, ToastContext
│   │   ├── services/             # API client & WebSocket service
│   │   └── main.jsx
│   ├── nginx.conf                # Nginx proxy & SPA fallback configuration
│   ├── Dockerfile
│   └── package.json
│
├── docker-compose.yml            # Multi-container service orchestrator
├── .gitignore
└── README.md
```

---

## 🛡️ Security & Best Practices
- **No Hardcoded Secrets**: All keys, passwords, and tokens are read dynamically from environment variables.
- **Race Condition Prevention**: Redis spot-level locking guarantees single booking checkout evaluation.
- **Atomic Financial Transactions**: Wallet operations & payment verifications run within database transactions.
- **Non-Blocking Architecture**: Background tasks (SMS & Email) are dispatched asynchronously through Kafka event queues.

---

## 📄 License
This project is licensed under the [MIT License](LICENSE).
