"""Meslek Hukuku — 1000 soru (50 deneme × 20). Çalıştırma: python3 tools/smmm/meslek.py [--yaz]"""
import random, pathlib, sys, json, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import motor
import meslek_sablon as M
from paketle import yaz

KOK = pathlib.Path(__file__).resolve().parent
SEED = 20261206

SIRA = ['Meslek ve Ruhsat', 'Oda ve Birlik', 'Çalışma Esasları', 'Disiplin', 'Etik İlkeler', 'Haksız Rekabet ve Reklam', 'Staj, Sınav ve SMG']
KOTA = {'Meslek ve Ruhsat': 90, 'Oda ve Birlik': 230, 'Çalışma Esasları': 170, 'Disiplin': 140, 'Etik İlkeler': 140,
        'Haksız Rekabet ve Reklam': 100, 'Staj, Sınav ve SMG': 130}
PAST = {'Meslek ve Ruhsat': 2, 'Oda ve Birlik': 11, 'Çalışma Esasları': 7, 'Disiplin': 5, 'Etik İlkeler': 6, 'Haksız Rekabet ve Reklam': 4,
        'Staj, Sınav ve SMG': 5}
VARSAYILAN = {'Meslek ve Ruhsat': 'Muhasebecilik ve mali müşavirlik mesleği ile ilgili', 'Oda ve Birlik': 'Meslek odaları ve TÜRMOB ile ilgili',
              'Çalışma Esasları': 'Meslek mensuplarının çalışma usul ve esasları ile ilgili', 'Disiplin': 'Disiplin hükümleri ile ilgili',
              'Etik İlkeler': 'Meslek etiği ile ilgili', 'Haksız Rekabet ve Reklam': 'Haksız rekabet ve reklam yasağı ile ilgili',
              'Staj, Sınav ve SMG': 'Staj, sınav ve sürekli mesleki geliştirme ile ilgili'}


def _w(sozluk, w):
    return [(ad, w[ad]) for ad in sozluk]


BICIM = {
    'Meslek ve Ruhsat': [('y5', 1.2), ('d5', 0.5), ('oncul', 0.7), ('kume', 1.0), ('sayi', 1.1), ('m_sure_ruhsat', 0.35)],
    'Oda ve Birlik': [('y5', 1.0), ('d5', 0.45), ('oncul', 0.6), ('kume', 0.9), ('sayi', 1.3)] + _w(M.ODA, {
        'm_oda_yk': 0.15, 'm_gk_yeter': 0.25, 'm_oda_dk': 0.15, 'm_secilme': 0.15, 'm_delege': 0.15, 'm_birlik_pay': 0.2,
        'm_kurul_bilesim': 0.1, 'm_sure_oda': 0.1}),
    'Çalışma Esasları': [('y5', 1.3), ('d5', 0.55), ('oncul', 0.7), ('kume', 0.8), ('sayi', 1.0), ('m_sure_calisma', 0.45)],
    'Disiplin': [('y5', 1.1), ('d5', 0.45), ('oncul', 0.6), ('kume', 0.8), ('tanim', 0.25), ('sayi', 0.8),
                 ('m_ceza', 0.45), ('m_tekerrur', 0.4), ('m_sure_disiplin', 0.3)],
    'Etik İlkeler': [('y5', 1.3), ('d5', 0.6), ('oncul', 1.1), ('kume', 1.3), ('tanim', 0.55)],
    'Haksız Rekabet ve Reklam': [('y5', 1.4), ('d5', 0.6), ('oncul', 0.8), ('kume', 1.0), ('sayi', 0.35)],
    'Staj, Sınav ve SMG': [('y5', 1.0), ('d5', 0.4), ('oncul', 0.6), ('kume', 0.3), ('tanim', 0.35), ('sayi', 1.6),
                           ('m_sinav_ort', 0.3), ('m_smg', 0.3), ('m_staj_sure', 0.15), ('m_sure_sinav', 0.2)],
}


def uret():
    rng = random.Random(SEED)
    metin = '\n\n'.join((KOK / 'banka' / f).read_text(encoding='utf-8') for f in ('meslek_1.txt', 'meslek_2.txt'))
    facts, items = motor.oku_banka(metin, 'mh')
    kurucu = motor.Kurucu(facts, items, rng, kaynak_varsayilan=VARSAYILAN)
    satirlar = motor.plan(KOTA, rng=rng)
    tum = motor.uret(kurucu, satirlar, BICIM, M.OZEL, rng)
    return motor.temizle(tum), facts, items


ANALIZ = KOK / 'analiz_meslek.html'


def meta():
    return {
        'kod': 'meslek', 'ad': 'Meslek Hukuku', 'kisa': 'Meslek Hukuku', 'oturum': 2, 'sira_no': 8,
        'alt': '2026 test sınavlarının tarzında · 3568 sayılı Kanun ve TÜRMOB yönetmelikleri, etik, disiplin, staj ve sınav · 50 deneme × 20 soru · 4 yanlış 1 doğruyu götürür',
        'soru': 1000, 'deneme': 50, 'kAd': 'bölümler', 'sira': SIRA, 'past': PAST, 'pastN': 40,
        'pastEtiket': '2026/1 + 2026/2 (40 soru)', 'tipler': ['Kavram', 'Süre-sayı', 'Öncüllü', 'Vaka'],
        'tipNot': '2026/1 ve 2026/2 Meslek Hukuku testlerinde soruların yarısı "hangisi değildir/yanlıştır" türünde liste sorusu, üçte biri süre-sayı sorusuydu; '
                  'bu sette ayrıca oda kurulu sayıları, disiplin cezası ve tekerrür, sınav ortalaması, sürekli eğitim kredisi ve süre hesabı içeren vaka soruları var.',
        'not': 'Her deneme 2026 testlerindeki dağılıma göre 3568 sayılı Kanun ve meslek şartları, odalar ve TÜRMOB, çalışma usul ve esasları ile ücret, disiplin, '
               'etik ilkeler, haksız rekabet ve reklam yasağı ile staj, sınav ve sürekli mesleki geliştirme sorularından oluşur. Mevzuat 24.02.2025 ve 14.01.2026 '
               'yönetmelik değişiklikleriyle günceldir. Tarih sorularında süre olay veya tebliğ gününü izleyen günden işler. '
               'Puan: net = doğru − yanlış ÷ 4, puan = net × 5.',
        'mevzuat': '01.12.2026',
        'analiz': ANALIZ.read_text(encoding='utf-8'),
    }


if __name__ == '__main__':
    qs, facts, items = uret()
    h, harf, tekrar = motor.denetle(qs)
    print('fakt', len(facts), 'öğe', len(items), 'soru', len(qs), 'hata', h[:5], 'harf', dict(sorted(harf.items())), 'aynı soru', tekrar)
    print('tip', collections.Counter(q['tip'] for q in qs))
    print('grup', collections.Counter(q['k'] for q in qs))
    for k in SIRA:
        print(' ', k, collections.Counter(q['tip'] for q in qs if q['k'] == k))
    if '--yaz' in sys.argv:
        yaz(meta(), qs)
    else:
        json.dump(qs, open('/tmp/meslek_onizleme.json', 'w'), ensure_ascii=False, indent=1)
