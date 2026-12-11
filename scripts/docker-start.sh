#!/bin/sh
# Container start: bring the database up to date, load the questions, then serve.
# Both steps are safe to repeat on every start.
set -e
alembic upgrade head
contextly content import
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}" \
    --proxy-headers --forwarded-allow-ips="${FORWARDED_ALLOW_IPS:-*}"
