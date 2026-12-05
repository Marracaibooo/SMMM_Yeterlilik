"""Hukuk — 1000 soru (50 deneme × 20). Çalıştırma: python3 tools/smmm/hukuk.py [--yaz]"""
import random, pathlib, sys, json, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import motor
import hukuk_sablon as H
from paketle import yaz

KOK = pathlib.Path(__file__).resolve().parent
SEED = 20261205

SIRA = ['Ticaret Hukuku', 'Borçlar Hukuku', 'İş Hukuku', 'Sosyal Güvenlik', 'İdari Yargılama']
KOTA = {'Ticaret Hukuku': 180, 'Borçlar Hukuku': 200, 'İş Hukuku': 200, 'Sosyal Güvenlik': 230, 'İdari Yargılama': 190}
PAST = {'Ticaret Hukuku': 7, 'Borçlar Hukuku': 8, 'İş Hukuku': 8, 'Sosyal Güvenlik': 10, 'İdari Yargılama': 7}
VARSAYILAN = {'Ticaret Hukuku': 'Ticaret hukuku ile ilgili', 'Borçlar Hukuku': 'Borçlar hukuku ile ilgili', 'İş Hukuku': 'İş hukuku ile ilgili',
              'Sosyal Güvenlik': 'Sosyal güvenlik hukuku ile ilgili', 'İdari Yargılama': 'İdari yargılama hukuku ile ilgili'}


def _vaka(grup, w):
    return [(ad, w) for ad in grup]


BICIM = {
    'Ticaret Hukuku': [('y5', 1.6), ('d5', 0.7), ('oncul', 0.9), ('kume', 0.75), ('sayi', 1.5)] + _vaka(H.TICARET, 0.24),
    'Borçlar Hukuku': [('y5', 1.6), ('d5', 0.7), ('oncul', 0.9), ('kume', 0.5), ('tanim', 0.25), ('sayi', 1.3)] + _vaka(H.BORCLAR, 0.3),
    'İş Hukuku': [('y5', 1.5), ('d5', 0.6), ('oncul', 0.8), ('kume', 0.35), ('sayi', 1.4)] + _vaka(H.IS, 0.19),
    'Sosyal Güvenlik': [('y5', 1.7), ('d5', 0.7), ('oncul', 0.9), ('kume', 0.85), ('sayi', 1.3)] + _vaka(H.SG, 0.42),
    'İdari Yargılama': [('y5', 1.5), ('d5', 0.6), ('oncul', 0.8), ('kume', 0.4), ('sayi', 1.5)] + _vaka(H.IYUK, 0.33),
}


def uret():
    rng = random.Random(SEED)
    metin = '\n\n'.join((KOK / 'banka' / f).read_text(encoding='utf-8') for f in ('hukuk_1.txt', 'hukuk_2.txt'))
    facts, items = motor.oku_banka(metin, 'hk')
    kurucu = motor.Kurucu(facts, items, rng, kaynak_varsayilan=VARSAYILAN)
    satirlar = motor.plan(KOTA, rng=rng)
    tum = motor.uret(kurucu, satirlar, BICIM, H.OZEL, rng)
    return motor.temizle(tum), facts, items


ANALIZ = KOK / 'analiz_hukuk.html'


def meta():
    return {
        'kod': 'hukuk', 'ad': 'Hukuk', 'kisa': 'Hukuk', 'oturum': 1, 'sira_no': 3,
        'alt': '2026 test sınavlarının tarzında · ticaret, borçlar, iş, sosyal güvenlik ve idari yargılama · 50 deneme × 20 soru · 4 yanlış 1 doğruyu götürür',
        'soru': 1000, 'deneme': 50, 'kAd': 'bölümler', 'sira': SIRA, 'past': PAST, 'pastN': 40,
        'pastEtiket': '2026/1 + 2026/2 (40 soru)', 'tipler': ['Kavram', 'Süre-sayı', 'Öncüllü', 'Vaka'],
        'tipNot': '2026/1 ve 2026/2 Hukuk testlerinde soruların çoğu "hangisi değildir/yanlıştır" türünde kavram ve süre-sayı sorusuydu; vaka tipi az ve kısaydı. '
                  'Bu sette süre ve tutar hesabı gerektiren vaka soruları artırılarak zorluk yükseltildi.',
        'not': 'Her deneme 2026 testlerindeki dağılıma göre ticaret (TTK), borçlar (TBK), iş (4857 ve 1475 md. 14), sosyal güvenlik (5510) ve idari yargılama (İYUK) '
               'sorularından oluşur. Tarih sorularında süre, başlangıç gününü izleyen günden işler; İYUK sorularında son gün hafta sonuna rastlarsa ilk iş gününe uzar. '
               'Kanuni faiz oranı gibi değişken değerler soruda varsayım olarak verilir; prim oranları ve idari para cezası tutarları sorulmaz. '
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
        json.dump(qs, open('/tmp/hukuk_onizleme.json', 'w'), ensure_ascii=False, indent=1)
