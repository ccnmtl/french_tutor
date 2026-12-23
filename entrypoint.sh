#!/bin/sh
# Container start: hand PID 1 to gunicorn.
#
# `exec` matters: without it gunicorn runs as a child of this shell, which does
# not forward SIGTERM, and every `docker compose down` waits out the stop
# timeout instead of shutting down cleanly.
set -e

python -m french_tutor.schema

# --no-control-socket: gunicorn 27's control interface puts a socket under
# $HOME/.gunicorn, and the non-root `app` user has no home directory. Nothing
# here uses that interface
exec gunicorn \
  --config /app/gunicorn.conf.py \
  --no-control-socket \
  --bind "0.0.0.0:${PORT:-8080}" \
  --workers "${WORKERS:-3}" \
  --threads "${THREADS:-8}" \
  --timeout 120 \
  --access-logfile - \
  --error-logfile - \
  'french_tutor:create_app()'
