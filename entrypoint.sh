#!/bin/sh
# Container start: hand PID 1 to gunicorn.
#
# `exec` matters: without it gunicorn runs as a child of this shell, which does
# not forward SIGTERM, and every `docker compose down` waits out the stop
# timeout instead of shutting down cleanly.
set -e

exec gunicorn \
  --config /app/gunicorn.conf.py \
  --bind "0.0.0.0:${PORT:-8080}" \
  --workers "${WORKERS:-3}" \
  --threads "${THREADS:-8}" \
  --timeout 120 \
  --access-logfile - \
  --error-logfile - \
  app:app
