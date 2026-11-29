#!/usr/bin/env bash
# Serves the app on $PORT (default 8000). Milestone API tests start it with this
# script and call GET /api/health first, so keep both working.
set -euo pipefail
exec python -m uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
