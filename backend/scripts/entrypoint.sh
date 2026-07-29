#!/bin/sh
set -e

echo "Waiting for MySQL at ${DB_HOST:-mysql}:${DB_PORT:-3306}..."
python3 - << 'PYEOF'
import os
import sys
import time

import pymysql

host = os.environ.get("DB_HOST", "mysql")
port = int(os.environ.get("DB_PORT", "3306"))
user = os.environ.get("DB_USER", "jobpilot")
password = os.environ.get("DB_PASSWORD", "jobpilot")

for attempt in range(30):
    try:
        conn = pymysql.connect(host=host, port=port, user=user, password=password, connect_timeout=3)
        conn.close()
        print("MySQL is reachable.")
        sys.exit(0)
    except Exception as exc:
        print(f"Attempt {attempt + 1}/30: MySQL not ready yet ({exc}); retrying in 2s...")
        time.sleep(2)

print("MySQL did not become reachable in time.", file=sys.stderr)
sys.exit(1)
PYEOF

echo "Running database migrations..."
alembic upgrade head

echo "Starting application..."
exec "$@"
