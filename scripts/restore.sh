#!/usr/bin/env bash
# =========================================================================
# Restore a backup made by scripts/backup.sh. REPLACES the current data.
#   bash scripts/restore.sh backups/2026-11-27_013000
# =========================================================================
set -euo pipefail
export MSYS_NO_PATHCONV=1
cd "$(dirname "$0")/.."

DIR="${1:-}"
[ -n "$DIR" ] && [ -f "$DIR/SHA256SUMS" ] || { echo "Usage: bash scripts/restore.sh backups/<date_time>"; ls -1d backups/*/ 2>/dev/null | tail -5; exit 1; }

echo "Checking file integrity..."
(cd "$DIR" && sha256sum --check --quiet SHA256SUMS)

if [ "${2:-}" != "--yes" ]; then
  echo "This REPLACES all reservations, WordPress content and uploads with the backup from $DIR."
  read -r -p "Type RESTORE to continue: " answer
  [ "$answer" = "RESTORE" ] || { echo "Cancelled."; exit 1; }
fi

echo "1/3 Reservations database..."
docker compose exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner --single-transaction' < "$DIR/reservations.dump"

echo "2/3 WordPress database..."
gunzip -c "$DIR/wordpress.sql.gz" | docker compose exec -T wp-db sh -c 'mariadb -u root -p"$MARIADB_ROOT_PASSWORD"'

echo "3/3 WordPress uploads..."
docker compose exec -T wordpress sh -c 'cd /var/www/html/wp-content && rm -rf uploads && tar xzf -' < "$DIR/uploads.tar.gz"

echo "Restore complete. If prices or pages look stale, use 'Refresh booking data' in the WordPress admin bar."
