// PPDB Intake — menerima pendaftaran murid baru dari situs sekolah.
// Menulis ke tabel `leads` + `lead_activities` (dipakai modul CRM SIMS).
// Kunci service_role disediakan otomatis oleh runtime Edge Function.

const SUPABASE_URL = Deno.env.get('SUPABASE_URL') ?? '';
const SERVICE_KEY = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? Deno.env.get('SB_SECRET_KEY') ?? '';

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'content-type, accept',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Content-Type': 'application/json; charset=utf-8',
};

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: CORS });

const bersih = (v: unknown, maks = 120) =>
  String(v ?? '').replace(/[\u0000-\u001f<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, maks);

const nomorWa = (v: unknown) => {
  let s = String(v ?? '').replace(/[^0-9+]/g, '');
  if (s.startsWith('+62')) s = '0' + s.slice(3);
  else if (s.startsWith('62')) s = '0' + s.slice(2);
  if (!/^08[1-9][0-9]{7,11}$/.test(s)) return '';
  return s;
};

function kodeProgram(nama: string) {
  const n = nama.toLowerCase();
  if (n.includes('toddler')) return 'TODDLER';
  if (n.includes('tpq')) return 'TPQ';
  if (n.includes('kinder')) return 'KINDER';
  return '';
}

async function ambil(path: string) {
  const r = await fetch(`${SUPABASE_URL}/rest/v1/${path}`, {
    headers: { apikey: SERVICE_KEY, Authorization: `Bearer ${SERVICE_KEY}` },
  });
  if (!r.ok) throw new Error(`GET ${path} → ${r.status} ${await r.text()}`);
  return await r.json();
}

async function tulis(path: string, body: unknown, prefer = 'return=representation') {
  const r = await fetch(`${SUPABASE_URL}/rest/v1/${path}`, {
    method: 'POST',
    headers: {
      apikey: SERVICE_KEY,
      Authorization: `Bearer ${SERVICE_KEY}`,
      'Content-Type': 'application/json',
      Prefer: prefer,
    },
    body: JSON.stringify(body),
  });
  const teks = await r.text();
  if (!r.ok) throw new Error(`POST ${path} → ${r.status} ${teks}`);
  return teks ? JSON.parse(teks) : null;
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: CORS });
  if (req.method !== 'POST') return json({ ok: false, pesan: 'Gunakan POST.' }, 405);
  if (!SUPABASE_URL || !SERVICE_KEY) return json({ ok: false, pesan: 'Konfigurasi server tidak lengkap.' }, 500);

  let data: Record<string, unknown>;
  try {
    data = await req.json();
  } catch {
    return json({ ok: false, pesan: 'Format data tidak terbaca.' }, 400);
  }

  // --- jebakan bot: kolom tersembunyi harus kosong, dan formulir tidak boleh terkirim < 3 detik
  if (bersih(data.website)) return json({ ok: true, pesan: 'Terima kasih.' });
  const mulai = Number(data.mulai ?? 0);
  if (mulai > 0 && Date.now() - mulai < 2500) return json({ ok: false, pesan: 'Kirim ulang beberapa detik lagi.' }, 429);

  const anak = bersih(data.nama_anak, 90);
  const wali = bersih(data.nama_wali, 90);
  const wa = nomorWa(data.whatsapp ?? data.telepon);
  const program = kodeProgram(bersih(data.program, 40));
  const lahir = bersih(data.tanggal_lahir, 10);
  const jk = /^(L|P|laki|perempuan)/i.test(bersih(data.jenis_kelamin, 12)) ? bersih(data.jenis_kelamin, 12) : '';
  const alamat = bersih(data.alamat, 240);
  const email = bersih(data.email, 120);
  const catatan = bersih(data.pesan, 600);
  const sumber = bersih(data.sumber, 40) || 'situs';
  const setuju = data.setuju === true || data.setuju === 'ya';

  const kurang: string[] = [];
  if (anak.length < 2) kurang.push('nama anak');
  if (wali.length < 2) kurang.push('nama orang tua/wali');
  if (!wa) kurang.push('nomor WhatsApp yang benar (08xx)');
  if (!program) kurang.push('program (Toddler/TPQ/Kindergarten)');
  if (!setuju) kurang.push('persetujuan kebijakan privasi');
  if (kurang.length) return json({ ok: false, pesan: 'Lengkapi: ' + kurang.join(', ') + '.' }, 422);

  try {
    // --- cegah pendaftaran ganda: nomor sama dalam 7 hari dianggap sama
    const sejak = new Date(Date.now() - 7 * 24 * 3600 * 1000).toISOString().slice(0, 19).replace('T', ' ');
    const sudah = await ambil(
      `leads?select=id,reg_no,child_name,created_at&phone=eq.${encodeURIComponent(wa)}&created_at=gte.${encodeURIComponent(sejak)}&limit=1`,
    );
    if (Array.isArray(sudah) && sudah.length) {
      return json({
        ok: true, ulang: true, nomor: sudah[0].reg_no,
        pesan: `Pendaftaran dengan nomor ini sudah kami terima (${sudah[0].reg_no}). Hubungi kami bila ingin mengubah data.`,
      });
    }

    const programRow = await ambil(`programs?select=id,code,name&code=eq.${program}&limit=1`);
    const programId = Array.isArray(programRow) && programRow.length ? programRow[0].id : null;
    const tahun = await ambil('academic_years?select=id,name&order=id.desc&limit=1');
    const tahunId = Array.isArray(tahun) && tahun.length ? tahun[0].id : null;

    const masuk = await tulis('leads', [{
      reg_no: 'TMP-' + crypto.randomUUID(),
      child_name: anak,
      child_birth_date: lahir || null,
      child_gender: jk === 'L' || /laki/i.test(jk) ? 'L' : (jk ? 'P' : null),
      parent_name: wali,
      relation: bersih(data.hubungan, 20) || 'Ayah/Ibu',
      phone: wa,
      whatsapp: wa,
      email: email || null,
      address: alamat || null,
      source: sumber,
      program_id: programId,
      academic_year_id: tahunId,
      stage: 'baru',
      score: 0,
      next_action: 'Hubungi wali via WhatsApp untuk jadwal observasi',
      next_action_date: new Date(Date.now() + 2 * 24 * 3600 * 1000).toISOString().slice(0, 10),
    }]);

    const baris = Array.isArray(masuk) ? masuk[0] : masuk;
    const id = baris?.id;
    if (!id) throw new Error('insert leads tidak mengembalikan id');

    const regNo = `PPDB/${new Date().getFullYear()}/${String(id).padStart(4, '0')}`;
    await fetch(`${SUPABASE_URL}/rest/v1/leads?id=eq.${id}`, {
      method: 'PATCH',
      headers: {
        apikey: SERVICE_KEY, Authorization: `Bearer ${SERVICE_KEY}`,
        'Content-Type': 'application/json', Prefer: 'return=minimal',
      },
      body: JSON.stringify({ reg_no: regNo }),
    });

    await tulis('lead_activities', [{
      lead_id: id,
      date: new Date().toISOString().slice(0, 10),
      channel: 'situs',
      summary: `Pendaftaran daring dari ${sumber} — program ${program}${catatan ? `. Pesan wali: ${catatan}` : ''}`,
      outcome: 'baru',
      next_action: 'Kirim sambutan WhatsApp + jadwal observasi',
    }]);

    return json({
      ok: true, nomor: regNo,
      pesan: `Terima kasih, pendaftaran ${anak} sudah kami terima dengan nomor ${regNo}.`,
    });
  } catch (e) {
    console.error('ppdb-intake galat:', e instanceof Error ? e.message : e);
    return json({ ok: false, pesan: 'Maaf, pendaftaran gagal disimpan. Silakan hubungi WhatsApp sekolah.' }, 500);
  }
});
