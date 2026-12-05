"""Maliyet Muhasebesi — 1000 soru (50 deneme × 20). Çalıştırma: python3 tools/smmm/maliyet.py [--yaz]"""
import random, pathlib, sys, json, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import motor
import mt_sablon as T
from muhasebe import Havuz
from paketle import yaz

KOK = pathlib.Path(__file__).resolve().parent
SEED = 20261203

SIRA = ['Temel kavramlar', 'Maliyet unsurları', 'Gider dağıtımı', 'Maliyet sistemleri', 'Standart maliyet', '7/A ve tablolar', 'Ortak ürünler ve kayıplar', 'Maliyet-hacim-kâr']
KOTA = {'Temel kavramlar': 90, 'Maliyet unsurları': 170, 'Gider dağıtımı': 100, 'Maliyet sistemleri': 160, 'Standart maliyet': 100, '7/A ve tablolar': 200,
        'Ortak ürünler ve kayıplar': 120, 'Maliyet-hacim-kâr': 60}
PAST = {'Temel kavramlar': 4, 'Maliyet unsurları': 7, 'Gider dağıtımı': 2, 'Maliyet sistemleri': 5, 'Standart maliyet': 3, '7/A ve tablolar': 12,
        'Ortak ürünler ve kayıplar': 6, 'Maliyet-hacim-kâr': 1}

HAVUZ = {'m_temel': Havuz(T.TEMEL), 'm_unsur': Havuz(T.UNSUR), 'm_dagitim': Havuz(T.DAGITIM), 'm_sistem': Havuz(T.SISTEM), 'm_std': Havuz(T.STANDART),
         'm_tablo': Havuz(T.TABLO), 'm_ortak': Havuz(T.ORTAK), 'm_mhk': Havuz(T.MHK)}

BICIM = {
    'Temel kavramlar': [('y5', 2.4), ('d5', 1.0), ('oncul', 1.2), ('tanim', 1.5), ('m_temel', 1.4)],
    'Maliyet unsurları': [('y5', 1.2), ('d5', 0.5), ('oncul', 0.6), ('kume', 0.8), ('m_unsur', 5.5)],
    'Gider dağıtımı': [('y5', 1.4), ('d5', 0.6), ('oncul', 0.7), ('m_dagitim', 4.5)],
    'Maliyet sistemleri': [('y5', 1.3), ('d5', 0.6), ('oncul', 0.7), ('m_sistem', 5.5)],
    'Standart maliyet': [('y5', 1.4), ('d5', 0.6), ('oncul', 0.7), ('m_std', 4.0)],
    '7/A ve tablolar': [('y5', 1.6), ('d5', 0.7), ('oncul', 0.8), ('kume', 1.0), ('tanim', 1.0), ('m_tablo', 6.0)],
    'Ortak ürünler ve kayıplar': [('y5', 1.2), ('d5', 0.5), ('oncul', 0.6), ('tanim', 1.0), ('m_ortak', 4.5)],
    'Maliyet-hacim-kâr': [('y5', 1.4), ('d5', 0.6), ('oncul', 0.7), ('kume', 0.8), ('m_mhk', 3.2)],
}


def uret():
    rng = random.Random(SEED)
    facts, items = motor.oku_banka((KOK / 'banka' / 'maliyet_1.txt').read_text(encoding='utf-8'), 'mt')
    kurucu = motor.Kurucu(facts, items, rng, kaynak_varsayilan='Maliyet muhasebesi ile ilgili')
    satirlar = motor.plan(KOTA, rng=rng)
    tum = motor.uret(kurucu, satirlar, BICIM, HAVUZ, rng)
    for q in tum:
        if q['tip'] == 'Süre-sayı':
            q['tip'] = 'Kavram'
    return motor.temizle(tum), facts, items


ANALIZ = KOK / 'analiz_maliyet.html'


def meta():
    return {
        'kod': 'maliyet', 'ad': 'Maliyet Muhasebesi', 'kisa': 'Maliyet', 'oturum': 1, 'sira_no': 2,
        'alt': '2026 test sınavlarının tarzında · maliyet hesaplamaları, 7/A kayıtları ve kavramlar · 50 deneme × 20 soru · 4 yanlış 1 doğruyu götürür',
        'soru': 1000, 'deneme': 50, 'kAd': 'bölümler', 'sira': SIRA, 'past': PAST, 'pastN': 40,
        'pastEtiket': '2026/1 + 2026/2 (40 soru)', 'tipler': ['Hesaplama', 'Kavram', 'Yevmiye kaydı', 'Öncüllü'],
        'tipNot': '2026/1 ve 2026/2 Maliyet Muhasebesi testlerinde soruların yaklaşık %60\'ı kısa hesaplamaydı (ortak maliyet dağıtımı, safha eşdeğer birimleri, '
                  'standart maliyet sapmaları, üretim ve satış maliyeti, yükleme oranları); kalanı 7/A hesapları, maliyet kavramları ve maliyet tablolarıyla ilgili '
                  '"doğru/yanlış ifade" sorularıydı.',
        'not': 'Her deneme 2026 testlerindeki dağılıma göre maliyet unsurları, gider dağıtımı, sipariş ve safha maliyeti, standart maliyet, 7/A ve maliyet tabloları, '
               'ortak ürünler ve maliyet-hacim-kâr sorularından oluşur. Hesaplama soruları her seferinde farklı verilerle üretilir; açıklamada çözüm adım adım verilir. '
               'Sorular karışık sıradadır. Puan: net = doğru − yanlış ÷ 4, puan = net × 5.',
        'mevzuat': '01.12.2026',
        'analiz': ANALIZ.read_text(encoding='utf-8'),
    }


if __name__ == '__main__':
    qs, facts, items = uret()
    h, harf, tekrar = motor.denetle(qs)
    print('fakt', len(facts), 'öğe', len(items), 'soru', len(qs), 'hata', h[:5], 'harf', dict(sorted(harf.items())), 'aynı soru', tekrar)
    print('tip', collections.Counter(q['tip'] for q in qs))
    print('grup', collections.Counter(q['k'] for q in qs))
    print('çıkmış benzeri', sum(1 for q in qs if q.get('c')))
    if '--yaz' in sys.argv:
        yaz(meta(), qs)
    else:
        json.dump(qs, open('/tmp/maliyet_onizleme.json', 'w'), ensure_ascii=False, indent=1)
