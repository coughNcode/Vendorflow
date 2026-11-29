#!/bin/sh
set -eu
python manage.py migrate --noinput
python manage.py seed_demo
python manage.py expire_offers --watch &
worker=$!
trap 'kill "$worker" 2>/dev/null || true' EXIT
gunicorn vendorflow.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers 2 --access-logfile - &
web=$!
trap 'kill "$web" "$worker" 2>/dev/null || true' TERM INT
wait "$web"
