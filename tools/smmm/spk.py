"""SPK Mevzuatı (Sermaye Piyasası Mevzuatı) — 1000 soru (50 deneme × 20). Çalıştırma: python3 tools/smmm/spk.py [--yaz]"""
import random, pathlib, sys, json, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import motor
import spk_sablon as S
from paketle import yaz

KOK = pathlib.Path(__file__).resolve().parent
SEED = 20261207

SIRA = ['İhraç ve Halka Arz', 'Halka Açık Ortaklıklar', 'Kamuyu Aydınlatma', 'Yatırım Kuruluşları', 'Kolektif Yatırım Kuruluşları', 'Piyasa Kurumları',
        'Denetim, Tedbirler ve Yaptırımlar']
KOTA = {'İhraç ve Halka Arz': 180, 'Halka Açık Ortaklıklar': 200, 'Kamuyu Aydınlatma': 60, 'Yatırım Kuruluşları': 110,
        'Kolektif Yatırım Kuruluşları': 150, 'Piyasa Kurumları': 130, 'Denetim, Tedbirler ve Yaptırımlar': 170}
PAST = {'İhraç ve Halka Arz': 7, 'Halka Açık Ortaklıklar': 7, 'Kamuyu Aydınlatma': 1, 'Yatırım Kuruluşları': 3, 'Kolektif Yatırım Kuruluşları': 6,
        'Piyasa Kurumları': 6, 'Denetim, Tedbirler ve Yaptırımlar': 10}
VARSAYILAN = {'İhraç ve Halka Arz': 'Sermaye piyasası araçlarının ihracı ve halka arzı ile ilgili',
              'Halka Açık Ortaklıklar': 'Halka açık ortaklıklar ile ilgili',
              'Kamuyu Aydınlatma': 'Kamuyu aydınlatma yükümlülükleri ile ilgili',
              'Yatırım Kuruluşları': 'Yatırım kuruluşları ve yatırım hizmetleri ile ilgili',
              'Kolektif Yatırım Kuruluşları': 'Kolektif yatırım kuruluşları ile ilgili',
              'Piyasa Kurumları': 'Sermaye piyasası kurumları ile ilgili',
              'Denetim, Tedbirler ve Yaptırımlar': 'Kurulun denetim, tedbir ve yaptırım yetkileri ile ilgili'}


def _w(sozluk, w):
    return [(ad, w[ad]) for ad in sozluk]


BICIM = {
    'İhraç ve Halka Arz': [('y5', 1.1), ('d5', 0.45), ('oncul', 0.85), ('kume', 0.75), ('tanim', 0.35), ('sayi', 1.15)],
    'Halka Açık Ortaklıklar': [('y5', 1.0), ('d5', 0.42), ('oncul', 0.75), ('kume', 0.4), ('tanim', 0.15), ('sayi', 1.1)] + _w(S.HAO, {
        's_bagimsiz': 0.15, 's_pat': 0.28, 's_kar_avans': 0.2, 's_gk_ilan': 0.16, 's_cikarma': 0.16}),
    'Kamuyu Aydınlatma': [('y5', 1.1), ('d5', 0.45), ('oncul', 0.8), ('tanim', 0.25), ('sayi', 0.7), ('s_fin_rapor', 0.45)],
    'Yatırım Kuruluşları': [('y5', 1.05), ('d5', 0.42), ('oncul', 0.75), ('kume', 0.65), ('tanim', 0.3), ('sayi', 0.65), ('s_uygunluk', 0.3)],
    'Kolektif Yatırım Kuruluşları': [('y5', 1.05), ('d5', 0.42), ('oncul', 0.75), ('kume', 0.5), ('tanim', 0.3), ('sayi', 1.0), ('s_para_piyasasi', 0.25)],
    'Piyasa Kurumları': [('y5', 1.05), ('d5', 0.42), ('oncul', 0.75), ('kume', 0.55), ('tanim', 0.35), ('sayi', 0.7), ('s_ytm', 0.32)],
    'Denetim, Tedbirler ve Yaptırımlar': [('y5', 1.05), ('d5', 0.42), ('oncul', 0.75), ('kume', 0.5), ('tanim', 0.3), ('sayi', 1.0)] + _w(S.YAPTIRIM, {
        's_ceza': 0.3, 's_suc': 0.45}),
}


def uret():
    rng = random.Random(SEED)
    metin = '\n\n'.join((KOK / 'banka' / f).read_text(encoding='utf-8') for f in ('spk_1.txt', 'spk_2.txt'))
    facts, items = motor.oku_banka(metin, 'sp')
    kurucu = motor.Kurucu(facts, items, rng, kaynak_varsayilan=VARSAYILAN)
    satirlar = motor.plan(KOTA, rng=rng)
    tum = motor.uret(kurucu, satirlar, BICIM, S.OZEL, rng)
    return motor.temizle(tum), facts, items, kurucu


ANALIZ = KOK / 'analiz_spk.html'


def meta():
    return {
        'kod': 'spk', 'ad': 'Sermaye Piyasası Mevzuatı', 'kisa': 'SPK Mevzuatı', 'oturum': 1, 'sira_no': 4,
        'alt': '2026 test sınavlarının tarzında · 6362 sayılı SPKn ve SPK tebliğleri: ihraç, halka açık ortaklıklar, yatırım kuruluşları, fonlar, piyasa kurumları, '
               'yaptırımlar · 50 deneme × 20 soru · 4 yanlış 1 doğruyu götürür',
        'soru': 1000, 'deneme': 50, 'kAd': 'bölümler', 'sira': SIRA, 'past': PAST, 'pastN': 40,
        'pastEtiket': '2026/1 + 2026/2 (40 soru)', 'tipler': ['Kavram', 'Süre-sayı', 'Öncüllü', 'Vaka'],
        'tipNot': '2026/1 ve 2026/2 SPK Mevzuatı testlerinde soruların yarıdan fazlası "hangisi yanlıştır/değildir" türünde kavram sorusu, yaklaşık dörtte biri '
                  'süre-oran sorusuydu; bu sette ayrıca bağımsız üye sayısı, pay alım teklifi fiyatı, kâr payı avansı sınırı, genel kurul ilanı ve finansal rapor '
                  'süreleri, suç türü tespiti ve tazmin kapsamı gibi vaka soruları var.',
        'not': 'Her deneme 2026 testlerindeki dağılıma göre ihraç ve halka arz, halka açık ortaklıklar, kamuyu aydınlatma, yatırım kuruluşları, kolektif yatırım '
               'kuruluşları, piyasa kurumları ile Kurulun denetim, tedbir ve yaptırımlarına ilişkin sorulardan oluşur. Mevzuat 6362 sayılı Kanun\'un güncel metni '
               've ilgili tebliğlerle günceldir; her yıl yeniden değerleme oranında güncellenen parasal sınırlar ve 2026\'da ilke kararıyla değişen pay sahipliği '
               'açıklama eşikleri soru dışında bırakılmıştır. Puan: net = doğru − yanlış ÷ 4, puan = net × 5.',
        'mevzuat': '02.12.2026',
        'analiz': ANALIZ.read_text(encoding='utf-8'),
    }


if __name__ == '__main__':
    qs, facts, items, kurucu = uret()
    h, harf, tekrar = motor.denetle(qs)
    print('fakt', len(facts), 'öğe', len(items), 'soru', len(qs), 'hata', h[:5], 'harf', dict(sorted(harf.items())), 'aynı soru', tekrar)
    print('tip', collections.Counter(q['tip'] for q in qs))
    print('grup', collections.Counter(q['k'] for q in qs))
    for k in SIRA:
        print(' ', k, collections.Counter(q['tip'] for q in qs if q['k'] == k))
    kul = [kurucu.kullanim[f.id] for f in facts]
    print('fakt kullanım ort', round(sum(kul) / len(kul), 2), 'max', max(kul), 'hiç', sum(1 for x in kul if x == 0))
    if '--yaz' in sys.argv:
        yaz(meta(), qs)
    else:
        pathlib.Path('/tmp/spk_onizleme.json').write_text(json.dumps(qs, ensure_ascii=False, indent=1), encoding='utf-8')
