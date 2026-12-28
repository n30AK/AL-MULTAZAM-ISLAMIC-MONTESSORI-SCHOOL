#!/usr/bin/env bash
# Deploy SIMS ke server (dijalankan DI server, dari folder repo).
#   ./deploy/deploy.sh
set -euo pipefail
APP_DIR="${APP_DIR:-/opt/sims}"
SERVICE="${SERVICE:-sims}"

echo "== 1/5 menyiapkan folder =="
sudo mkdir -p "$APP_DIR" /var/lib/sims /var/backups/sims
sudo chown -R "$(id -u):$(id -g)" "$APP_DIR"

echo "== 2/5 menyalin berkas =="
rsync -a --delete \
  --exclude '__pycache__' --exclude '*.pyc' --exclude 'sims.db' \
  --exclude 'uploads' --exclude 'backups' --exclude '.git' \
  ./ "$APP_DIR/"

echo "== 3/5 memastikan basis data =="
cd "$APP_DIR"
[ -f sims/sims.db ] || python3 seed.py

echo "== 4/5 memasang layanan =="
sudo cp deploy/sims.service "/etc/systemd/system/$SERVICE.service"
sudo systemctl daemon-reload
sudo systemctl enable --now "$SERVICE"
sleep 2
sudo systemctl --no-pager status "$SERVICE" | head -12

echo "== 5/5 memeriksa kesehatan =="
python3 - <<'PY'
import urllib.request, json
try:
    with urllib.request.urlopen('http://127.0.0.1:8090/api/health', timeout=5) as r:
        print('health:', json.load(r))
except Exception as e:
    raise SystemExit(f'GAGAL: server tidak menjawab ({e})')
PY
echo "selesai. Jangan lupa: sudo certbot --nginx -d sims.almultazam.sch.id"
