#!/usr/bin/env bash
set -e

# Wait for DB if using Postgres
if [ -n "$DATABASE_URL" ] && [[ "$DATABASE_URL" == postgresql* ]]; then
  echo "Waiting for Postgres..."
  # try until pg is ready
  until pg_isready -h ${DB_HOST:-db} -p ${DB_PORT:-5432} >/dev/null 2>&1; do
    sleep 1
  done
fi

# Ensure data directories exist
mkdir -p /app/data/raw
mkdir -p /app/data/index

# Run alembic migrations (if alembic configured)
if [ -f /app/alembic.ini ]; then
  echo "Running alembic upgrade head..."
  alembic upgrade head || true
fi

# Start the API
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
