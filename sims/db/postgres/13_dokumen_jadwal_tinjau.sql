-- ============================================================
-- 13 — Selaraskan jadwal tinjau ulang dokumen (data contoh v1.3.10+)
-- Berkas 09 mengisi semua dokumen dengan review_on = '2027-06-30'.
-- Aplikasi SIMS (seed.py v1.3.10+) memakai jadwal yang bervariasi
-- agar halaman Pengingat Tinjauan punya contoh nyata: 7 dokumen
-- jatuh tempo dalam 30 hari (acuan 30-09-2027), 2 di antaranya
-- sudah lewat, sisanya 30-06-2028.
--
-- Idempoten: hanya baris yang berbeda yang diubah.
-- ============================================================

update documents d
   set review_on = v.tgl
  from (values
        ('P3',  '2027-07-15'),   -- lewat 77 hari
        ('K3',  '2027-09-20'),   -- lewat 10 hari
        ('P1',  '2027-09-30'),   -- jatuh tempo hari ini
        ('K7',  '2027-10-05'),   -- 5 hari lagi
        ('K1',  '2027-10-14'),   -- 14 hari lagi
        ('K9',  '2027-10-20'),   -- 20 hari lagi
        ('K4',  '2027-10-27'),   -- 27 hari lagi
        ('K13', '2027-10-31'),   -- 31 hari (di luar ambang 30 hari)
        ('K11', '2027-11-15'),
        ('K5',  '2028-01-15'),
        ('K2',  '2028-06-30'), ('K6',  '2028-06-30'), ('K8',  '2028-06-30'),
        ('K10', '2028-06-30'), ('K12', '2028-06-30'), ('K14', '2028-06-30'),
        ('P2',  '2028-06-30')
       ) as v(code, tgl)
 where d.code = v.code
   and d.review_on is distinct from v.tgl;

-- ============================================================
-- Pemeriksaan: harus 17 dokumen, 7 jatuh tempo dalam 30 hari
-- (P3, K3, P1, K7, K1, K9, K4) dan 2 sudah lewat (P3, K3).
-- documents.review_on bertipe text, jadi dibandingkan sebagai text
-- ISO (setara urutan tanggal) dan di-cast hanya untuk tampilan.
-- ============================================================
select count(*) filter (where review_on <= '2027-10-30') as jatuh_tempo_30_hari,
       count(*) filter (where review_on <  '2027-09-30') as sudah_lewat,
       count(*)                                          as total_dokumen
  from documents;

select code, title, review_on::date as tinjau_ulang,
       case when review_on::date <  date '2027-09-30' then 'lewat '
                 || (date '2027-09-30' - review_on::date) || ' hari'
            when review_on::date =  date '2027-09-30' then 'jatuh tempo hari ini'
            else (review_on::date - date '2027-09-30') || ' hari lagi' end as status
  from documents
 where review_on ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
 order by review_on::date;
