"""Finansal Tablolar ve Analizi — 1000 soru (50 deneme × 20). Çalıştırma: python3 tools/smmm/fta.py [--yaz]"""
import random, pathlib, sys, json, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import motor
import fta_sablon as T
from muhasebe import Havuz
from paketle import yaz

KOK = pathlib.Path(__file__).resolve().parent
SEED = 20261204

SIRA = ['Likidite oranları', 'Faaliyet oranları', 'Finansal yapı oranları', 'Kârlılık oranları', 'Dikey analiz', 'Yatay ve trend analizi', 'Nakit akış ve fon akım', 'Finansal tablolar']
KOTA = {'Likidite oranları': 160, 'Faaliyet oranları': 230, 'Finansal yapı oranları': 80, 'Kârlılık oranları': 120, 'Dikey analiz': 130, 'Yatay ve trend analizi': 170,
        'Nakit akış ve fon akım': 60, 'Finansal tablolar': 50}
PAST = {'Likidite oranları': 7, 'Faaliyet oranları': 10, 'Finansal yapı oranları': 1, 'Kârlılık oranları': 4, 'Dikey analiz': 6, 'Yatay ve trend analizi': 9,
        'Nakit akış ve fon akım': 1, 'Finansal tablolar': 2}

HAVUZ = {'f_lik': Havuz(T.LIKIDITE), 'f_faal': Havuz(T.FAALIYET), 'f_yapi': Havuz(T.YAPI), 'f_kar': Havuz(T.KARLILIK), 'f_dikey': Havuz(T.DIKEY),
         'f_yatay': Havuz(T.YATAY), 'f_nakit': Havuz(T.NAKIT)}

BICIM = {
    'Likidite oranları': [('y5', 0.8), ('d5', 0.3), ('oncul', 0.5), ('kume', 0.3), ('f_lik', 7.0)],
    'Faaliyet oranları': [('y5', 0.8), ('d5', 0.3), ('oncul', 0.5), ('kume', 0.3), ('f_faal', 8.0)],
    'Finansal yapı oranları': [('y5', 1.0), ('d5', 0.4), ('oncul', 0.5), ('kume', 0.4), ('f_yapi', 5.0)],
    'Kârlılık oranları': [('y5', 0.8), ('d5', 0.3), ('oncul', 0.4), ('kume', 0.3), ('f_kar', 6.0)],
    'Dikey analiz': [('y5', 0.6), ('d5', 0.2), ('oncul', 0.3), ('f_dikey', 7.0)],
    'Yatay ve trend analizi': [('y5', 0.6), ('d5', 0.2), ('oncul', 0.3), ('f_yatay', 7.5)],
    'Nakit akış ve fon akım': [('y5', 1.2), ('d5', 0.5), ('oncul', 0.6), ('kume', 0.8), ('f_nakit', 4.0)],
    'Finansal tablolar': [('y5', 2.2), ('d5', 1.0), ('oncul', 1.2), ('kume', 1.2), ('tanim', 1.0)],
}


def uret():
    rng = random.Random(SEED)
    facts, items = motor.oku_banka((KOK / 'banka' / 'fta_1.txt').read_text(encoding='utf-8'), 'ft')
    kurucu = motor.Kurucu(facts, items, rng, kaynak_varsayilan='Finansal tablolar ve analiz ile ilgili')
    satirlar = motor.plan(KOTA, rng=rng)
    tum = motor.uret(kurucu, satirlar, BICIM, HAVUZ, rng)
    for q in tum:
        if q['tip'] == 'Süre-sayı':
            q['tip'] = 'Kavram'
    return motor.temizle(tum), facts, items


ANALIZ = KOK / 'analiz_fta.html'


def meta():
    return {
        'kod': 'fta', 'ad': 'Finansal Tablolar ve Analizi', 'kisa': 'Finansal Tablolar', 'oturum': 2, 'sira_no': 5,
        'alt': '2026 test sınavlarının tarzında · oran, dikey, yatay ve trend analizi, nakit akışı · 50 deneme × 20 soru · 4 yanlış 1 doğruyu götürür',
        'soru': 1000, 'deneme': 50, 'kAd': 'bölümler', 'sira': SIRA, 'past': PAST, 'pastN': 40,
        'pastEtiket': '2026/1 + 2026/2 (40 soru)', 'tipler': ['Hesaplama', 'Kavram', 'Öncüllü'],
        'tipNot': '2026/1 ve 2026/2 Finansal Tablolar ve Analizi testlerinde soruların neredeyse tamamı ortak bir veri setine dayanan hesaplamalardı (cari ve likidite oranı, '
                  'devir hızı ve süreleri, kârlılık oranları, dikey yüzdeler, yatay değişim ve trend yüzdeleri, satışlardan nakit girişi). Kavram soruları TMS 1 ile sınırlı kaldı.',
        'not': 'Her deneme 2026 testlerindeki dağılıma göre likidite, faaliyet, finansal yapı ve kârlılık oranları ile dikey, yatay ve trend analizi, nakit akış ve '
               'finansal tablolar sorularından oluşur. Yıl 360 gün, üç aylık dönem 90 gün kabul edilir; ortalama tutarlar dönem başı ve sonu ortalamasıdır. '
               'Her hesaplama sorusunda veriler farklıdır ve çözüm açıklamada adım adım verilir. Puan: net = doğru − yanlış ÷ 4, puan = net × 5.',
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
        json.dump(qs, open('/tmp/fta_onizleme.json', 'w'), ensure_ascii=False, indent=1)
