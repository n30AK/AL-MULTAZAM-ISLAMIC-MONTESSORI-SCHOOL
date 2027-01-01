# ============================================================
# SIMS Al-Multazam — perintah harian
# ============================================================
PY ?= python3
PORT ?= 8090

.PHONY: help run seed test lint backup zip demo cek-laporan contoh-pdf clean docker docker-run

help:
	@echo "make run       jalankan server di port $(PORT)"
	@echo "make seed      bangun ulang basis data + data contoh"
	@echo "make test      jalankan seluruh rangkaian uji (basis data sementara)"
	@echo "make backup    cadangkan basis data ke backups/"
	@echo "make demo      ekspor demo satu berkas HTML (tanpa server)"
	@echo "make cek-laporan  uji 20 laporan + lembar cetaknya di peramban (server :$(PORT))"
	@echo "make contoh-pdf   buat Contoh_Hasil_Cetak_Laporan.pdf dari tombol Cetak"
	@echo "make zip       buat paket distribusi SIMS_AlMultazam_v1.zip"
	@echo "make docker    bangun image docker"
	@echo "make clean     hapus cache dan berkas sementara"

run:
	$(PY) server.py $(PORT)

seed:
	$(PY) seed.py

test:
	$(PY) tests/run_all.py

demo:
	$(PY) export_static.py
	$(PY) tools/cek_demo.py

cek-laporan:
	$(PY) tools/cek_laporan.py
	$(PY) tools/cek_demo_laporan.py

contoh-pdf:
	$(PY) tools/buat_contoh_pdf.py

lint:
	$(PY) -m compileall -q server.py resources.py jobs.py integrations.py reports.py seed.py export_static.py
	$(PY) -c "import ast,sys;[ast.parse(open(f).read()) for f in ['server.py','resources.py','jobs.py','integrations.py','reports.py']];print('sintaks ok')"

backup:
	$(PY) jobs.py backup

zip:
	cd .. && $(PY) -c "import zipfile,os;z=zipfile.ZipFile('SIMS_AlMultazam_v1.zip','w',zipfile.ZIP_DEFLATED);[z.write(os.path.join(r,f),os.path.join(r,f)) for r,d,fs in os.walk('sims') if not [d.__setitem__(slice(None),[x for x in d if x not in ('__pycache__','uploads','backups')])] for f in fs if not f.endswith(('.pyc','.db'))];z.close();print('zip dibuat')"

docker:
	docker build -t sims-almultazam:1.3 .

docker-run:
	docker compose up -d

clean:
	rm -rf __pycache__ tests/__pycache__ .pytest_cache
	find . -name '*.pyc' -delete
