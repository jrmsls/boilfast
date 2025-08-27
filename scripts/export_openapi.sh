#!/usr/bin/env bash
set -euo pipefail
PORT="${PORT:-8080}"
(uvicorn boilfast.main:app --host 0.0.0.0 --port "$PORT" &>/dev/null &)
sleep 2
curl -fsS "http://localhost:${PORT}/openapi.json" > openapi/openapi.json
echo "OpenAPI exported to openapi/openapi.json"
