#!/usr/bin/env bash
# =========================================================================
# Back up everything that isn't in Git:
#   1. reservations database (PostgreSQL)   -> reservations.dump
#   2. WordPress database (MariaDB)         -> wordpress.sql.gz
#   3. WordPress uploads (photos)           -> uploads.tar.gz
# into backups/<date_time>/, verify each file, and keep the newest 14.
#
# Run from the project folder (on Windows: in "Git Bash"):
#   bash scripts/backup.sh
# Restore with: bash scripts/restore.sh backups/<date_time>
#
# NOT included on purpose: .env (secrets). Keep a copy of it in a password
# manager; without it the backups can still be restored, but you need new passwords.
# =========================================================================
set -euo pipefail
export MSYS_NO_PATHCONV=1           # Git Bash on Windows: don't rewrite /paths in commands
cd "$(dirname "$0")/.."

KEEP="${KEEP_BACKUPS:-14}"
mkdir -p backups
# A NEW folder every time: if one with this name exists (two backups in the same
# second), add a number. The cleanup below must only ever delete what THIS run created.
DIR="backups/$(date +%Y-%m-%d_%H%M%S)"
n=1
while ! mkdir "$DIR" 2>/dev/null; do n=$((n + 1)); DIR="backups/$(date +%Y-%m-%d_%H%M%S)-$n"; done
trap 'echo "Backup FAILED; removing incomplete $DIR" >&2; rm -rf "$DIR"' ERR

# -T: no terminal, so binary data passes through unchanged.
# The database names and passwords are read INSIDE the containers ($POSTGRES_USER etc.),
# so this script never handles a password itself.
echo "1/3 Reservations database (PostgreSQL)..."
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --format=custom --no-owner' > "$DIR/reservations.dump"

echo "2/3 WordPress database (MariaDB)..."
docker compose exec -T wp-db sh -c 'mariadb-dump -u root -p"$MARIADB_ROOT_PASSWORD" --single-transaction --routines --databases "$MARIADB_DATABASE"' \
  | gzip > "$DIR/wordpress.sql.gz"

echo "3/3 WordPress uploads..."
docker compose exec -T wordpress sh -c 'cd /var/www/html/wp-content && if [ -d uploads ]; then tar czf - uploads; else tar czf - --files-from /dev/null; fi' \
  > "$DIR/uploads.tar.gz"

echo "Verifying..."
for f in reservations.dump wordpress.sql.gz uploads.tar.gz; do
  [ -s "$DIR/$f" ] || { echo "Empty file: $f" >&2; false; }
done
docker compose exec -T db pg_restore --list < "$DIR/reservations.dump" > /dev/null   # readable dump?
gzip -t "$DIR/wordpress.sql.gz"                                                        # intact gzip?
zcat "$DIR/wordpress.sql.gz" | tail -n 1 | grep -q "Dump completed"                     # finished dump?
tar tzf "$DIR/uploads.tar.gz" > /dev/null                                               # intact archive?
(cd "$DIR" && sha256sum reservations.dump wordpress.sql.gz uploads.tar.gz > SHA256SUMS)
trap - ERR

# Keep only the newest $KEEP backups (sorted by time, newest first; names can't be
# trusted for ordering: "..._013439-2" sorts alphabetically BEFORE "..._013439")
ls -1dt backups/*/ 2>/dev/null | tail -n +"$((KEEP + 1))" | while read -r old; do rm -rf "$old"; done

echo "Backup complete: $DIR ($(du -sh "$DIR" | cut -f1))"
