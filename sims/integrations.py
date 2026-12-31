#!/usr/bin/env python3
"""
Adapter integrasi SIMS Al-Multazam.

Dua integrasi eksternal dengan pola *driver*: WhatsApp dan Payment Gateway.
Setiap driver dipilih lewat tabel settings, sehingga sekolah dapat memakai
mode manual (tanpa biaya, tanpa kunci API) sampai akun resminya siap,
lalu berganti tanpa mengubah kode aplikasi.

Konfigurasi (settings):
    wa_driver      manual | fonnte | wablas | meta
    wa_token       token API / access token
    wa_sender      nomor pengirim (khusus meta: phone number id)
    wa_endpoint    domain khusus wablas (mis. https://smk.wablas.com)

    pg_driver      manual | midtrans | xendit
    pg_mode        sandbox | production
    pg_server_key  server key / secret key
    pg_client_key  client key (midtrans)
    pg_qris_enabled 1 | 0

Semua panggilan memakai urllib (pustaka standar) sehingga tidak ada
dependensi tambahan dan aman dijalankan di server tanpa internet terbuka
(driver manual tetap berfungsi penuh).
"""
import base64
import json
import urllib.error
import urllib.parse
import urllib.request

TIMEOUT = 12


class IntegrationError(Exception):
    """Kesalahan yang aman ditampilkan ke pengguna (tanpa membocorkan kunci)."""


def _post(url, payload, headers=None, method='POST'):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header('Content-Type', 'application/json')
    req.add_header('Accept', 'application/json')
    req.add_header('User-Agent', 'SIMS-AlMultazam/1.3')
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            raw = r.read().decode('utf-8', 'replace')
            try:
                return r.status, json.loads(raw)
            except json.JSONDecodeError:
                return r.status, {'raw': raw[:300]}
    except urllib.error.HTTPError as e:
        raw = e.read().decode('utf-8', 'replace')
        try:
            return e.code, json.loads(raw)
        except json.JSONDecodeError:
            return e.code, {'raw': raw[:300]}
    except urllib.error.URLError as e:
        raise IntegrationError(f'Tidak dapat menghubungi {urllib.parse.urlparse(url).netloc}: '
                               f'{e.reason}')


# ============================================================ WHATSAPP
WA_DRIVERS = {
    'manual': 'Manual (tautan wa.me)',
    'fonnte': 'Fonnte',
    'wablas': 'Wablas',
    'meta': 'WhatsApp Cloud API (Meta)',
}


def normalize_phone(p):
    d = ''.join(ch for ch in str(p or '') if ch.isdigit())
    if d.startswith('0'):
        d = '62' + d[1:]
    elif d.startswith('8'):
        d = '62' + d
    if d.startswith('620'):
        d = '62' + d[3:]
    return d


def wa_ready(cfg):
    driver = (cfg.get('wa_driver') or 'manual').lower()
    if driver == 'manual':
        return True, 'manual'
    if not cfg.get('wa_token'):
        return False, 'token belum diisi'
    if driver == 'meta' and not cfg.get('wa_sender'):
        return False, 'phone number id belum diisi'
    if driver == 'wablas' and not cfg.get('wa_endpoint'):
        return False, 'domain wablas belum diisi'
    return True, driver


def wa_send(phone, text, cfg):
    """Kirim satu pesan. Mengembalikan (ok, provider, detail)."""
    driver = (cfg.get('wa_driver') or 'manual').lower()
    ok, why = wa_ready(cfg)
    if driver == 'manual':
        return False, 'manual', 'Mode manual: pesan dibuka lewat tautan wa.me'
    if not ok:
        return False, driver, f'Konfigurasi belum lengkap: {why}'
    target = normalize_phone(phone)
    if not target:
        return False, driver, 'Nomor tujuan kosong'

    if driver == 'fonnte':
        code, res = _post('https://api.fonnte.com/send',
                          {'target': target, 'message': text, 'countryCode': '62'},
                          {'Authorization': cfg['wa_token']})
        ok = code < 300 and str(res.get('status')) in ('true', 'True', '200')
        return ok, driver, (res.get('reason') or res.get('detail') or str(res)[:180])

    if driver == 'wablas':
        base = (cfg.get('wa_endpoint') or '').rstrip('/')
        code, res = _post(f'{base}/api/send-message',
                          {'phone': target, 'message': text},
                          {'Authorization': cfg['wa_token']})
        ok = code < 300 and str(res.get('status')) in ('true', 'True')
        return ok, driver, (res.get('message') or str(res)[:180])

    if driver == 'meta':
        url = f'https://graph.facebook.com/v19.0/{cfg["wa_sender"]}/messages'
        code, res = _post(url, {
            'messaging_product': 'whatsapp', 'to': target, 'type': 'text',
            'text': {'preview_url': False, 'body': text}},
            {'Authorization': 'Bearer ' + cfg['wa_token']})
        ok = code < 300 and 'messages' in (res or {})
        err = ''
        if not ok and isinstance(res.get('error'), dict):
            err = res['error'].get('message', '')
        return ok, driver, err or str(res)[:180]

    return False, driver, f'Driver "{driver}" tidak dikenal'


# ============================================================ PAYMENT GATEWAY
PG_DRIVERS = {
    'manual': 'Manual (rekening sekolah)',
    'midtrans': 'Midtrans',
    'xendit': 'Xendit',
}


def pg_ready(cfg):
    driver = (cfg.get('pg_driver') or 'manual').lower()
    if driver == 'manual':
        return True, 'manual'
    if not cfg.get('pg_server_key'):
        return False, 'server key belum diisi'
    return True, driver


def _midtrans_base(cfg):
    return ('https://api.sandbox.midtrans.com' if (cfg.get('pg_mode') or 'sandbox') == 'sandbox'
            else 'https://api.midtrans.com')


def _xendit_base(cfg):
    return 'https://api.xendit.co'


def pg_charge(invoice, amount, method, cfg):
    """Buat tagihan di penyedia pembayaran.

    invoice : dict berisi invoice_no, period, nama murid
    method  : 'va' | 'qris' | 'transfer'
    Kembalikan {provider, ref, qr_string, instructions, mode}
    """
    driver = (cfg.get('pg_driver') or 'manual').lower()
    ok, why = pg_ready(cfg)
    if driver == 'manual':
        return {'provider': 'manual', 'ref': '', 'qr_string': '',
                'instructions': _manual_instructions(cfg), 'mode': 'manual'}
    if not ok:
        raise IntegrationError(f'Payment gateway belum siap: {why}')

    order_id = f'{invoice["invoice_no"]}-{int(amount)}'

    if driver == 'midtrans':
        auth = base64.b64encode((cfg['pg_server_key'] + ':').encode()).decode()
        payload = {
            'transaction_details': {'order_id': order_id, 'gross_amount': int(amount)},
            'customer_details': {'first_name': invoice.get('student_name') or 'Wali Murid'},
        }
        if method == 'qris' and str(cfg.get('pg_qris_enabled', '1')) == '1':
            payload['payment_type'] = 'qris'
        elif method == 'va':
            payload['payment_type'] = 'bank_transfer'
            payload['bank_transfer'] = {'bank': 'bsi'}
        else:
            payload['payment_type'] = 'bank_transfer'
            payload['bank_transfer'] = {'bank': 'bsi'}
        code, res = _post(f'{_midtrans_base(cfg)}/v2/charge', payload,
                          {'Authorization': 'Basic ' + auth})
        if code >= 300:
            raise IntegrationError('Midtrans menolak permintaan: ' +
                                   str(res.get('status_message') or res)[:160])
        actions = res.get('actions') or []
        qr = ''
        for a in actions:
            if a.get('name') in ('generate-qr-code', 'qr-code'):
                qr = a.get('url', '')
        return {'provider': 'midtrans', 'ref': res.get('transaction_id') or order_id,
                'qr_string': qr, 'instructions': _midtrans_instructions(res),
                'mode': cfg.get('pg_mode') or 'sandbox', 'raw_status': res.get('transaction_status')}

    if driver == 'xendit':
        auth = base64.b64encode((cfg['pg_server_key'] + ':').encode()).decode()
        if method == 'qris':
            code, res = _post(f'{_xendit_base(cfg)}/qr_codes', {
                'external_id': order_id, 'type': 'DYNAMIC',
                'callback_url': cfg.get('pg_callback_url') or '',
                'amount': int(amount)}, {'Authorization': 'Basic ' + auth})
            if code >= 300:
                raise IntegrationError('Xendit menolak permintaan: ' + str(res)[:160])
            return {'provider': 'xendit', 'ref': res.get('id') or order_id,
                    'qr_string': res.get('qr_string', ''), 'instructions': 'Pindai QRIS',
                    'mode': cfg.get('pg_mode') or 'sandbox'}
        code, res = _post(f'{_xendit_base(cfg)}/callback_virtual_accounts', {
            'external_id': order_id, 'bank_code': 'BSI',
            'name': invoice.get('student_name') or 'Wali Murid',
            'expected_amount': int(amount)}, {'Authorization': 'Basic ' + auth})
        if code >= 300:
            raise IntegrationError('Xendit menolak permintaan: ' + str(res)[:160])
        return {'provider': 'xendit', 'ref': res.get('id') or order_id,
                'qr_string': '', 'instructions': f'Virtual account {res.get("account_number", "")}',
                'mode': cfg.get('pg_mode') or 'sandbox'}

    raise IntegrationError(f'Driver pembayaran "{driver}" tidak dikenal')


def _manual_instructions(cfg):
    return (f'Transfer ke {cfg.get("bank_name", "rekening sekolah")} '
            f'{cfg.get("bank_account", "")} a.n. {cfg.get("bank_holder", "")}')


def _midtrans_instructions(res):
    parts = []
    va = (res.get('va_numbers') or [{}])[0]
    if va.get('va_number'):
        parts.append(f'Virtual account {va.get("bank", "").upper()} {va["va_number"]}')
    for a in res.get('actions') or []:
        if a.get('name') in ('generate-qr-code', 'qr-code'):
            parts.append('Pindai kode QRIS pada aplikasi pembayaran')
    if not parts:
        parts.append('Ikuti instruksi pada aplikasi pembayaran')
    return ' · '.join(parts)


def pg_verify_callback(headers, raw_body, cfg):
    """Verifikasi tanda tangan webhook.

    Midtrans : signature_key = sha512(order_id + status_code + gross_amount + server_key)
    Xendit   : header x-callback-token harus sama dengan server key
    """
    driver = (cfg.get('pg_driver') or 'manual').lower()
    data = json.loads(raw_body or b'{}')
    if driver == 'midtrans':
        import hashlib
        sig = headers.get('X-Callbacks-Signature') or ''
        order_id = str(data.get('order_id', ''))
        status_code = str(data.get('status_code', ''))
        gross = str(data.get('gross_amount', ''))
        expect = hashlib.sha512(
            (order_id + status_code + gross + cfg.get('pg_server_key', '')).encode()).hexdigest()
        return (sig == expect), data
    if driver == 'xendit':
        token = headers.get('x-callback-token') or ''
        return (token and token == cfg.get('pg_server_key')), data
    return False, data


def pg_order_id(data, driver):
    """Ambil referensi order dari payload webhook."""
    if driver == 'midtrans':
        return data.get('order_id', '')
    if driver == 'xendit':
        return data.get('external_id') or data.get('reference_id') or ''
    return ''


def pg_paid(data, driver):
    if driver == 'midtrans':
        return str(data.get('transaction_status', '')).lower() in (
            'settlement', 'capture', 'success')
    if driver == 'xendit':
        return str(data.get('status', '')).upper() in ('PAID', 'SUCCEEDED', 'SETTLED')
    return False
