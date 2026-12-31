# SIMS Al-Multazam — image produksi (tanpa dependensi eksternal)
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    SIMS_DB=/data/sims.db

WORKDIR /app

# hanya berkas yang diperlukan
COPY server.py resources.py seed.py schema.sql integrations.py jobs.py export_static.py ./
COPY static ./static
COPY vendor ./vendor

RUN mkdir -p /data /app/uploads /app/backups \
 && useradd -u 10001 -m sims && chown -R sims:sims /app /data
USER sims

VOLUME ["/data"]
EXPOSE 8090

HEALTHCHECK --interval=30s --timeout=4s --start-period=15s \
  CMD python3 -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8090/api/health',timeout=3)"

# seed dijalankan sekali bila basis data belum ada, lalu server
CMD ["sh", "-c", "[ -f \"$SIMS_DB\" ] || python3 seed.py; exec python3 server.py 8090"]
