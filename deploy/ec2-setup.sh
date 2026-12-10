#!/usr/bin/env bash
set -euo pipefail

echo "=== SmartPark EC2 / VPS Bootstrap ==="

# 1. Install Docker & Docker Compose v2 plugin
if ! command -v docker >/dev/null 2>&1; then
  if command -v apt-get >/dev/null 2>&1; then
    sudo apt-get update -y
    sudo apt-get install -y ca-certificates curl gnupg
    curl -fsSL https://get.docker.com | sudo sh
  elif command -v dnf >/dev/null 2>&1; then
    sudo dnf update -y
    sudo dnf install -y docker
    sudo systemctl enable --now docker
    sudo mkdir -p /usr/local/lib/docker/cli-plugins
    ARCH=$(uname -m)
    sudo curl -SL "https://github.com/docker/compose/releases/latest/download/docker-compose-linux-${ARCH}" \
      -o /usr/local/lib/docker/cli-plugins/docker-compose
    sudo chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
  else
    echo "Unsupported package manager. Install Docker + Docker Compose v2 manually."
    exit 1
  fi
fi

sudo systemctl enable --now docker
sudo usermod -aG docker "$USER" || true

# 2. Add 2 GB swap if total RAM < 3 GB (recommended for t2.micro / t3.micro instances)
TOTAL_MEM_MB=$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)
if [ "$TOTAL_MEM_MB" -lt 3072 ] && [ ! -f /swapfile ]; then
  echo "Detected ${TOTAL_MEM_MB}MB RAM; configuring 2GB swapfile for MySQL + Kafka + AI stack..."
  sudo fallocate -l 2G /swapfile || sudo dd if=/dev/zero of=/swapfile bs=1M count=2048
  sudo chmod 600 /swapfile
  sudo mkswap /swapfile
  sudo swapon /swapfile
  echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
fi

# 3. Prepare deployment directory
mkdir -p ~/smartpark
echo "Docker version: $(docker --version)"
echo "Compose version: $(docker compose version)"
echo ""
echo "Next steps:"
echo "  1. Log out and back in (or run 'newgrp docker') so docker works without sudo."
echo "  2. Create ~/smartpark/.env from .env.example with your production credentials."
echo "  3. Add GitHub Secrets (DOCKERHUB_USERNAME, DOCKERHUB_TOKEN, EC2_HOST, EC2_USER, EC2_SSH_KEY)."
echo "  4. Push to 'main' to trigger CI/CD deployment."
