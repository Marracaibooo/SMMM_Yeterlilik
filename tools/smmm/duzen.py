"""Testleri çalışma düzenine göre yeniden dizer; soru içerikleri değişmez.

Her ders 50 test × 20 soru:
  1–32   konu testleri: her test tek bir konu grubundan (bölümden) 20 soru; gruplar çalışma sırasıyla
  33–50  deneme sınavları: bütün bölümlerden, bankadaki (2026 testlerine göre kurulmuş) dağılımla 20 soru

Kurallar: bir testte aynı cevap/ifade iki kez geçmez (çakışma puanıyla en aza indirilir); denemede bir konudan en
fazla 3 soru ve aynı hesap kalıbı (rakamlar dışında aynı soru metni) bir kez; her testte doğru cevaplar A–E arasında
dengeli (sıralı sayısal şıklar ve "hepsi/hiçbiri" şıklı sorular yerinde kalır). Meta'ya test listesi (testler),
konu grupları (gruplar) ve hap bilgiler (hap, tools/smmm/hap/<kod>.txt) eklenir. Her soruya içerik özeti (h) yazılır:
soru kökü, şıklar (sırasız), doğru cevap ve açıklamadan hesaplanır; baştan anlatımlar (src/basit) bu özetle eşleşir,
soru değişirse anlatımı da yeniden üretilir.

Kullanım: python3 tools/smmm/duzen.py [kod ...]      (hepsi.py her üreticiden sonra çalıştırır; tekrar çalıştırmak
aynı sonucu verir)"""
import collections
import hashlib
import json
import math
import pathlib
import random
import re
import sys

KOK = pathlib.Path(__file__).resolve().parents[2]
DERS = KOK / 'src' / 'dersler'
HAP = pathlib.Path(__file__).resolve().parent / 'hap'
TEST, SORU, DENEME = 50, 20, 18
KONU_TEST = TEST - DENEME
HARF = 'ABCDE'


def tek(*adlar):
    return [(a, [a]) for a in adlar]


# (görünen ad, [bölüm anahtarları]) — çalışma sırasıyla
GRUPLAR = {
    'finansal': [
        ('Kavramlar ve gelir tablosu', ['Kavramlar']), ('Hazır değerler', ['Hazır değerler']),
        ('Alacaklar', ['Alacaklar']), ('Stoklar', ['Stoklar']), ('Duran varlıklar', ['Duran varlıklar']),
        ('Yabancı kaynaklar', ['Yabancı kaynaklar']), ('Özkaynaklar', ['Özkaynaklar']),
        ('Dönem sonu işlemleri', ['Dönem sonu']),
    ],
    'maliyet': [
        ('Temel kavramlar', ['Temel kavramlar']), ('Maliyet unsurları', ['Maliyet unsurları']),
        ('Gider dağıtımı', ['Gider dağıtımı']), ('Sipariş ve safha maliyeti', ['Maliyet sistemleri']),
        ('Standart maliyet', ['Standart maliyet']), ('7/A kayıtları ve maliyet tabloları', ['7/A ve tablolar']),
        ('Ortak ürünler ve üretim kayıpları', ['Ortak ürünler ve kayıplar']),
        ('Maliyet-hacim-kâr', ['Maliyet-hacim-kâr']),
    ],
    'hukuk': tek('Ticaret Hukuku', 'Borçlar Hukuku', 'İş Hukuku', 'Sosyal Güvenlik', 'İdari Yargılama'),
    'spk': tek('İhraç ve Halka Arz', 'Halka Açık Ortaklıklar', 'Kamuyu Aydınlatma', 'Yatırım Kuruluşları',
               'Kolektif Yatırım Kuruluşları', 'Piyasa Kurumları', 'Denetim, Tedbirler ve Yaptırımlar'),
    'fta': [
        ('Finansal tablolar', ['Finansal tablolar']), ('Yatay ve trend analizi', ['Yatay ve trend analizi']),
        ('Dikey analiz', ['Dikey analiz']), ('Likidite oranları', ['Likidite oranları']),
        ('Faaliyet oranları', ['Faaliyet oranları']), ('Finansal yapı oranları', ['Finansal yapı oranları']),
        ('Kârlılık oranları', ['Kârlılık oranları']), ('Nakit akış ve fon akım tabloları', ['Nakit akış ve fon akım']),
    ],
    'denetim': [
        ('Kavramlar ve genel ilkeler', ['Kavramlar']), ('Yetkilendirme', ['Yetkilendirme']),
        ('Bağımsız denetim faaliyeti', ['Faaliyet']), ('Gözetim ve yaptırımlar', ['Gözetim']),
        ('Etik kurallar ve kalite yönetimi', ['Etik/KYS']), ('Risk, önemlilik ve planlama', ['Risk']),
        ('Denetim kanıtı', ['Kanıt']), ('Denetim raporu ve görüş', ['Rapor']),
    ],
    'vergi': [
        ('Vergi Usul Kanunu', ['VUK']), ('Gelir Vergisi', ['GVK']), ('Kurumlar Vergisi', ['KVK']),
        ('Katma Değer Vergisi', ['KDV']), ('ÖTV, damga, veraset, emlak ve MTV', ['ÖTV', 'Damga', 'VİVK', 'Emlak', 'MTV']),
        ('6183 – Amme alacaklarının tahsili', ['6183']),
    ],
    'meslek': tek('Meslek ve Ruhsat', 'Oda ve Birlik', 'Çalışma Esasları', 'Disiplin', 'Etik İlkeler',
                  'Haksız Rekabet ve Reklam', 'Staj, Sınav ve SMG'),
}

# Konu testlerinin ve denemelerin üstünde görünen not (ders kuralları önceki notlardan alındı)
KURAL = {
    'finansal': 'Kayıtlar Tekdüzen Hesap Planı (7/A) ile yapılır; KDV oranı ve gerekli oranlar soruda verilir.',
    'maliyet': 'Hesaplama soruları her seferinde farklı verilerle üretilir; açıklamada çözüm adım adım verilir.',
    'hukuk': 'Tarih sorularında süre, başlangıç gününü izleyen günden işler; İYUK sorularında son gün hafta sonuna '
             'rastlarsa ilk iş gününe uzar. Kanuni faiz oranı gibi değişken değerler soruda varsayım olarak verilir; '
             'prim oranları ve idari para cezası tutarları sorulmaz.',
    'spk': "Mevzuat 6362 sayılı Kanun'un güncel metni ve ilgili tebliğlerle günceldir; her yıl yeniden değerleme "
           "oranında güncellenen parasal sınırlar ve 2026'da ilke kararıyla değişen pay sahipliği açıklama eşikleri "
           "soru dışında bırakılmıştır.",
    'fta': 'Yıl 360 gün, üç aylık dönem 90 gün kabul edilir; ortalama tutarlar dönem başı ve sonu ortalamasıdır. '
           'Her hesaplama sorusunda veriler farklıdır ve çözüm açıklamada adım adım verilir.',
    'denetim': 'Bağımsız Denetim Yönetmeliği ve Türkiye Denetim Standartları (BDS, KYS, Etik Kurallar) esas alınır.',
    'vergi': 'Yıllık gelir vergisi hesapları 2025 gelir yılı hadleriyle, 2026 olayları 2026 tutarlarıyla kurulur; '
             'deneme sınavlarında aynı kanundan iki soru art arda gelmez.',
    'meslek': 'Mevzuat 24.02.2025 ve 14.01.2026 yönetmelik değişiklikleriyle günceldir. Tarih sorularında süre olay '
              'veya tebliğ gününü izleyen günden işler.',
}

ROMA = re.compile(r'^(Yalnız\s+)?[IVX]+(\s*(,|ve)\s*[IVX]+)*\.?$')
HESAP_TIP = {'Hesaplama', 'Yevmiye kaydı', 'Vaka'}


def norm(s):
    return re.sub(r'\s+', ' ', s).strip().rstrip('.').strip()


def ozgul(o):
    """Bir bilgiyi temsil eden (genel olmayan) şık metni mi?"""
    o = norm(o)
    if len(o) < 25 or ROMA.match(o):
        return False
    rakam = sum(c.isdigit() for c in o)
    return rakam / len(o) < 0.35


def iskelet(q):
    s = re.sub(r'\d[\d.,]*', '#', q['s'])
    s = re.sub(r'\([A-ZÇĞİÖŞÜ]{1,3}\)', '(X)', s)
    return norm(s)


def sayi(o):
    t = norm(o).replace('TL', '').replace('%', '').replace('₺', '')
    t = re.sub(r'\b(gün|ay|yıl|hafta|saat|kat|kez|puan)\b', '', t).strip()
    if not re.fullmatch(r'-?[\d.]+(,\d+)?', t or 'x'):
        return None
    return float(t.replace('.', '').replace(',', '.'))


def sabit_mi(q):
    """Şık sırası anlamlıysa (sıralı sayılar, 'hepsi/hiçbiri') doğru cevabın yeri değiştirilmez."""
    if any(re.search(r'Yukarıdaki|Hiçbiri|^Hepsi', o) for o in q['o']):
        return True
    v = [sayi(o) for o in q['o']]
    return all(x is not None for x in v) and (v == sorted(v) or v == sorted(v, reverse=True))


def agirliklar(qs):
    """Çift çakışma puanı: aynı soru (100), aynı özgül cevap (50), birinin cevabı ötekinde şık (20),
    ortak özgül şık (3'er). Hesap kalıbı (iskelet) eşitliği ayrıca: konu testinde 4, denemede 30."""
    n = len(qs)
    A = [norm(q['o'][q['a']]) for q in qs]
    O = [{norm(o) for o in q['o'] if ozgul(o)} for q in qs]
    S = [norm(q['s']) for q in qs]
    W = [[0] * n for _ in range(n)]
    for i in range(n):
        Ai, Oi, Si, Wi = A[i], O[i], S[i], W[i]
        for j in range(i + 1, n):
            w = 0
            if Ai == A[j]:
                w += 100 if Si == S[j] else (50 if ozgul(Ai) else 0)
            if Ai in O[j] or A[j] in Oi:
                w += 20
            if Oi and O[j]:
                w += 3 * len(Oi & O[j])
            if w:
                Wi[j] = W[j][i] = w
    return W


def kkey(q):
    return (q['k'], q['konu'])


class Yerlesim:
    """Soruları testlere (kutulara) böler. Takas yalnız aynı grubun soruları arasında yapılır; böylece konu
    testleri tek grupta kalır, denemelerin grup bileşimi değişmez. Amaç: çakışma + konu yoğunluğu cezası en az."""

    def __init__(self, qs, kutular, tur, grup, kapasite, rng):
        self.qs, self.kutu, self.tur, self.grup, self.kap, self.rng = qs, kutular, tur, grup, kapasite, rng
        self.W = agirliklar(qs)
        self.isk = [iskelet(q) if q['tip'] in HESAP_TIP else None for q in qs]
        self.nerede = {i: b for b, liste in enumerate(kutular) for i in liste}
        self.maliyet = [self.kutu_maliyeti(b) for b in range(len(kutular))]

    def kutu_maliyeti(self, b):
        liste, W, qs, isk = self.kutu[b], self.W, self.qs, self.isk
        m = 0
        for x in range(len(liste)):
            Wi = W[liste[x]]
            for y in range(x + 1, len(liste)):
                m += Wi[liste[y]]
        kc = collections.Counter(kkey(qs[i]) for i in liste)
        ic = collections.Counter(isk[i] for i in liste if isk[i] is not None)
        if self.tur[b] == 'd':
            m += sum(40 * (c - 3) for c in kc.values() if c > 3)
            tc = collections.Counter(kkey(qs[i]) + (qs[i]['tip'],) for i in liste if qs[i]['tip'] in HESAP_TIP)
            m += sum(20 * (c - 2) for c in tc.values() if c > 2)
            m += sum(30 * c * (c - 1) // 2 for c in ic.values())
        else:
            m += sum(8 * (c - self.kap[k]) for k, c in kc.items() if c > self.kap[k])
            m += sum(4 * c * (c - 1) // 2 for c in ic.values())
        return m

    def iyilestir(self, tur):
        grup_liste = collections.defaultdict(list)
        for i, g in enumerate(self.grup):
            grup_liste[g].append(i)
        n = len(self.qs)
        for _ in range(tur):
            i = self.rng.randrange(n)
            j = self.rng.choice(grup_liste[self.grup[i]])
            bi, bj = self.nerede[i], self.nerede[j]
            if bi == bj:
                continue
            once = self.maliyet[bi] + self.maliyet[bj]
            Li, Lj = self.kutu[bi], self.kutu[bj]
            Li[Li.index(i)] = j
            Lj[Lj.index(j)] = i
            mi, mj = self.kutu_maliyeti(bi), self.kutu_maliyeti(bj)
            if mi + mj < once or (mi + mj == once and self.rng.random() < 0.25):
                self.maliyet[bi], self.maliyet[bj] = mi, mj
                self.nerede[i], self.nerede[j] = bj, bi
            else:
                Li[Li.index(j)] = i
                Lj[Lj.index(i)] = j

    def cakismalar(self, esik=20):
        out = []
        for b, liste in enumerate(self.kutu):
            for x in range(len(liste)):
                for y in range(x + 1, len(liste)):
                    w = self.W[liste[x]][liste[y]]
                    if w >= esik:
                        out.append((self.tur[b] + str(b), self.qs[liste[x]]['id'], self.qs[liste[y]]['id'], w))
        return out


def dagit(T):
    """Her grup için deneme payı R: R ≡ T (mod 20), 0 ≤ R ≤ T − 20, ΣR = 20·DENEME; orantıya en yakın."""
    hedef = [t * DENEME / TEST for t in T]
    dp = {0: (0.0, [])}
    for t, h in zip(T, hedef):
        yeni = {}
        for s, (c, sec) in dp.items():
            r = t % SORU
            while r <= t - SORU:
                s2, c2 = s + r, c + (r - h) ** 2
                if s2 <= SORU * DENEME and (s2 not in yeni or c2 < yeni[s2][0]):
                    yeni[s2] = (c2, sec + [r])
                r += SORU
        dp = yeni
    return dp[SORU * DENEME][1]


def tabakali_sec(qs, R, rng):
    """Grubun sorularından konu ve tip dağılımını koruyarak R soru seçer (sistematik örnekleme)."""
    if R == 0:
        return []
    by = collections.defaultdict(list)
    for q in qs:
        by[kkey(q)].append(q)
    pay = {k: R * len(v) / len(qs) for k, v in by.items()}
    adet = {k: int(p) for k, p in pay.items()}
    for k in sorted(pay, key=lambda k: (-(pay[k] - adet[k]), k))[:R - sum(adet.values())]:
        adet[k] += 1
    secilen = []
    for k in sorted(by):
        v = sorted(by[k], key=lambda q: (q['tip'], q['id']))
        n = adet[k]
        if n:
            adim = len(v) / n
            bas = rng.random() * adim
            secilen += [v[min(len(v) - 1, int(bas + i * adim))] for i in range(n)]
    return secilen


def tabakali_dagit(qs, kutu_sayisi):
    """Konuya göre sıralayıp sırayla dağıtır: her kutu her konudan eşite yakın soru alır."""
    sirali = sorted(qs, key=lambda q: (kkey(q), q['tip'], q['id']))
    kutular = [[] for _ in range(kutu_sayisi)]
    for j, q in enumerate(sirali):
        kutular[j % kutu_sayisi].append(q)
    return kutular


def sirala(qs, rng, deneme, tekrar=250):
    """Test içi sıra: aynı konu art arda gelmez; denemede aynı bölüm art arda gelmemeye çalışılır."""
    def ceza(a, b):
        p = 0
        if kkey(a) == kkey(b):
            p += 5
        if deneme and a['k'] == b['k']:
            p += 3
        if a['tip'] == b['tip'] and a['tip'] in HESAP_TIP:
            p += 1
        return p
    en_iyi, en_puan = None, None
    for _ in range(tekrar):
        kalan = qs[:]
        rng.shuffle(kalan)
        dizi = [kalan.pop()]
        puan = 0
        while kalan:
            en = min(range(len(kalan)), key=lambda i: (ceza(dizi[-1], kalan[i]), rng.random()))
            puan += ceza(dizi[-1], kalan[en])
            dizi.append(kalan.pop(en))
        if en_puan is None or puan < en_puan:
            en_iyi, en_puan = dizi, puan
            if puan == 0:
                break
    return en_iyi


def harf_dengele(test):
    """Her testte doğru cevaplar A–E arasında 4'er olacak şekilde yer değiştirir (sabit sorular hariç)."""
    sabit = [q for q in test if sabit_mi(q)]
    oynak = sorted((q for q in test if not sabit_mi(q)), key=lambda q: q['id'])
    ihtiyac = {h: SORU // 5 for h in range(5)}
    for q in sabit:
        ihtiyac[q['a']] -= 1
    atanacak = []
    for q in oynak:
        if ihtiyac[q['a']] > 0:
            ihtiyac[q['a']] -= 1
        else:
            atanacak.append(q)
    for q in atanacak:
        en = max(ihtiyac.values())
        adaylar = [h for h in range(5) if ihtiyac[h] == en]
        h = adaylar[q['id'] % len(adaylar)]  # rastgele değil: tekrar çalıştırınca aynı sonuç
        ihtiyac[h] -= 1
        o = q['o']
        o[q['a']], o[h] = o[h], o[q['a']]
        q['a'] = h


def hap_oku(kod, gruplar):
    yol = HAP / f'{kod}.txt'
    if not yol.exists():
        return None
    adlar = [g[0] for g in gruplar]
    hap = {'genel': [], 'g': [{'m': [], 't': []} for _ in gruplar]}
    hedef = None
    for no, satir in enumerate(yol.read_text(encoding='utf-8').splitlines(), 1):
        s = satir.strip()
        if not s or s.startswith('//'):
            continue
        if s.startswith('## '):
            ad = s[3:].strip()
            if ad not in adlar:
                raise SystemExit(f'{yol.name}:{no}: bilinmeyen grup "{ad}" (geçerli: {", ".join(adlar)})')
            hedef = hap['g'][adlar.index(ad)]
        elif s.startswith('# '):
            hedef = None
        elif s[:2] in ('- ', '+ ', '! '):
            metin = s[2:].strip()
            if hedef is None:
                hap['genel'].append(metin)
            else:
                hedef['t' if s[0] == '!' else 'm'].append(metin)
        else:
            raise SystemExit(f'{yol.name}:{no}: satır "- ", "+ ", "! ", "# " veya "## " ile başlamalı')
    return hap


# Açıklamada yanlış şıkları harfle anan kalıplar: (önek, etiket deseni, yazım biçimi)
ETIKET = [
    ('Diğer seçeneklerin doğru hâli: ', re.compile(r'(?:(?<=^)|(?<=\. ))\(([A-E])\) '), '({}) '),
    ('Diğer şıklardaki hatalar — ', re.compile(r'(?:(?<=^)|(?<=\. ))([A-E])\) '), '{}) '),
]


def etiket_duzelt(q):
    """harf_dengele doğru şıkkı başka bir şıkla yer değiştirince açıklamadaki "(B) …" etiketleri eskir: eski
    etiket artık doğru cevabın harfini gösterir. Etiketler doğru şık dışındaki harfler olmalı; doğru şıkkın harfi
    etiketlerde varsa, o parça boşta kalan harfe (yer değiştiren yanlış şıkkın yeni yerine) taşınır."""
    for onek, desen, bicim in ETIKET:
        i = q['e'].find(onek)
        if i < 0:
            continue
        bas, govde = q['e'][:i + len(onek)], q['e'][i + len(onek):]
        konum, son = [], ''
        for m in desen.finditer(govde):
            if m.group(1) > son:
                konum.append(m)
                son = m.group(1)
        if not konum or konum[0].start() != 0:
            return False
        parca = [(m.group(1), govde[m.end():(konum[j + 1].start() if j + 1 < len(konum) else len(govde))].rstrip())
                 for j, m in enumerate(konum)]
        dogru = HARF[q['a']]
        harfler = [h for h, _ in parca]
        if dogru not in harfler:
            return False
        bos = [h for h in HARF if h not in harfler and h != dogru]
        assert len(bos) == 1, (q['id'], q['e'])
        parca = sorted((bos[0] if h == dogru else h, metin) for h, metin in parca)
        q['e'] = bas + ' '.join(bicim.format(h) + metin for h, metin in parca)
        return True
    return False


def ozet(q):
    """Sıradan bağımsız içerik özeti: şıkların yeri ya da test numarası değişince aynı kalır."""
    parca = [q['s'], '\x1e'.join(sorted(q['o'])), q['o'][q['a']], q['e']]
    return hashlib.sha1('\x1f'.join(parca).encode('utf-8')).hexdigest()[:10]


def duzenle(kod, rapor=True):
    yol = DERS / f'{kod}.json'
    paket = json.loads(yol.read_text(encoding='utf-8'))
    meta, Q = paket['meta'], paket['q']
    gruplar = GRUPLAR[kod]
    # Her aşamanın kendi tohumu var: girdideki şık sırası ve test numaraları sonucu etkilemez (tekrar çalıştırılabilir)
    assert sorted(k for _, ks in gruplar for k in ks) == sorted(meta['sira']), (kod, meta['sira'])
    Q.sort(key=lambda q: q['id'])
    grup_q = [[q for q in Q if q['k'] in ks] for _, ks in gruplar]
    T = [len(g) for g in grup_q]
    R = dagit(T)

    # 1) Başlangıç: her gruptan konu dağılımını koruyarak R soru deneme havuzuna, kalanı konu testlerine
    yer = {q['id']: i for i, q in enumerate(Q)}
    kutular, tur = [], []
    deneme_havuz = []
    kap = {}
    for g, (qs, r) in enumerate(zip(grup_q, R)):
        secilen = tabakali_sec(qs, r, random.Random(f'{kod}-sec-{g}'))
        ids = {q['id'] for q in secilen}
        deneme_havuz.append(secilen)
        kalan = [q for q in qs if q['id'] not in ids]
        for kutu in tabakali_dagit(kalan, len(kalan) // SORU):
            kutular.append([yer[q['id']] for q in kutu])
            tur.append('k')
        for k, v in collections.Counter(kkey(q) for q in qs).items():
            kap[k] = math.ceil(SORU * v / len(qs)) + 1
    duz = [q for g in deneme_havuz for q in sorted(g, key=lambda q: (kkey(q), q['tip'], q['id']))]
    dk = [[] for _ in range(DENEME)]
    for j, q in enumerate(duz):
        dk[j % DENEME].append(yer[q['id']])
    kutular += dk
    tur += ['d'] * DENEME
    grup = [next(g for g, (_, ks) in enumerate(gruplar) if q['k'] in ks) for q in Q]

    # 2) Takasla iyileştir (konu testi ↔ konu testi, konu testi ↔ deneme, deneme ↔ deneme; hep aynı grup içinde)
    Y = Yerlesim(Q, kutular, tur, grup, kap, random.Random(f'{kod}-yer'))
    Y.iyilestir(150000)
    cak = Y.cakismalar()
    konu_testleri = [[Q[i] for i in Y.kutu[b]] for b in range(len(kutular)) if tur[b] == 'k']
    denemeler = [[Q[i] for i in Y.kutu[b]] for b in range(len(kutular)) if tur[b] == 'd']

    # 4) Numaralama, test içi sıra, harf dengesi
    testler = konu_testleri + denemeler
    assert len(testler) == TEST and all(len(t) == SORU for t in testler), [len(t) for t in testler]
    for d, test in enumerate(testler, 1):
        dizi = sirala(sorted(test, key=lambda q: q['id']), random.Random(f'{kod}-sira-{d}'), d > KONU_TEST)
        harf_dengele(dizi)
        for n, q in enumerate(dizi, 1):
            q['d'], q['n'] = d, n
    Q.sort(key=lambda q: (q['d'], q['n']))

    # 5) Meta
    tsay = [(T[g] - R[g]) // SORU for g in range(len(gruplar))]
    liste = []
    for g, t in enumerate(tsay):
        for i in range(t):
            liste.append({'d': len(liste) + 1, 't': 'k', 'g': g, 'i': i + 1, 'n': t})
    for i in range(DENEME):
        liste.append({'d': KONU_TEST + i + 1, 't': 'd', 'i': i + 1})
    meta['deneme'] = TEST
    meta['konuTest'], meta['denemeSay'] = KONU_TEST, DENEME
    meta['testler'] = liste
    meta['gruplar'] = [{'ad': ad, 'k': ks, 'test': tsay[g], 'soru': T[g]} for g, (ad, ks) in enumerate(gruplar)]
    meta['alt'] = re.sub(r'50 deneme × 20 soru(, karışık sıra)?', f'{KONU_TEST} konu testi + {DENEME} deneme',
                         meta['alt'])
    meta['not'] = (f'İlk {KONU_TEST} test konu testidir: her biri tek bir bölümden 20 soru içerir ve bölümler '
                   f'çalışma sırasıyla dizilmiştir. Son {DENEME} test deneme sınavıdır: 2026 testlerindeki dağılıma '
                   f'göre bütün bölümlerden karışık 20 soru. {KURAL[kod]} Bir ifade aynı testte iki kez '
                   f'kullanılmaz. Puan sınavdaki gibi: net = doğru − yanlış ÷ 4, puan = net × 5.')
    madde = (f'<li><b>Düzen:</b> İlk {KONU_TEST} test konu testidir; her biri tek bir bölümden 20 soru içerir ve bölümler '
             f'çalışma sırasıyla gelir. Son {DENEME} test deneme sınavıdır: dağılım 2026 testlerine göre, bütün bölümler '
             f'karışık.</li>')
    baslik = '<h2>Soru setinin yapısı</h2>\n<ul>\n'
    a = meta.get('analiz', '')
    if baslik in a and '<b>Düzen:</b>' not in a:
        a = a.replace(baslik, baslik + madde + '\n', 1)
    meta['analiz'] = a.replace('<b>Karışık sıra:</b> Deneme içinde kanunlar karışık gelir',
                               '<b>Karışık sıra:</b> Deneme sınavlarında kanunlar karışık gelir')
    hap = hap_oku(kod, gruplar)
    if hap:
        meta['hap'] = hap
    else:
        meta.pop('hap', None)

    duzeltilen = 0
    for q in Q:
        assert len(q['o']) == 5 and len(set(q['o'])) == 5 and 0 <= q['a'] < 5, q['id']
        duzeltilen += etiket_duzelt(q)
        q['h'] = ozet(q)
    assert len({q['h'] for q in Q}) == len(Q), f'{kod}: aynı içerikli iki soru var'
    yol.write_text(json.dumps(paket, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

    if rapor:
        harf_max = max(max(collections.Counter(q['a'] for q in Q if q['d'] == d).values()) for d in range(1, TEST + 1))
        konu_max = max(max(collections.Counter(kkey(q) for q in Q if q['d'] == d).values())
                       for d in range(KONU_TEST + 1, TEST + 1))
        print(f"{kod:9} konu testleri: " + ', '.join(f'{ad} {t}' for (ad, _), t in zip(gruplar, tsay))
              + f" | deneme payı {R} | çakışma(≥20): {len(cak)} | testte en sık harf: {harf_max}"
              + f" | denemede en kalabalık konu: {konu_max} | hap: {'var' if hap else 'yok'}"
              + (f" | şık etiketi düzeltilen açıklama: {duzeltilen}" if duzeltilen else ''))
        for c in cak[:6]:
            print('    çakışma', c)
    return paket


if __name__ == '__main__':
    kodlar = sys.argv[1:] or list(GRUPLAR)
    for kod in kodlar:
        if kod not in GRUPLAR:
            sys.exit(f'Bilinmeyen ders: {kod}')
        duzenle(kod)
