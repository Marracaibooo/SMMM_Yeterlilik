"""Mağaza ekran görüntüleri için ham görüntüleri (1170x2532, 390x844 @3x) çok dersli uygulamadan yakalar.
Önce `npm run build`, sonra depo kökünün üst klasörünü 8765 portunda sunan bir HTTP sunucusu açıkken
(python3 -m http.server 8765 --directory <depo-kökünün-üstü>):
    python3 tools/marka/yakala.py && python3 tools/marka/ekranlar.py
Ham görüntüler tools/marka/.ham/ klasörüne yazılır (git'e girmez; ekranlar.py bu klasörü çerçeveler)."""
import json, os, random, time, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / 'tools' / 'marka' / '.ham'
URL = f'http://localhost:8765/{ROOT.name}/www/index.html'
CHROME = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None  # yoksa Playwright'ın Chromium'u
DERS = {k: json.load(open(ROOT / 'www' / 'ders' / f'{k}.json', encoding='utf-8'))
        for k in ['finansal', 'maliyet', 'hukuk', 'spk', 'fta', 'denetim', 'vergi', 'meslek']}
rng = random.Random(26)
now = int(time.time() * 1000)

# ders → ({test no: (doğru, yanlış)} biten testler, devam eden test no veya None). İlk 32 test konu testi, 33–50 deneme.
def seri(bas, notlar):
    return {bas + i: n for i, n in enumerate(notlar)}


PLAN = {
    'finansal': ({**seri(1, [(16, 3), (17, 2), (15, 4)]), **seri(4, [(13, 5), (12, 6), (14, 4), (13, 5)]),
                  **seri(8, [(9, 9), (8, 10), (10, 8)]), **seri(11, [(15, 4), (16, 3), (14, 5), (16, 2), (15, 3), (17, 2)]),
                  **seri(17, [(11, 7), (12, 6), (10, 8), (12, 5)]), 33: (13, 5), 34: (14, 4)}, 21),
    'maliyet': (seri(1, [(10, 7), (12, 5), (13, 5), (14, 4), (12, 6), (13, 4)]), None),
    'hukuk': (seri(1, [(12, 5), (13, 4), (14, 4), (15, 3), (15, 4), (16, 2)]), 7),
    'spk': (seri(1, [(12, 5), (14, 4), (15, 3)]), 4),
    'fta': (seri(1, [(11, 6), (13, 4)]), None),
    'denetim': (seri(1, [(13, 5), (14, 4), (14, 3), (15, 4), (16, 3), (16, 2), (17, 2)]), None),
    'vergi': ({**seri(1, [(10, 7), (12, 6), (12, 5), (13, 5), (14, 4), (13, 4), (15, 4), (15, 3), (16, 3), (17, 2), (16, 2)]),
               33: (12, 6), 34: (14, 4)}, 12),
    'meslek': (seri(1, [(13, 4), (14, 4), (15, 3), (16, 3), (17, 2)]), None),
}


def deneme(kod, d):
    return sorted([q for q in DERS[kod]['q'] if q['d'] == d], key=lambda q: q['n'])


def durum(kod, hedef=None):
    """hedef: (deneme, soru indeksi, doğru mu) — devam eden denemede ekran görüntüsü alınacak soru."""
    S = {'a': {}, 'da': {}, 'dn': {}, 'dm': {}, 't': {}, 'mode': 'aninda', 'f': {'k': '', 't': '', 'c': '', 'u': False}}
    biten, devam = PLAN[kod]
    for d, (s, y) in biten.items():
        qs = deneme(kod, d)[:]; rng.shuffle(qs)
        A = {}
        for i, q in enumerate(qs):
            if i < s:
                A[q['id']] = q['a']
            elif i < s + y:
                A[q['id']] = rng.choice([k for k in range(5) if k != q['a']])
        S['da'][str(d)] = A; S['dm'][str(d)] = 'sinav'; S['t'][str(d)] = now - 86400000 * (60 - d)
        S['dn'][str(d)] = {'s': s, 'y': y, 'n': s - y / 4, 't': rng.randint(1700, 2550)}
        S['a'].update(A)
    if devam:
        qs = deneme(kod, devam)
        son = max(9, (hedef[1] + 1) if hedef else 0)
        A = {}
        for i, q in enumerate(qs[:son]):
            dogru = rng.random() < 0.8
            if hedef and i == hedef[1]:
                dogru = hedef[2]
            A[q['id']] = q['a'] if dogru else (q['a'] + 2) % 5
        S['da'][str(devam)] = A; S['dm'][str(devam)] = 'aninda'; S['t'][str(devam)] = now - 14 * 60 * 1000 - 23000
        S['a'].update(A)
    return S


def hazirla(pg, hedefler=None):
    pg.goto(URL + '#dersler'); pg.wait_for_selector('#load', state='detached')
    for kod in DERS:
        h = (hedefler or {}).get(kod)
        pg.evaluate('([k, s]) => localStorage.setItem(k, s)', ['smmm_' + kod, json.dumps(durum(kod, h), ensure_ascii=False)])
    pg.reload(); pg.wait_for_selector('#load', state='detached')
    pg.evaluate("document.documentElement.style.setProperty('--safe-area-inset-top','10px')")
    pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200)


def soruya_git(pg, kod, d, i):
    pg.evaluate(f"location.hash='{kod}/denemeler'"); pg.wait_for_timeout(150)
    pg.evaluate(f"location.hash='{kod}/deneme-{d}'"); pg.wait_for_selector('#v-soru.on'); pg.wait_for_timeout(200)
    pg.click(f'#strip button[data-go="{i}"]'); pg.wait_for_timeout(200)
    pg.evaluate("window.scrollTo(0, Math.max(0, document.querySelector('#strip').getBoundingClientRect().top + scrollY - 14))")
    pg.wait_for_timeout(150)


def olcu(pg):
    """(sayfa altı, açıklama kutusunun üstü) — görünür alan 844 px."""
    return pg.evaluate("[document.querySelector('#page').getBoundingClientRect().bottom, (document.querySelector('#page .exp') || {getBoundingClientRect: () => ({top: 9999})}).getBoundingClientRect().top]")


def aday_sec(b, scheme, kod, d, tipler, dogru):
    """Açıklamasıyla birlikte ekrana sığan soruyu, yoksa açıklamanın başı görünen en kısa soruyu seçer."""
    qs = deneme(kod, d)
    adaylar = [i for i, q in enumerate(qs) if q['tip'] in tipler and i >= 3]
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1, is_mobile=True, has_touch=True, color_scheme=scheme, locale='tr-TR')
    pg = ctx.new_page()
    en_iyi = None
    try:
        for i in adaylar[:20]:
            hazirla(pg, {kod: (d, i, dogru)})
            soruya_git(pg, kod, d, i)
            alt, exp = olcu(pg)
            if alt <= 836:
                return i
            if exp <= 780 and (en_iyi is None or exp < en_iyi[0]):
                en_iyi = (exp, i)
    finally:
        ctx.close()
    if en_iyi:
        return en_iyi[1]
    raise SystemExit(f'{kod}: uygun aday soru bulunamadı')


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True, args=['--no-sandbox'])
    RAW.mkdir(parents=True, exist_ok=True)
    i_fm = aday_sec(b, 'light', 'finansal', 21, {'Yevmiye kaydı'}, True)
    i_spk = aday_sec(b, 'light', 'spk', 4, {'Vaka', 'Süre-sayı', 'Kavram'}, False)
    i_huk = aday_sec(b, 'dark', 'hukuk', 7, {'Vaka', 'Süre-sayı'}, True)
    hedef = {'finansal': (21, i_fm, True), 'spk': (4, i_spk, False), 'hukuk': (7, i_huk, True)}
    for scheme in ('light', 'dark'):
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True, color_scheme=scheme, locale='tr-TR')
        pg = ctx.new_page(); hazirla(pg, hedef)
        if scheme == 'light':
            pg.evaluate("location.hash='dersler'"); pg.wait_for_timeout(250); pg.evaluate('window.scrollTo(0,0)')
            pg.screenshot(path=str(RAW / '1_dersler.png'))
            pg.evaluate("location.hash='finansal/denemeler'"); pg.wait_for_timeout(300)
            pg.evaluate("window.scrollTo(0, document.querySelector('#grid .bas').getBoundingClientRect().top + scrollY - 12)"); pg.wait_for_timeout(150)
            pg.screenshot(path=str(RAW / '2_testler.png'))
            soruya_git(pg, 'finansal', 21, i_fm); pg.screenshot(path=str(RAW / '3_deneme.png'))
            soruya_git(pg, 'spk', 4, i_spk)
            # "Çözümü anladın mı?" çubuğu ekrana tam girsin
            pg.evaluate("(() => { const a = document.querySelector('#page .anla'); if (a) { const r = a.getBoundingClientRect(); if (r.bottom > innerHeight - 12) window.scrollTo(0, document.getElementById('page').getBoundingClientRect().top + scrollY - 10); } })()")
            pg.wait_for_timeout(150); pg.screenshot(path=str(RAW / '4_yanlis.png'))
            pg.evaluate("location.hash='finansal/istatistik'"); pg.wait_for_timeout(350)
            pg.click('#itablo details:nth-of-type(3) summary'); pg.wait_for_timeout(150)
            pg.evaluate("window.scrollTo(0, document.getElementById('oncelik').getBoundingClientRect().top + scrollY - 150)"); pg.wait_for_timeout(150)
            pg.screenshot(path=str(RAW / '5_istatistik.png'))
            pg.evaluate("location.hash='vergi/hap'"); pg.wait_for_timeout(350); pg.evaluate('window.scrollTo(0,0)')
            pg.screenshot(path=str(RAW / '6_hap.png'))
            pg.evaluate("location.hash='meslek/analiz'"); pg.wait_for_timeout(350)
            pg.evaluate("window.scrollTo(0, document.getElementById('dist').getBoundingClientRect().top + scrollY - 150)"); pg.wait_for_timeout(150)
            pg.screenshot(path=str(RAW / '7_analiz.png'))
        else:
            soruya_git(pg, 'hukuk', 7, i_huk); pg.screenshot(path=str(RAW / '8_karanlik.png'))
        ctx.close()
    b.close()
print('ham görüntüler hazır:', i_fm, i_spk, i_huk)
