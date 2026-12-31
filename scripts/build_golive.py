#!/usr/bin/env python3
"""Bangun paket teknis go-live untuk website Al-Multazam Montessori.
Domain placeholder dapat diganti sekali di DOMAIN lalu jalankan ulang."""
from PIL import Image
import os, shutil, datetime, re

DOMAIN = 'https://almultazammontessori.sch.id'   # GANTI setelah domain terdaftar
SITE = '/home/user/website'
LOGO = '/home/user/logo/logo_mark_512.png'
TODAY = '2026-12-27'

PAGES = [
    ('index.html', '1.0', 'weekly'),
    ('toddler.html', '0.9', 'monthly'),
    ('tpq.html', '0.9', 'monthly'),
    ('kindergarten.html', '0.9', 'monthly'),
    ('biaya.html', '0.8', 'monthly'),
    ('blog.html', '0.8', 'weekly'),
    ('artikel-1.html', '0.7', 'yearly'),
    ('artikel-2.html', '0.7', 'yearly'),
    ('artikel-3.html', '0.7', 'yearly'),
    ('kalender.html', '0.6', 'yearly'),
    ('brosur.html', '0.5', 'yearly'),
    ('formulir.html', '0.6', 'yearly'),
]

# ---------------------------------------------------------------- ICONS
im = Image.open(LOGO).convert('RGB')
im.resize((512, 512), Image.LANCZOS).save(f'{SITE}/icon-512.png', optimize=True)
im.resize((192, 192), Image.LANCZOS).save(f'{SITE}/icon-192.png', optimize=True)
im.resize((180, 180), Image.LANCZOS).save(f'{SITE}/apple-touch-icon.png', optimize=True)
im.resize((32, 32), Image.LANCZOS).save(f'{SITE}/favicon-32.png', optimize=True)
im.resize((16, 16), Image.LANCZOS).save(f'{SITE}/favicon-16.png', optimize=True)
im.resize((48, 48), Image.LANCZOS).save(f'{SITE}/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
# maskable: logo di atas kanvas hijau dengan padding 20%
bg = Image.new('RGB', (512, 512), (15, 77, 58))
inner = im.resize((358, 358), Image.LANCZOS)
bg.paste(inner, (77, 77))
bg.save(f'{SITE}/icon-maskable-512.png', optimize=True)
print('ikon dibuat: icon-512, icon-192, icon-maskable-512, apple-touch-icon, favicon-32/16/ico')

# ---------------------------------------------------------------- robots.txt
robots = f"""# robots.txt — TK Al-Multazam Islamic Montessori School
# {DOMAIN}

User-agent: *
Allow: /
Disallow: /formulir.html
Disallow: /brosur.html

# Jangan indeks berkas cetak/internal
Disallow: /*.pdf$

Sitemap: {DOMAIN}/sitemap.xml
"""
open(f'{SITE}/robots.txt', 'w').write(robots)

# ---------------------------------------------------------------- sitemap.xml
lines = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for f, prio, freq in PAGES:
    loc = f'{DOMAIN}/' if f == 'index.html' else f'{DOMAIN}/{f}'
    lines += ['  <url>', f'    <loc>{loc}</loc>',
              f'    <lastmod>{TODAY}</lastmod>',
              f'    <changefreq>{freq}</changefreq>',
              f'    <priority>{prio}</priority>', '  </url>']
lines.append('</urlset>')
open(f'{SITE}/sitemap.xml', 'w').write('\n'.join(lines) + '\n')

# ---------------------------------------------------------------- manifest
manifest = """{
  "name": "TK Al-Multazam Islamic Montessori School",
  "short_name": "Al-Multazam Montessori",
  "description": "TK Islam Montessori di Mojokerto. Program Toddler, TPQ, dan Kindergarten di bawah naungan Pondok Pesantren Al-Multazam.",
  "lang": "id",
  "dir": "ltr",
  "start_url": "/",
  "scope": "/",
  "display": "standalone",
  "orientation": "portrait",
  "background_color": "#fdfbf6",
  "theme_color": "#0f4d3a",
  "categories": ["education"],
  "icons": [
    { "src": "/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any" },
    { "src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any" },
    { "src": "/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" }
  ]
}
"""
open(f'{SITE}/site.webmanifest', 'w').write(manifest)

# ---------------------------------------------------------------- 404
four04 = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>Halaman tidak ditemukan — Al-Multazam Montessori</title>
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="stylesheet" href="data:text/css,">
<style>
:root{--green:#0f4d3a;--green-2:#1a6b52;--gold:#c9a227;--cream:#fdfbf6;--ink:#22312b;--muted:#5f7168}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Segoe UI",system-ui,-apple-system,Arial,sans-serif;background:var(--cream);color:var(--ink);
     min-height:100vh;display:flex;align-items:center;justify-content:center;padding:24px;line-height:1.65;text-align:center}
.card{max-width:560px;background:#fff;border:1px solid #e2ded4;border-radius:22px;padding:48px 34px;
      box-shadow:0 18px 50px rgba(15,77,58,.10)}
.code{font-size:76px;font-weight:800;color:var(--gold);line-height:1;letter-spacing:-2px}
h1{font-size:1.5rem;color:var(--green);margin:14px 0 8px}
p{color:var(--muted);font-size:.97rem;margin-bottom:24px}
.wa{display:inline-flex;align-items:center;gap:9px;background:var(--green);color:#fff;text-decoration:none;
    padding:13px 26px;border-radius:999px;font-weight:700;font-size:.95rem}
.wa:hover{background:var(--green-2)}
.home{display:block;margin-top:16px;color:var(--muted);text-decoration:none;font-size:.9rem}
.home:hover{color:var(--green)}
</style>
</head>
<body>
<div class="card">
  <div class="code">404</div>
  <h1>Halaman tidak ditemukan</h1>
  <p>Alamat yang Kakak tuju mungkin sudah berpindah atau salah ketik.
     Silakan kembali ke halaman utama, atau hubungi kami langsung lewat WhatsApp.</p>
  <a class="wa" href="https://wa.me/628567300519?text=Assalamualaikum%2C%20saya%20ingin%20bertanya%20tentang%20pendaftaran%20Al-Multazam%20Montessori">Chat WhatsApp</a>
  <a class="home" href="/">&larr; Kembali ke halaman utama</a>
</div>
</body>
</html>
"""
open(f'{SITE}/404.html', 'w').write(four04)

# ---------------------------------------------------------------- .htaccess
ht = f"""# ============================================================
# .htaccess — TK Al-Multazam Islamic Montessori School
# Untuk hosting Apache / cPanel.  Uji di server sebelum publik.
# ============================================================

ErrorDocument 404 /404.html

# --- 1. Paksa HTTPS + hilangkan www (aktifkan setelah SSL terpasang)
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{{HTTPS}} !=on
  RewriteRule ^(.*)$ https://%{{HTTP_HOST}}/$1 [R=301,L]
  RewriteCond %{{HTTP_HOST}} ^www\\.(.+)$ [NC]
  RewriteRule ^ https://%1%{{REQUEST_URI}} [R=301,L]
</IfModule>

# --- 2. Halaman utama default
DirectoryIndex index.html

# --- 3. Kompresi
<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css text/plain text/xml application/javascript
  AddOutputFilterByType DEFLATE application/json application/xml image/svg+xml
</IfModule>

# --- 4. Cache
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType text/html "access plus 1 hour"
  ExpiresByType text/css "access plus 1 month"
  ExpiresByType application/javascript "access plus 1 month"
  ExpiresByType image/png "access plus 1 year"
  ExpiresByType image/jpeg "access plus 1 year"
  ExpiresByType image/svg+xml "access plus 1 year"
  ExpiresByType application/pdf "access plus 1 month"
</IfModule>

# --- 5. Header keamanan
<IfModule mod_headers.c>
  Header always set X-Content-Type-Options "nosniff"
  Header always set X-Frame-Options "SAMEORIGIN"
  Header always set Referrer-Policy "strict-origin-when-cross-origin"
  Header always set Permissions-Policy "geolocation=(), microphone=(), camera=()"
  # Aktifkan hanya setelah seluruh halaman tidak memakai inline script:
  # Header always set Content-Security-Policy "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'"
</IfModule>

# --- 6. Lindungi berkas sistem
<FilesMatch "^\\.(htaccess|htpasswd|git|env)">
  Require all denied
</FilesMatch>
"""
open(f'{SITE}/.htaccess', 'w').write(ht)

# ---------------------------------------------------------------- HEAD injection
BLOCK_START = '<!-- go-live:begin (dibuat otomatis oleh build_golive.py) -->'
BLOCK_END = '<!-- go-live:end -->'

ORG_JSONLD = """<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "EducationalOrganization",
  "@id": "%%DOMAIN%%/#school",
  "name": "TK Al-Multazam Islamic Montessori School",
  "alternateName": "Al-Multazam Montessori Mojokerto",
  "slogan": "Where Sholih & Sholihah Begin",
  "description": "TK Islam dengan metode Montessori di Mojokerto. Program Toddler, TPQ, dan Kindergarten di bawah naungan Pondok Pesantren Al-Multazam sejak 1994.",
  "url": "%%DOMAIN%%/",
  "logo": "%%DOMAIN%%/icon-512.png",
  "image": "%%DOMAIN%%/icon-512.png",
  "telephone": "+62-856-7300-519",
  "email": "almultazammojokerto@gmail.com",
  "foundingDate": "2027",
  "parentOrganization": {
    "@type": "Organization",
    "name": "Yayasan Pendidikan Islam Al-Multazam Mojokerto",
    "foundingDate": "1994-09-25"
  },
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "Jl. Raya Kepuhanyar No. 24",
    "addressLocality": "Mojoanyar",
    "addressRegion": "Jawa Timur",
    "postalCode": "61364",
    "addressCountry": "ID"
  },
  "geo": { "@type": "GeoCoordinates", "latitude": -7.4861, "longitude": 112.4547 },
  "areaServed": [
    { "@type": "City", "name": "Mojokerto" },
    { "@type": "City", "name": "Mojoanyar" },
    { "@type": "City", "name": "Sooko" }
  ],
  "sameAs": ["https://wa.me/628567300519"],
  "openingHoursSpecification": [{
    "@type": "OpeningHoursSpecification",
    "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday"],
    "opens": "07:15",
    "closes": "11:30"
  }],
  "hasOfferCatalog": {
    "@type": "OfferCatalog",
    "name": "Program Pendidikan",
    "itemListElement": [
      { "@type": "Offer", "itemOffered": { "@type": "Course", "name": "Toddler Class", "description": "Usia 1-3 tahun, 10 anak per kelas, 2 ustadzah." } },
      { "@type": "Offer", "itemOffered": { "@type": "Course", "name": "TPQ Class", "description": "Usia 3-13 tahun, tahsin dan tahfidz Al-Qur'an." } },
      { "@type": "Offer", "itemOffered": { "@type": "Course", "name": "Kindergarten", "description": "Usia 3-6 tahun, Montessori lima area dan kurikulum 8 Stars." } }
    ]
  }
}
</script>"""

WEBSITE_JSONLD = """<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "@id": "%%DOMAIN%%/#website",
  "url": "%%DOMAIN%%/",
  "name": "Al-Multazam Montessori Mojokerto",
  "inLanguage": "id-ID",
  "publisher": { "@id": "%%DOMAIN%%/#school" }
}
</script>"""

BREADCRUMB = """<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Beranda", "item": "%%DOMAIN%%/" },
    { "@type": "ListItem", "position": 2, "name": "%%PAGENAME%%", "item": "%%DOMAIN%%/%%FILE%%" }
  ]
}
</script>"""

TITLES = {
    'toddler.html': 'Toddler Class',
    'tpq.html': 'TPQ Class',
    'kindergarten.html': 'Kindergarten',
    'biaya.html': 'Biaya Pendidikan',
    'blog.html': 'Artikel',
    'artikel-1.html': 'Memilih TK Montessori',
    'artikel-2.html': 'Mengajari Anak Hafal Al-Qur\'an',
    'artikel-3.html': 'Anak dan Gawai',
    'kalender.html': 'Kalender Akademik',
    'brosur.html': 'Brosur',
    'formulir.html': 'Formulir Pendaftaran',
}

patched = 0
for f, _, _ in PAGES:
    path = os.path.join(SITE, f)
    html = open(path, encoding='utf-8').read()
    # buang blok lama bila ada
    html = re.sub(re.escape(BLOCK_START) + r'.*?' + re.escape(BLOCK_END) + r'\n?', '', html, flags=re.S)
    canonical = f'{DOMAIN}/' if f == 'index.html' else f'{DOMAIN}/{f}'
    parts = [BLOCK_START,
             f'<link rel="canonical" href="{canonical}">',
             '<link rel="manifest" href="/site.webmanifest">',
             '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
             '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">',
             '<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">',
             '<link rel="icon" href="/favicon.ico" sizes="any">',
             '<meta name="theme-color" content="#0f4d3a">',
             '<meta name="robots" content="index, follow, max-image-preview:large">',
             '<meta name="geo.region" content="ID-JI">',
             '<meta name="geo.placename" content="Mojokerto">']
    if 'og:title' not in html:
        t = 'TK Al-Multazam Islamic Montessori School Mojokerto'
        parts += [f'<meta property="og:title" content="{t}">',
                  '<meta property="og:description" content="TK Islam Montessori di Mojokerto. Program Toddler, TPQ, dan Kindergarten di bawah naungan Pondok Pesantren Al-Multazam.">',
                  '<meta property="og:type" content="website">',
                  f'<meta property="og:url" content="{canonical}">',
                  f'<meta property="og:image" content="{DOMAIN}/icon-512.png">',
                  '<meta property="og:locale" content="id_ID">',
                  '<meta property="og:site_name" content="Al-Multazam Montessori Mojokerto">',
                  '<meta name="twitter:card" content="summary_large_image">']
    if f == 'index.html':
        parts += [ORG_JSONLD.replace('%%DOMAIN%%', DOMAIN), WEBSITE_JSONLD.replace('%%DOMAIN%%', DOMAIN)]
    elif f in TITLES and not f.startswith('artikel'):
        parts += [BREADCRUMB.replace('%%DOMAIN%%', DOMAIN)
                            .replace('%%PAGENAME%%', TITLES[f]).replace('%%FILE%%', f)]
    parts.append(BLOCK_END)
    block = '\n'.join(parts)

    if '</head>' in html:
        html = html.replace('</head>', block + '\n</head>', 1)
        open(path, 'w', encoding='utf-8').write(html)
        patched += 1
    else:
        print('PERINGATAN: </head> tidak ditemukan pada', f)

print(f'head dipatch: {patched}/{len(PAGES)} halaman')
for x in ['robots.txt', 'sitemap.xml', 'site.webmanifest', '404.html', '.htaccess']:
    print(f'  {x}: {os.path.getsize(os.path.join(SITE, x))} b')
