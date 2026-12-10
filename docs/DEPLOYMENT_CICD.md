# SmartPark Cloud Deployment & CI/CD Guide (AWS EC2 / VPS + GitHub Actions)

This guide walks through deploying SmartPark to an **AWS EC2 instance** (or any Ubuntu / Amazon Linux VPS) and enabling automated testing, Docker Hub builds, and SSH deployments via **GitHub Actions**.

---

## 1. Architecture on EC2

`docker-compose.prod.yml` runs all 6 services cleanly:
- **Public entrypoint**: `smartpark-frontend` (Nginx on port `80` by default) serves the React SPA and reverse-proxies `/api/*` and `/socket.io/*` to `backend:8080`.
- **Private internal services** (bound to `127.0.0.1` only): `mysql`, `redis`, `kafka`, `backend`, and `ai-service`.

> **Recommended Instance Size**: `t3.small` (2 GB RAM) or `t3.medium` (4 GB RAM). If you use a Free Tier `t2.micro` / `t3.micro` (1 GB RAM), `deploy/ec2-setup.sh` automatically adds a 2 GB swapfile so MySQL, Kafka, Node.js, and FastAPI run reliably.

---

## 2. One-Time EC2 Instance Setup

1. **Configure EC2 Security Group Inbound Rules**:
   - **SSH (`22`)**: Your IP (or GitHub Actions runner access if using SSH deploy).
   - **HTTP (`80`)**: `0.0.0.0/0` (public web access).
   - **HTTPS (`443`)**: `0.0.0.0/0` (if adding Nginx/Certbot TLS or an ALB/Cloudflare proxy).

2. **SSH into your EC2 instance and run the bootstrap script**:
   ```bash
   curl -fsSL https://raw.githubusercontent.com/SaumayAgarwal/Smart_Park/main/deploy/ec2-setup.sh | bash
   newgrp docker
   ```

3. **Create the production `.env` file on EC2 (`~/smartpark/.env`)**:
   ```bash
   mkdir -p ~/smartpark && cd ~/smartpark
   cat <<'EOF' > .env
   DOCKERHUB_USERNAME=saumayagrawal
   FRONTEND_PORT=80

   # MySQL
   MYSQL_DATABASE=smartpark_db
   MYSQL_ROOT_PASSWORD=replace_with_strong_db_password
   DATABASE_URL=mysql://root:replace_with_strong_db_password@mysql:3306/smartpark_db

   # Security
   JWT_SECRET=replace_with_64_char_random_hex

   # Email, Payments & SMS
   MAIL_USERNAME=your_email@gmail.com
   MAIL_PASSWORD=your_gmail_app_password
   RAZORPAY_KEY_ID=rzp_test_...
   RAZORPAY_KEY_SECRET=...
   FAST2SMS_API_KEY=...

   # AI Service (Groq primary + automatic fallback)
   LLM_PROVIDER=groq
   GROQ_API_KEY=gsk_...
   GROQ_MODEL=openai/gpt-oss-120b
   LLM_MODEL=openai/gpt-oss-120b
   MODEL_VERSION=groq-gpt-oss-120b-v1
   RAG_MIN_SCORE=0.55
   AI_SERVICE_URL=http://ai-service:8000
   EOF
   ```

---

## 3. Configure GitHub Actions Secrets

In your GitHub repository go to **Settings → Secrets and variables → Actions → New repository secret** and add:

| Secret Name | Value |
| :--- | :--- |
| `DOCKERHUB_USERNAME` | Your Docker Hub username (e.g. `saumayagrawal`) |
| `DOCKERHUB_TOKEN` | Docker Hub Access Token (read/write) |
| `EC2_HOST` | Public IP or DNS of your EC2 instance |
| `EC2_USER` | SSH user (`ubuntu` for Ubuntu AMI, `ec2-user` for Amazon Linux) |
| `EC2_SSH_KEY` | Full contents of your EC2 private key (`.pem` file) |
| `EC2_PORT` | *(Optional)* SSH port (defaults to `22`) |

---

## 4. How the CI/CD Pipeline Works (`.github/workflows/ci-cd.yml`)

1. **Pull Requests & Pushes (`main` / `develop`) — Continuous Integration**:
   - **Backend CI**: `npm ci`, `npx prisma generate`, `node -c` syntax verification across all source files.
   - **Frontend CI**: `npm ci` and full `vite build` bundle verification.
   - **AI Service CI**: Installs `requirements.txt` and runs the 28-case `pytest` suite in offline deterministic mode (`GROQ_API_KEY=""`).

2. **Pushes to `main` (or Manual Trigger) — Build, Push & Deploy**:
   - **Build & Push**: Builds `backend`, `ai-service`, and `frontend` with Docker Buildx + GHA layer caching and pushes both `:latest` and `:<commit-sha>` tags to Docker Hub.
   - **Deploy to EC2**: Copies `docker-compose.prod.yml` to `~/smartpark`, pulls the exact commit SHA images, restarts containers cleanly, verifies `/api/health`, `/health`, and `/` return `200`, and prunes old images.

---

## 5. Manual Deploy / Rollback on EC2

If you ever want to manually start, inspect, or roll back on EC2:

```bash
cd ~/smartpark
docker compose -f docker-compose.prod.yml ps
docker compose -f docker-compose.prod.yml logs -f backend ai-service
# Rollback to a previous commit SHA tag:
IMAGE_TAG=<previous_sha> docker compose -f docker-compose.prod.yml up -d
```
