/* ============================================================================
   Al-Multazam Montessori — perilaku situs (v2)
   Tanpa pustaka luar. Semua efek dimatikan bila pengguna memilih
   "kurangi gerak" (prefers-reduced-motion) atau pada perangkat hemat.
   ========================================================================== */
(function () {
  'use strict';

  var kurangiGerak = window.matchMedia('(prefers-reduced-motion: reduce)');
  var halus = function () { return !kurangiGerak.matches; };

  /* ---------------- 1. menu ponsel ---------------- */
  function siapkanMenu() {
    var burger = document.querySelector('.burger');
    var nav = document.getElementById('nav');
    if (!burger || !nav) return;

    var tutup = function (kembalikanFokus) {
      if (!nav.classList.contains('is-open')) return;
      nav.classList.remove('is-open');
      burger.setAttribute('aria-expanded', 'false');
      document.body.classList.remove('nav-open');
      if (kembalikanFokus) burger.focus();
    };

    burger.addEventListener('click', function () {
      var buka = !nav.classList.contains('is-open');
      nav.classList.toggle('is-open', buka);
      burger.setAttribute('aria-expanded', buka ? 'true' : 'false');
      document.body.classList.toggle('nav-open', buka);
      if (buka) {
        var pertama = nav.querySelector('a');
        if (pertama) pertama.focus({ preventScroll: true });
      }
    });

    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) tutup(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') tutup(true);
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 860) tutup(false);
    });
  }

  /* ---------------- 2. efek parallax ringan ---------------- */
  function siapkanParallax() {
    var pita = [].slice.call(document.querySelectorAll('[data-parallax]'));
    if (!pita.length || !halus()) return;

    var tampil = [];
    var io = ('IntersectionObserver' in window) ? new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var i = pita.indexOf(e.target);
        if (i < 0) return;
        tampil[i] = e.isIntersecting;
      });
    }, { rootMargin: '120px 0px' }) : null;
    pita.forEach(function (p) { if (io) io.observe(p); });

    var jalan = false;
    function gambar() {
      jalan = false;
      var vh = window.innerHeight;
      pita.forEach(function (p, i) {
        if (io && !tampil[i]) return;
        var bg = p.querySelector('.band__bg');
        if (!bg) return;
        var r = p.getBoundingClientRect();
        if (r.bottom < -160 || r.top > vh + 160) return;
        /* geser latar sedikit lebih lambat daripada halaman */
        var tengah = r.top + r.height / 2 - vh / 2;
        var geser = Math.max(-70, Math.min(70, -tengah * 0.09));
        bg.style.transform = 'translate3d(0,' + geser.toFixed(2) + 'px,0)';
      });
    }
    function minta() {
      if (!jalan) { jalan = true; window.requestAnimationFrame(gambar); }
    }
    window.addEventListener('scroll', minta, { passive: true });
    window.addEventListener('resize', minta);
    gambar();
  }

  /* ---------------- 3. kepala halaman menempel ---------------- */
  function siapkanHeader() {
    var head = document.querySelector('.site-head');
    if (!head) return;
    var terakhir = 0;
    window.addEventListener('scroll', function () {
      var y = window.scrollY;
      if ((y > 8) !== (terakhir > 8)) head.classList.toggle('is-stuck', y > 8);
      terakhir = y;
    }, { passive: true });
  }

  /* ---------------- 4. sorot menu sesuai bagian ---------------- */
  function siapkanSorotMenu() {
    var tautan = [].slice.call(document.querySelectorAll('.nav__link[href^="#"]'));
    if (!tautan.length || !('IntersectionObserver' in window)) return;
    var peta = {};
    tautan.forEach(function (a) {
      var t = document.querySelector(a.getAttribute('href'));
      if (t) peta[t.id] = a;
    });
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        tautan.forEach(function (a) { a.classList.remove('is-active'); });
        var a = peta[e.target.id];
        if (a) a.classList.add('is-active');
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(peta).forEach(function (id) { io.observe(document.getElementById(id)); });
  }

  /* ---------------- 5. animasi masuk ---------------- */
  function siapkanReveal() {
    var els = [].slice.call(document.querySelectorAll('.reveal'));
    if (!els.length) return;
    if (!halus() || !('IntersectionObserver' in window)) {
      els.forEach(function (e) { e.classList.add('is-in'); });
      return;
    }
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -12% 0px' });
    els.forEach(function (e) { io.observe(e); });
  }

  /* ---------------- 6. formulir PPDB → WhatsApp ---------------- */
  var WA = '628567300519';

  function siapkanForm() {
    var form = document.getElementById('ppdbForm');
    if (!form) return;
    var pesanOk = document.getElementById('formNote');

    function salah(input, pesan) {
      var f = input.closest('.field');
      if (f) {
        f.classList.add('is-invalid');
        var e = f.querySelector('.field__err');
        if (e) e.textContent = pesan;
      }
      input.setAttribute('aria-invalid', 'true');
    }
    function bersih(input) {
      var f = input.closest('.field');
      if (f) f.classList.remove('is-invalid');
      input.removeAttribute('aria-invalid');
    }

    form.querySelectorAll('input,select,textarea').forEach(function (i) {
      i.addEventListener('input', function () { bersih(i); });
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var n = form.elements.namaOrtu, w = form.elements.wa, a = form.elements.namaAnak;
      var u = form.elements.usia, p = form.elements.program, m = form.elements.pesan;
      var gagal = false;

      if (!n.value.trim()) { salah(n, 'Mohon isi nama orang tua.'); gagal = true; }
      var angka = w.value.replace(/[^0-9]/g, '');
      if (angka.length < 9) { salah(w, 'Nomor WhatsApp belum lengkap (minimal 9 angka).'); gagal = true; }
      if (!a.value.trim()) { salah(a, 'Mohon isi nama anak.'); gagal = true; }
      if (!u.value) { salah(u, 'Pilih usia anak.'); gagal = true; }
      if (!p.value) { salah(p, 'Pilih program yang diinginkan.'); gagal = true; }

      if (gagal) {
        var pertama = form.querySelector('.is-invalid input,.is-invalid select');
        if (pertama) pertama.focus();
        return;
      }

      var teks = 'Assalamu\u2019alaikum, saya ingin mendaftar Al-Multazam Montessori Mojokerto.\n\n'
        + 'Nama Ortu: ' + n.value.trim() + '\n'
        + 'WhatsApp: ' + w.value.trim() + '\n'
        + 'Nama Anak: ' + a.value.trim() + '\n'
        + 'Usia: ' + u.value + '\n'
        + 'Program: ' + p.value + '\n'
        + 'Pesan: ' + (m.value.trim() || '-');

      window.open('https://wa.me/' + WA + '?text=' + encodeURIComponent(teks), '_blank', 'noopener');
      if (pesanOk) {
        pesanOk.classList.add('is-on');
        pesanOk.innerHTML = '<b>Terima kasih.</b> WhatsApp sudah dibuka dengan ringkasan pendaftaran Anda. '
          + 'Bila tidak terbuka otomatis, hubungi <a href="https://wa.me/' + WA + '" style="text-decoration:underline">+62 856-7300-519</a>.';
      }
    });
  }

  /* ---------------- 7. tahun di kaki halaman ---------------- */
  function siapkanTahun() {
    document.querySelectorAll('[data-tahun]').forEach(function (e) {
      e.textContent = new Date().getFullYear();
    });
  }

  function mulai() {
    siapkanMenu(); siapkanParallax(); siapkanHeader();
    siapkanSorotMenu(); siapkanReveal(); siapkanForm(); siapkanTahun();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', mulai);
  } else {
    mulai();
  }
})();
