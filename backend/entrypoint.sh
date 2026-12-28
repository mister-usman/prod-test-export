#!/bin/sh
set -e
wait_for_database() {
  echo "Waiting for database to become ready..."
  i=0
  while [ "$i" -lt 60 ]; do
    if pg_isready -h "${DB_HOST:-db}" -U "${DB_USER:-app}" -d "${DB_NAME:-app}" >/dev/null 2>&1; then
      echo "Database is ready."
      return 0
    fi
    if python -c "import os,socket; h=os.environ.get('DB_HOST','db'); p=int(os.environ.get('DB_PORT') or 5432); socket.create_connection((h,p),2).close()" >/dev/null 2>&1; then
      echo "Database is ready."
      return 0
    fi
    i=$((i + 1))
    sleep 1
  done
  echo "Database did not become ready in time." >&2
  exit 1
}

wait_for_database
echo "Applying database migrations..."
python manage.py migrate --noinput
echo "Seeding demo data (if needed)..."
python manage.py seed_demo
echo "Starting application..."
exec python manage.py runserver 0.0.0.0:8900
