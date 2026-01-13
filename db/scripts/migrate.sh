#!/usr/bin/env bash
set -euo pipefail

DB_HOST=${DB_HOST:-postgres}
DB_PORT=${DB_PORT:-5432}
DB_NAME=${DB_NAME:-airflow}
DB_USER=${DB_USER:-airflow}
DB_PASSWORD=${DB_PASSWORD:-airflow}
MIGRATIONS_DIR=${MIGRATIONS_DIR:-/migrations}
VIEWS_DIR=${VIEWS_DIR:-/views}
SCHEMA_FILE=${SCHEMA_FILE:-/schema.sql}  

export PGPASSWORD="$DB_PASSWORD"

echo "Waiting for Postgres at $DB_HOST:$DB_PORT..."


until psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c '\q' >/dev/null 2>&1; do
  sleep 2
done

echo "Postgres is ready"

psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" <<'SQL'
CREATE TABLE IF NOT EXISTS schema_migrations (
    version TEXT PRIMARY KEY,
    applied_at TIMESTAMP DEFAULT now()
);
SQL

for file in "$MIGRATIONS_DIR"/*.sql; do
  version=$(basename "$file")

  applied=$(psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" \
    -tAc "SELECT 1 FROM schema_migrations WHERE version='$version'")

  if [[ "$applied" == "1" ]]; then
    echo "✔ Skipping $version"
    continue
  fi

  echo "▶ Applying $version"
  psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -f "$file"

  psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" \
    -c "INSERT INTO schema_migrations (version) VALUES ('$version')"

  echo "✔ Applied $version"
done

echo "All migrations complete"

# --------------------------------------------------
# ALWAYS RUN VIEWS (.sql + .pgsql)
# --------------------------------------------------
if [ -d "$VIEWS_DIR" ]; then
  echo "Recreating views..."

  shopt -s nullglob

  for view in "$VIEWS_DIR"/*.sql "$VIEWS_DIR"/*.pgsql; do
    echo "▶ Applying view $(basename "$view")"
    psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -f "$view"
  done

  shopt -u nullglob

  echo "✔ Views refreshed"
else
  echo "No views directory found, skipping"
fi
