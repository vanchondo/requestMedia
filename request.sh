#!/bin/bash
# Cron diario (22:00, crontab de vanchondo en monitor):
# actualiza el repo, reconstruye la imagen y solicita películas a Seer desde un contenedor.
# Configuración en application.properties (junto a este script, no se versiona).
# Logs en ./logs (se guardan 60 días).
set -euo pipefail

cd "$(dirname "$(realpath "$0")")"
mkdir -p logs
LOG="logs/requestMedia-$(date +%F).log"
exec >>"$LOG" 2>&1

echo "$(date '+%F %T') - Starting media request script"

find logs -name '*.log' -mtime +60 -delete 2>/dev/null || true
git pull -q --ff-only || echo "$(date '+%F %T') - WARN: git pull failed, using local version"

docker build -q -t requestmedia:latest . >/dev/null

docker run --rm --name requestmedia \
  -v "$PWD/application.properties:/app/application.properties:ro" \
  -v /etc/localtime:/etc/localtime:ro \
  requestmedia:latest

docker image prune -f --filter label=app=requestmedia >/dev/null 2>&1 || true

echo "$(date '+%F %T') - All media request completed"
