#!/usr/bin/env bash
# Pencadangan basis data SIMS + unggahan, dengan rotasi.
#   crontab -e
#   15 1 * * * /opt/sims/deploy/backup.sh >> /var/log/sims-backup.log 2>&1
set -euo pipefail

APP_DIR="${APP_DIR:-/opt/sims}"
DEST="${DEST:-/var/backups/sims}"
KEEP_DAYS="${KEEP_DAYS:-30}"
STAMP="$(date +%Y%m%d-%H%M)"

mkdir -p "$DEST"
cd "$APP_DIR"

# SQLite backup API (aman walau server sedang berjalan)
python3 - <<'PY'
import os, sqlite3, datetime, shutil
src_path = os.environ.get('SIMS_DB') or os.path.join(os.getcwd(), 'sims.db')
dest_dir = os.environ.get('DEST') or '/var/backups/sims'
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M')
target = os.path.join(dest_dir, f'sims-{stamp}.db')
src = sqlite3.connect(src_path)
dst = sqlite3.connect(target)
with dst:
    src.backup(dst)
src.close(); dst.close()
print('basis data:', target)
PY

# unggahan bukti transfer
if [ -d "$APP_DIR/uploads" ]; then
  tar -czf "$DEST/uploads-$STAMP.tar.gz" -C "$APP_DIR" uploads
  echo "unggahan : $DEST/uploads-$STAMP.tar.gz"
fi

# rotasi
find "$DEST" -name 'sims-*.db' -mtime +"$KEEP_DAYS" -delete
find "$DEST" -name 'uploads-*.tar.gz' -mtime +"$KEEP_DAYS" -delete
echo "rotasi   : berkas lebih tua dari $KEEP_DAYS hari dihapus"
