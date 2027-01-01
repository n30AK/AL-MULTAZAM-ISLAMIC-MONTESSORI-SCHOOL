-- ============================================================
-- 14 — Tabel kode akses kiosk (v1.5.0)
--
-- Wali murid membuat kode 6 digit sekali pakai di Portal Wali,
-- lalu memasukkannya pada layar kiosk (tab "Kode wali") agar
-- tidak perlu mengetik NIS di tempat umum.
--
--   POST /api/v1/portal/kode        → membuat kode (5 menit)
--   POST /api/public/kiosk/kode     → menukar kode (sekali pakai)
--
-- Semua kolom tanggal sengaja TEXT (ISO 8601) supaya sepadan
-- dengan kolom tanggal lain di SIMS dan tidak bentrok dengan
-- operator perbandingan tanggal bawaan.
--
-- Idempoten: aman dijalankan berulang di SQL Editor Supabase.
-- ============================================================

create table if not exists kiosk_codes (
    id         serial primary key,
    code       text not null unique,
    user_id    integer not null references users(id) on delete cascade,
    created_at text not null,
    expires_at text not null,
    used_at    text
);

create index if not exists ix_kiosk_codes_code on kiosk_codes (code);
create index if not exists ix_kiosk_codes_user on kiosk_codes (user_id);

-- Bersihkan kode kedaluwarsa (lebih dari 1 hari) supaya tabel tidak menumpuk.
delete from kiosk_codes
 where used_at is not null
    or expires_at < to_char(now() - interval '1 day', 'YYYY-MM-DD"T"HH24:MI:SS');

-- Templat pesan WhatsApp untuk sebaran pengumuman (v1.5.0).
insert into message_templates (code, name, channel, body)
values ('WA_PENGUMUMAN', 'Sebaran pengumuman sekolah', 'wa',
        'Assalamualaikum {{nama_wali}}, pengumuman sekolah: {{judul}}. {{isi}} '
        'Selengkapnya di Portal Wali SIMS. Terima kasih. - {{sekolah}}')
on conflict (code) do update
   set name = excluded.name,
       channel = excluded.channel,
       body = excluded.body;

-- Verifikasi
select 'kiosk_codes' as objek, count(*) as baris from kiosk_codes
union all
select 'message_templates:WA_PENGUMUMAN', count(*) from message_templates where code = 'WA_PENGUMUMAN';
