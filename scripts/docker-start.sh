#!/bin/sh
# Container start: bring the database up to date, load the questions, then serve.
# Both steps are safe to repeat on every start.
set -e
# On Render the public address is known only at run time.
if [ -z "$APP_ORIGIN" ] && [ -n "$RENDER_EXTERNAL_URL" ]; then
    export APP_ORIGIN="$RENDER_EXTERNAL_URL"
fi
alembic upgrade head
contextly content import
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}" \
    --proxy-headers --forwarded-allow-ips="${FORWARDED_ALLOW_IPS:-*}"
