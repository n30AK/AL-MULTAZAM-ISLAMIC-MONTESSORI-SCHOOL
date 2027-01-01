#!/usr/bin/env bash
# Cek kesehatan SIMS + situs. Keluar 1 bila ada yang gagal (cocok untuk cron/monitoring).
set -uo pipefail
PORT="${SIMS_PORT:-8090}"
DOMAIN="${DOMAIN:-almultazammontessori.sch.id}"
gagal=0

cek() { # nama url
  local nama="$1" url="$2" kode
  kode=$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "$url" || echo 000)
  if [ "$kode" = "200" ]; then printf '  OK    %-24s %s\n' "$nama" "$url"
  else printf '  GAGAL %-24s %s (HTTP %s)\n' "$nama" "$url" "$kode"; gagal=1; fi
}

echo "healthcheck SIMS Al-Multazam — $(date '+%Y-%m-%d %H:%M:%S %Z')"
cek "aplikasi (lokal)" "http://127.0.0.1:${PORT}/api/health"
cek "situs (publik)"    "https://${DOMAIN}/"
cek "halaman biaya"     "https://${DOMAIN}/biaya.html"
cek "sitemap"           "https://${DOMAIN}/sitemap.xml"

if command -v systemctl >/dev/null && systemctl is-active --quiet sims; then
  echo "  OK    layanan systemd        sims aktif"
else
  echo "  GAGAL layanan systemd        sims tidak aktif"; gagal=1
fi

disk=$(df --output=pcent /opt/sims 2>/dev/null | tail -1 | tr -dc '0-9')
if [ -n "${disk:-}" ] && [ "$disk" -gt 85 ]; then
  echo "  GAGAL disk                   terpakai ${disk}%"; gagal=1
else
  echo "  OK    disk                   terpakai ${disk:-?}%"
fi

# cadangan terbaru (peringatan bila lebih dari 36 jam)
terbaru=$(find /var/backups/sims -name '*.gz' -mmin -2160 2>/dev/null | head -1)
if [ -n "$terbaru" ]; then echo "  OK    cadangan              ${terbaru}"
else echo "  GAGAL cadangan               tidak ada cadangan < 36 jam"; gagal=1; fi

[ "$gagal" = 0 ] && echo "hasil: SEMUA BAIK" || echo "hasil: ADA MASALAH"
exit "$gagal"
