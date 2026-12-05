"""Finansal Muhasebe — 1000 soru (50 deneme × 20). Çalıştırma: python3 tools/smmm/finansal.py [--yaz]"""
import random, pathlib, sys, json, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import motor
import fm_sablon as F
from muhasebe import Havuz
from paketle import yaz

KOK = pathlib.Path(__file__).resolve().parent
SEED = 20261202

SIRA = ['Hazır değerler', 'Alacaklar', 'Stoklar', 'Duran varlıklar', 'Yabancı kaynaklar', 'Özkaynaklar', 'Dönem sonu', 'Kavramlar']
KOTA = {'Hazır değerler': 140, 'Alacaklar': 90, 'Stoklar': 190, 'Duran varlıklar': 190, 'Yabancı kaynaklar': 130, 'Özkaynaklar': 80,
        'Dönem sonu': 100, 'Kavramlar': 80}
PAST = {'Hazır değerler': 6, 'Alacaklar': 3, 'Stoklar': 8, 'Duran varlıklar': 9, 'Yabancı kaynaklar': 5, 'Özkaynaklar': 3, 'Dönem sonu': 6, 'Kavramlar': 0}

HAVUZ = {'j_hazir': Havuz(F.HAZIR), 'j_alacak': Havuz(F.ALACAK), 'j_stok': Havuz(F.STOK), 'j_duran': Havuz(F.DURAN),
         'j_yabanci': Havuz(F.YABANCI), 'j_ozkaynak': Havuz(F.OZKAYNAK), 'j_donem': Havuz(F.DONEM_SONU), 'j_gt': Havuz(F.GELIR_TABLOSU)}

BICIM = {
    'Hazır değerler': [('y5', 0.9), ('d5', 0.4), ('oncul', 0.5), ('kume', 0.3), ('tanim', 0.5), ('j_hazir', 7.0)],
    'Alacaklar': [('y5', 1.0), ('d5', 0.4), ('oncul', 0.6), ('tanim', 0.5), ('j_alacak', 6.0)],
    'Stoklar': [('y5', 1.0), ('d5', 0.5), ('oncul', 0.6), ('kume', 0.5), ('tanim', 0.4), ('j_stok', 7.5)],
    'Duran varlıklar': [('y5', 1.4), ('d5', 0.7), ('oncul', 0.8), ('tanim', 0.6), ('j_duran', 7.0)],
    'Yabancı kaynaklar': [('y5', 0.9), ('d5', 0.4), ('oncul', 0.5), ('kume', 0.3), ('tanim', 0.7), ('j_yabanci', 7.0)],
    'Özkaynaklar': [('y5', 1.0), ('d5', 0.5), ('oncul', 0.5), ('kume', 0.3), ('sayi', 0.6), ('j_ozkaynak', 5.0)],
    'Dönem sonu': [('y5', 0.7), ('d5', 0.3), ('oncul', 0.4), ('kume', 0.6), ('tanim', 0.4), ('j_donem', 6.0)],
    'Kavramlar': [('y5', 2.2), ('d5', 1.0), ('oncul', 1.2), ('kume', 0.6), ('tanim', 1.4), ('sayi', 0.4), ('j_gt', 2.4)],
}


def uret():
    rng = random.Random(SEED)
    metin = (KOK / 'banka' / 'finansal_1.txt').read_text(encoding='utf-8')
    facts, items = motor.oku_banka(metin, 'fm')
    kurucu = motor.Kurucu(facts, items, rng, kaynak_varsayilan='Finansal muhasebe ile ilgili')
    satirlar = motor.plan(KOTA, rng=rng)
    tum = motor.uret(kurucu, satirlar, BICIM, HAVUZ, rng)
    for q in tum:
        if q['tip'] == 'Süre-sayı':
            q['tip'] = 'Kavram'
    return motor.temizle(tum), facts, items


ANALIZ = KOK / 'analiz_finansal.html'


def meta():
    return {
        'kod': 'finansal', 'ad': 'Finansal Muhasebe', 'kisa': 'Finansal Muhasebe', 'oturum': 1, 'sira_no': 1,
        'alt': '2026 test sınavlarının tarzında · yevmiye kayıtları, dönem sonu işlemleri ve TMS · 50 deneme × 20 soru · 4 yanlış 1 doğruyu götürür',
        'soru': 1000, 'deneme': 50, 'kAd': 'bölümler', 'sira': SIRA, 'past': PAST, 'pastN': 40,
        'pastEtiket': '2026/1 + 2026/2 (40 soru)', 'tipler': ['Yevmiye kaydı', 'Hesaplama', 'Kavram', 'Öncüllü'],
        'tipNot': '2026/1 ve 2026/2 Finansal Muhasebe testlerinde soruların yaklaşık üçte ikisi yevmiye kaydı sorusuydu (doğru kayıt, borçlanan/alacaklanan hesap, '
                  'doğru ya da yanlış ifade, kullanılmayan hesap); kalanı kısa hesaplamalar (FIFO, net gerçekleşebilir değer, faiz tahakkuku, amortisman, SMM) ve '
                  'hesap sınıflandırması ile TMS kavramlarıydı. Bu bankadaki dağılım da buna göre kuruldu.',
        'not': 'Her deneme 2026 testlerindeki dağılıma göre hazır değerler, alacaklar, stoklar, duran varlıklar, yabancı kaynaklar, özkaynaklar ve dönem sonu '
               'işlemlerinden oluşur; her denemede birkaç kavram ve gelir tablosu sorusu da bulunur. Kayıtlar Tekdüzen Hesap Planı (7/A) ile yapılır; KDV oranı ve '
               'gerekli oranlar soruda verilir. Sorular karışık sıradadır; aynı işlem kalıbı aynı denemede iki kez kullanılmaz. Puan: net = doğru − yanlış ÷ 4, puan = net × 5.',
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
        json.dump(qs, open('/tmp/finansal_onizleme.json', 'w'), ensure_ascii=False, indent=1)
