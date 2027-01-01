
(function(){
  var ENDPOINT = 'https://dnigifcrdnnzawtqvlwp.supabase.co/functions/v1/ppdb-intake';
  var WA_SEKOLAH = '628567300519';
  var form = document.getElementById('formDaftar');
  var pesanEl = document.getElementById('pesanStatus');
  var tombol = document.getElementById('kirim');
  var mulaiEl = document.getElementById('mulai');
  var waFallback = document.getElementById('waFallback');

  mulaiEl.value = String(Date.now());

  function teksWa(){
    var nama = form.nama_anak.value || '-';
    var program = form.program.value || '-';
    return 'Assalamu\u0027alaikum, saya ingin mendaftar Al-Multazam Montessori.%0A%0A'
      + 'Nama anak: ' + encodeURIComponent(nama) + '%0A'
      + 'Program: ' + encodeURIComponent(program) + '%0A'
      + 'Nama wali: ' + encodeURIComponent(form.nama_wali.value || '-') + '%0A'
      + 'WhatsApp: ' + encodeURIComponent(form.whatsapp.value || '-');
  }
  waFallback.href = 'https://wa.me/' + WA_SEKOLAH + '?text=' + teksWa();
  waFallback.addEventListener('click', function(){ this.href = 'https://wa.me/' + WA_SEKOLAH + '?text=' + teksWa(); });

  function tampil(jenis, judul, isi){
    pesanEl.className = 'pesan ' + jenis;
    pesanEl.innerHTML = '<strong>' + judul + '</strong>' + isi;
    pesanEl.scrollIntoView({behavior:'smooth', block:'center'});
  }

  function waValid(v){
    var s = String(v).replace(/[^0-9+]/g, '');
    if (s.indexOf('+62') === 0) s = '0' + s.slice(3);
    else if (s.indexOf('62') === 0) s = '0' + s.slice(2);
    return /^08[1-9][0-9]{7,11}$/.test(s);
  }

  form.addEventListener('submit', function(e){
    e.preventDefault();
    var salah = [];
    if (form.nama_anak.value.trim().length < 2) salah.push('nama anak');
    if (form.nama_wali.value.trim().length < 2) salah.push('nama orang tua/wali');
    if (!form.program.value) salah.push('program');
    if (!waValid(form.whatsapp.value)) salah.push('nomor WhatsApp (format 08xx)');
    if (!form.setuju.checked) salah.push('persetujuan Kebijakan Privasi');
    if (salah.length){
      tampil('gagal', 'Belum lengkap', 'Mohon lengkapi: ' + salah.join(', ') + '.');
      return;
    }

    var data = {
      nama_anak: form.nama_anak.value.trim(),
      nama_wali: form.nama_wali.value.trim(),
      hubungan: form.hubungan.value,
      whatsapp: form.whatsapp.value.trim(),
      program: form.program.value,
      tanggal_lahir: form.tanggal_lahir.value,
      jenis_kelamin: form.jenis_kelamin.value,
      email: form.email.value.trim(),
      alamat: form.alamat.value.trim(),
      pesan: form.pesan.value.trim(),
      sumber: 'situs',
      setuju: form.setuju.checked,
      website: form.website.value,
      mulai: Number(mulaiEl.value)
    };

    tombol.disabled = true;
    tombol.textContent = 'Mengirim…';

    fetch(ENDPOINT, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(data)
    })
    .then(function(r){ return r.json().catch(function(){ return {ok:false}; }); })
    .then(function(j){
      if (j && j.ok){
        tampil('ok', j.ulang ? 'Sudah terdaftar' : 'Alhamdulillah, pendaftaran diterima',
          (j.pesan || '') + (j.nomor ? ' Nomor pendaftaran: <span class="nomor">' + j.nomor + '</span>.' : '')
          + '<br>Simpan nomor ini. Bila belum ada kabar dalam 1×24 jam kerja, hubungi '
          + '<a href="https://wa.me/' + WA_SEKOLAH + '">WhatsApp +62 856-7300-519</a>.');
        form.reset();
        mulaiEl.value = String(Date.now());
      } else {
        tampil('gagal', 'Pendaftaran belum tersimpan',
          (j && j.pesan ? j.pesan : 'Terjadi kendala jaringan.') +
          ' Anda dapat mengirim lewat <a href="https://wa.me/' + WA_SEKOLAH + '?text=' + teksWa() + '">WhatsApp sekolah</a>.');
      }
    })
    .catch(function(){
      tampil('gagal', 'Tidak dapat menghubungi server',
        'Periksa koneksi internet Anda, lalu coba lagi — atau kirim data lewat '
        + '<a href="https://wa.me/' + WA_SEKOLAH + '?text=' + teksWa() + '">WhatsApp sekolah</a>.');
    })
    .then(function(){
      tombol.disabled = false;
      tombol.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M2 21l21-9L2 3v7l15 2-15 2z"/></svg> Kirim pendaftaran';
    });
  });
})();
