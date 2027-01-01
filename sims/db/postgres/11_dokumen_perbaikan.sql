-- ============================================================
-- 11 — Perbaikan data dokumen (hasil pemeriksa otomatis v1.3.8)
-- K5 (Buku Panduan Ustadzah) dimiliki kepala sekolah tetapi tidak
-- tercantum di audiensnya. Idempoten.
-- ============================================================

update documents
   set audience = 'kepala_sekolah,akademik,ustadzah'
 where code = 'K5'
   and audience not like '%kepala_sekolah%';

-- pemeriksaan cepat setelah dijalankan
select code, owner_role, audience
  from documents
 where owner_role is not null
   and position(owner_role in audience) = 0;
