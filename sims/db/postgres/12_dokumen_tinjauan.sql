-- ============================================================
-- 12 — Riwayat tindak lanjut tinjauan dokumen (v1.3.11)
-- Menutup lingkaran pengingat WhatsApp: setiap tinjauan yang
-- dicatat menaikkan versi dokumen dan menggeser jadwal berikutnya.
-- Idempoten (aman dijalankan berulang).
-- ============================================================

create table if not exists document_reviews (
    id             serial primary key,
    document_id    integer not null references documents(id) on delete cascade,
    reviewed_at    timestamptz not null,
    reviewer_id    integer references users(id),
    reviewer_name  text,
    version_from   text,
    version_to     text,
    next_review_on date,
    note           text
);

create index if not exists ix_document_reviews_doc
    on document_reviews (document_id, reviewed_at desc);

-- pemeriksaan cepat setelah dijalankan
select d.code, d.title, d.version, d.review_on, count(r.id) as tinjauan
  from documents d
  left join document_reviews r on r.document_id = d.id
 group by d.id, d.code, d.title, d.version, d.review_on
 order by d.code;

-- dokumen yang jadwal tinjau ulangnya sudah lewat (acuan 30-09-2027)
select code, title, review_on
  from documents
 where review_on is not null
   and review_on < date '2027-09-30'
 order by review_on;
