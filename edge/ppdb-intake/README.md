# Edge Function: `ppdb-intake`

Menerima pendaftaran murid baru dari halaman `website/daftar-online.html` dan menuliskannya
langsung ke tabel CRM SIMS: `leads` + `lead_activities`.

| Hal | Nilai |
|---|---|
| URL | `https://dnigifcrdnnzawtqvlwp.supabase.co/functions/v1/ppdb-intake` |
| Metode | `POST` JSON (CORS terbuka, tanpa JWT — halaman publik) |
| Kunci | memakai `SUPABASE_SERVICE_ROLE_KEY` yang disuntik runtime; tidak ada kunci di kode |
| Status | aktif, versi 1 (31 Desember 2026) |

## Alur

1. Validasi: nama anak, nama wali, nomor WhatsApp `08xx`, program, persetujuan privasi.
2. Anti-bot: honeypot `website` harus kosong; formulir tidak boleh terkirim < 2,5 detik.
3. Cegah ganda: nomor WhatsApp yang sama dalam 7 hari → mengembalikan nomor pendaftaran yang sudah ada.
4. Simpan ke `leads` (`stage='baru'`, `source='situs'`, `next_action_date` = +2 hari), lalu
   mengisi `reg_no` menjadi `PPDB/<tahun>/<id 4 digit>`.
5. Catat `lead_activities` (kanal `situs`) agar muncul di riwayat CRM.

## Contoh panggilan

```bash
curl -X POST https://dnigifcrdnnzawtqvlwp.supabase.co/functions/v1/ppdb-intake \
  -H 'content-type: application/json' \
  -d '{"nama_anak":"Aisyah Zahra","nama_wali":"Bapak Ahmad","whatsapp":"081234567890",
       "program":"Toddler Class","setuju":true,"sumber":"situs"}'
```

Jawaban sukses:

```json
{"ok": true, "nomor": "PPDB/2027/0066",
 "pesan": "Terima kasih, pendaftaran Aisyah Zahra sudah kami terima dengan nomor PPDB/2027/0066."}
```

## Memperbarui fungsi

Dari dasbor Supabase → Edge Functions → `ppdb-intake` → Edit, atau lewat alat MCP/CLI dengan
isi `index.ts` di folder ini. Setelah mengubah, uji dengan contoh panggilan di atas dan
pastikan baris baru muncul di `leads`.

## Catatan keamanan

- Fungsi berjalan dengan service role, jadi **validasi dilakukan di dalam fungsi**, bukan di peramban.
- Tidak ada endpoint baca: fungsi hanya menambah baris, tidak pernah mengembalikan data murid lain.
- Batas panjang setiap kolom dibatasi (nama 90, alamat 240, pesan 600 karakter).
