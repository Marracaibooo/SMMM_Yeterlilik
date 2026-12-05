"""Ders paketleri: soru listesi + meta → src/dersler/<kod>.json
Kullanım: python3 tools/smmm/paketle.py vergi   (soruları tools/soru-uretici/out/questions.json'dan alır)"""
import json, sys, pathlib
KOK = pathlib.Path(__file__).resolve().parents[2]

def yaz(meta, sorular):
    assert len(sorular) == meta['soru'], (len(sorular), meta['soru'])
    assert len({q['id'] for q in sorular}) == len(sorular)
    for q in sorular:
        assert len(q['o']) == 5 and len(set(q['o'])) == 5 and 0 <= q['a'] < 5, q['id']
    hedef = KOK / 'src' / 'dersler' / f"{meta['kod']}.json"
    hedef.write_text(json.dumps({'meta': meta, 'q': sorular}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('yazıldı', hedef.relative_to(KOK), len(sorular), 'soru')

def vergi():
    q = json.loads((KOK / 'tools/soru-uretici/out/questions.json').read_text(encoding='utf-8'))
    meta = {
        'kod': 'vergi', 'ad': 'Vergi Mevzuatı ve Uygulaması', 'kisa': 'Vergi Mevzuatı', 'oturum': 2, 'sira_no': 7,
        'alt': 'Zor seviye · çıkmış sorulara göre çok adımlı hesaplar · 50 deneme × 20 soru, karışık sıra · 4 yanlış 1 doğruyu götürür',
        'soru': 1000, 'deneme': 50, 'kAd': 'kanunlar',
        'sira': ['KVK', 'GVK', 'KDV', 'VUK', '6183', 'ÖTV', 'Damga', 'VİVK', 'Emlak', 'MTV'],
        'past': {'KVK': 9, 'GVK': 8, 'KDV': 7, 'VUK': 6, '6183': 4, 'ÖTV': 2, 'Damga': 1, 'VİVK': 1, 'Emlak': 1, 'MTV': 1},
        'pastN': 40, 'pastEtiket': '2026/1 + 2026/2 (40 soru)',
        'tipler': ['Hesaplama', 'Kavram', 'Süre-oran'],
        'tipNot': '2026/1 ve 2026/2 testlerindeki 40 sorunun konu listesine göre yaklaşık: hesaplama %27, kavram %55, süre-oran %18.',
        'not': 'Her deneme, 2026/1 ve 2026/2 test sınavlarındaki kanun dağılımına göre 20 sorudan oluşur; sorular karışık sıradadır, aynı kanundan iki soru art arda gelmez ve bir ifade ya da hesap kalıbı aynı denemede iki kez kullanılmaz. Puan sınavdaki gibi hesaplanır: net = doğru − yanlış ÷ 4, puan = net × 5. İlerlemen yalnızca bu cihazda saklanır.',
        'mevzuat': '27.11.2026',
        'analiz': (KOK / 'tools/smmm/analiz_vergi.html').read_text(encoding='utf-8'),
    }
    yaz(meta, q)

if __name__ == '__main__':
    {'vergi': vergi}[sys.argv[1]]()
