#!/usr/bin/env bash
#
# Quiz Bot Pro - server deploy helper
# ----------------------------------------------------------------------------
# Run this ON the server (after `ssh user@YOUR_SERVER_IP`) from the repo root.
#
#   chmod +x deploy/server.sh
#   ./deploy/server.sh setup     # first-time: build + init DB + start
#   ./deploy/server.sh deploy    # routine: pull latest, rebuild bot, restart
#   ./deploy/server.sh migrate   # run DB migrations only
#   ./deploy/server.sh logs      # follow bot logs
#   ./deploy/server.sh status    # container health
#   ./deploy/server.sh restart   # restart bot (no rebuild)
#   ./deploy/server.sh stop      # stop all services
#
# Requires: docker + docker compose plugin, and a populated .env file.
# ----------------------------------------------------------------------------
set -euo pipefail

cd "$(dirname "$0")/.."   # always run from repo root

# Pick `docker compose` (v2) or fall back to `docker-compose` (v1)
if docker compose version >/dev/null 2>&1; then
  DC="docker compose"
else
  DC="docker-compose"
fi

require_env() {
  if [[ ! -f .env ]]; then
    echo "ERROR: .env not found. Run: cp .env.example .env && nano .env" >&2
    echo "       Set BOT_TOKEN, BOT_USERNAME, POSTGRES_PASSWORD, SUPER_ADMIN_IDS." >&2
    exit 1
  fi
}

cmd="${1:-help}"
case "$cmd" in
  setup)
    require_env
    echo ">> Initializing database schema..."
    $DC --profile setup up migrations
    echo ">> Building and starting all services..."
    $DC up -d --build
    $DC ps
    ;;
  deploy)
    require_env
    echo ">> Pulling latest changes..."
    git pull origin "$(git rev-parse --abbrev-ref HEAD)"
    echo ">> Rebuilding and restarting bot..."
    $DC up -d --build bot
    $DC ps
    ;;
  migrate)
    require_env
    $DC --profile setup up migrations
    ;;
  logs)
    $DC logs -f bot
    ;;
  status)
    $DC ps
    ;;
  restart)
    $DC restart bot
    ;;
  stop)
    $DC stop
    ;;
  *)
    echo "Usage: $0 {setup|deploy|migrate|logs|status|restart|stop}"
    exit 1
    ;;
esac
