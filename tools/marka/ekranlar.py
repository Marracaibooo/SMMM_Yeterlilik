"""Ham ekran görüntülerini (1170x2532, tools/marka/yakala.py ile tools/marka/.ham/ içine alınır) mağaza çerçevelerine
yerleştirir. yakala.py ile aynı HTTP sunucusu (8765, depo kökünün üstü) açık olmalı."""
import os, pathlib, urllib.parse
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = f'/{ROOT.name}/tools/marka/.ham'  # sunucu köküne göre ham görüntü klasörü
CHROME = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None  # yoksa Playwright'ın Chromium'u
EKRAN = [
    ('1_dersler', '8 DERS · 8.000 SORU', "SMMM yeterlilik sınavının tüm dersleri tek uygulamada; internetsiz", 0),
    ('2_testler', 'ÖNCE KONU, SONRA DENEME', "Her derste 32 konu testi ve sınav dağılımında 18 deneme sınavı", 0),
    ('3_deneme', 'ÇIKMIŞ SORU TARZINDA', 'Yevmiye, hesaplama, öncüllü ve vaka soruları; süre tutma ve net hesabı', 0),
    ('4_yanlis', 'GEREKÇELİ ÇÖZÜM', 'Doğru cevap ve dayanağı; anlamadıysan baştan, sade bir dille anlatılır', 0),
    ('5_istatistik', 'GÜÇLÜ VE ZAYIF KONULARIN', 'Bölüm ve konu bazında başarı tablosu; zayıf konuyu tek dokunuşla çalış', 0),
    ('6_hap', 'SINAV ÖNCESİ HAP BİLGİ', 'Her bölüm için süreler, oranlar, formüller ve sık düşülen tuzaklar', 0),
    ('7_analiz', 'ÇIKMIŞ SINAV ANALİZİ', '2026 testlerinin konu dağılımı ve soru bankasıyla karşılaştırması', 0),
    ('8_karanlik', 'İNTERNETSİZ ÇALIŞIR', 'Hesap yok, reklam yok, karanlık mod var. İlerlemen yalnızca cihazında.', 1),
]
BOYUT = [('store/app-store/ekran-6.9in', 1320, 2868), ('store/app-store/ekran-6.5in', 1284, 2778), ('store/google-play/ekran', 1080, 1920)]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True, args=['--no-sandbox'])
    for klasor, w, h in BOYUT:
        (ROOT / klasor).mkdir(parents=True, exist_ok=True)
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=1)
        for i, (ad, t, s, dark) in enumerate(EKRAN, start=1):
            qs = urllib.parse.urlencode({'img': f'{RAW}/{ad}.png', 't': t, 's': s, 'dark': dark})
            pg.goto(f'http://localhost:8765/{ROOT.name}/tools/marka/cerceve.html?{qs}')
            pg.wait_for_selector('body[data-ready="1"]')
            pg.screenshot(path=str(ROOT / klasor / f'{i:02d}-{ad.split("_", 1)[1]}.png'))
        pg.close(); print('tamam', klasor)
    b.close()
