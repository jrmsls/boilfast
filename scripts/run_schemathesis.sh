#!/usr/bin/env bash
set -euo pipefail
if [ ! -f openapi/openapi.json ]; then
  echo "Exporting OpenAPI first..."
  ./scripts/export_openapi.sh
fi
schemathesis run openapi/openapi.json --checks all --hypothesis-seed 1
