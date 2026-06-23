#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "==> Building and starting containers..."
docker compose down --remove-orphans
docker compose build --pull
docker compose up -d

echo "==> Waiting for backend health..."
for _ in {1..30}; do
  if curl -fsS http://localhost:5000/ >/dev/null 2>&1; then
    echo "Backend is ready at http://localhost:5000"
    echo "Frontend is starting at http://localhost:4200"
    exit 0
  fi
  sleep 2
done

echo "Backend did not become healthy in time." >&2
docker compose logs backend
exit 1
