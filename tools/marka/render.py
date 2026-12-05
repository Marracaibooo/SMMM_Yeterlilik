"""Marka görsellerini üretir. Kullanım: depo kökünü 8765 portunda sunan bir HTTP sunucusu
(python3 -m http.server 8765 --directory <depo-kökünün-üstü>) açıkken  python3 tools/marka/render.py"""
import os, sys, pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = f'http://localhost:8765/{ROOT.name}/tools/marka/marka.html'
CHROME = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None  # yoksa Playwright'ın Chromium'u
JOBS = [  # (mod, genişlik, yükseklik, çıktı, şeffaf)
    ('ios', 1024, 1024, 'assets/icon-only.png', False),
    ('fg', 1024, 1024, 'assets/icon-foreground.png', True),
    ('bg', 1024, 1024, 'assets/icon-background.png', False),
    ('splash', 2732, 2732, 'assets/splash.png', False),
    ('splash-dark', 2732, 2732, 'assets/splash-dark.png', False),
    ('ios', 512, 512, 'store/google-play/simge-512.png', False),
    ('feature', 1024, 500, 'store/google-play/one-cikan-gorsel-1024x500.png', False),
]
SECILI = sys.argv[1:]  # ör. python3 tools/marka/render.py feature  → yalnızca öne çıkan görsel
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True, args=['--no-sandbox'])
    for m, w, h, out, transp in JOBS:
        if SECILI and m not in SECILI:
            continue
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=1)
        pg.goto(f'{BASE}?m={m}'); pg.wait_for_selector('body[data-ready="1"]')
        dst = ROOT / out; dst.parent.mkdir(parents=True, exist_ok=True)
        pg.screenshot(path=str(dst), omit_background=transp)
        pg.close(); print('yazıldı', out)
    b.close()
