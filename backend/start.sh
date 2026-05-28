#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [[ ! -d ".venv" ]]; then
  echo "Missing virtual environment: backend/.venv"
  echo "Run: python3 -m venv .venv"
  echo "Then: source .venv/bin/activate && pip install -r requirements.txt"
  exit 1
fi

if [[ ! -f ".env" ]]; then
  echo "Missing backend/.env, copying from .env.example"
  cp .env.example .env
fi

source .venv/bin/activate

exec uvicorn app.main:app --reload --host 127.0.0.1 --port 8007
