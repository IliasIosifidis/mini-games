#!/usr/bin/env bash
# Rebuild one service's image, then recreate the whole compose stack.
#   ./scripts/redeploy.sh backend | frontend | survive-ml
set -euo pipefail
cd "$(dirname "$0")/.."

SERVICE="${1:?usage: redeploy.sh backend|frontend|survive-ml}"

case "$SERVICE" in
    backend)    podman build -t mini-games-backend:dev backend/ ;;
    frontend)   podman build -t mini-games-frontend:dev frontend/ ;;
    survive-ml) podman build -t survive-ml:dev survive-ml/ ;;
    *)          echo "unknown service: $SERVICE" >&2; exit 1 ;;
esac

podman compose down
podman compose up -d