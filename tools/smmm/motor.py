"""Ortak soru motoru: metin tabanlı bilgi bankası (DSL) + vaka/hesap üreticileri → 50 deneme × 20 soru.

Banka sözdizimi (her blok boş satırla ayrılır; @ yönergeleri bir sonraki @ ile değişene kadar geçerlidir):
  @k Grup            @konu Alt konu         @ref Dayanak (BDY md. 13, BDS 315 ...)      @c 2026/1, 2026/2
  + doğru ifade (birden çok + satırı = farklı söyleyişler)
  - yanlış söyleyiş (bir veya daha fazla)
Küme bloğu:     #kume  /  ? değildir-kökü  /  ?+ dır-kökü (isteğe bağlı)  /  = üye  /  ~ üye olmayan
Tanım bloğu:    #tanim /  ? kök ({t} yerine tanım gelir)  /  = Terim :: tanım  /  ~ ek çeldirici terim
Sayı bloğu:     #sayi  /  ? kök (isteğe bağlı)  /  > …… içeren cümle  /  = doğru  /  ~ yanlış1 | yanlış2 | ...
"""
import random, re, json, collections

L = 'ABCDE'
ROMA = ['I', 'II', 'III', 'IV']


# ----------------------------------------------------------------------------- banka
class Fact:
    __slots__ = ('id', 'k', 'konu', 'ref', 'c', 'd', 'y')

    def __init__(self, id, k, konu, ref, c, d, y):
        self.id, self.k, self.konu, self.ref, self.c, self.d, self.y = id, k, konu, ref, c, d, y


class Item:  # küme / tanım / sayı
    def __init__(self, tur, id, k, konu, ref, c):
        self.tur, self.id, self.k, self.konu, self.ref, self.c = tur, id, k, konu, ref, c
        self.kok, self.kok_arti, self.uye, self.dis, self.cumle, self.dogru, self.yanlis = '', '', [], [], '', '', []


def oku_banka(metin, onek):
    facts, items = [], []
    ctx = {'k': '', 'konu': '', 'ref': '', 'c': ''}
    for no, blok in enumerate(re.split(r'\n\s*\n', metin)):
        satirlar = [s.rstrip() for s in blok.strip().splitlines() if s.strip() and not s.strip().startswith('//')]
        if not satirlar:
            continue
        govde = []
        for s in satirlar:
            m = re.match(r'@(konu|ref|k|c)\s+(.*)$', s)
            if m:
                ctx[m.group(1)] = m.group(2).strip()
                if m.group(1) == 'c' and ctx['c'] == '-':
                    ctx['c'] = ''
                if m.group(1) == 'k':
                    ctx['c'] = ''
            else:
                govde.append(s)
        if not govde:
            continue
        fid = f'{onek}{no:04d}'
        if govde[0].startswith('#'):
            it = Item(govde[0][1:].strip(), fid, ctx['k'], ctx['konu'], ctx['ref'], ctx['c'])
            for s in govde[1:]:
                if s.startswith('?+'):
                    it.kok_arti = s[2:].strip()
                elif s.startswith('?'):
                    it.kok = s[1:].strip()
                elif s.startswith('>'):
                    it.cumle = s[1:].strip()
                elif s.startswith('='):
                    v = s[1:].strip()
                    if it.tur == 'sayi':
                        it.dogru = v
                    else:
                        it.uye.append(v)
                elif s.startswith('~'):
                    v = s[1:].strip()
                    if it.tur == 'sayi':
                        it.yanlis += [x.strip() for x in v.split('|') if x.strip()]
                    else:
                        it.dis.append(v)
                else:
                    raise ValueError(f'{fid}: anlaşılamayan satır: {s}')
            dogrula_item(it)
            items.append(it)
            continue
        d = [s[1:].strip() for s in govde if s.startswith('+')]
        y = [s[1:].strip() for s in govde if s.startswith('-')]
        bad = [s for s in govde if not s.startswith(('+', '-'))]
        if bad or not d:
            raise ValueError(f'{fid}: hatalı blok: {govde[:2]}')
        facts.append(Fact(fid, ctx['k'], ctx['konu'], ctx['ref'], ctx['c'], d, y))
    return facts, items


def dogrula_item(it):
    if it.tur == 'kume':
        eksi_ok = bool(it.kok) and len(it.uye) >= 4 and len(it.dis) >= 1
        arti_ok = bool(it.kok_arti) and len(it.dis) >= 4 and len(it.uye) >= 1
        assert eksi_ok or arti_ok, (it.id, 'küme eksik')
    elif it.tur == 'tanim':
        assert it.kok and '{t}' in it.kok and len(it.uye) + len(it.dis) >= 5, (it.id, 'tanım eksik')
        for u in it.uye:
            assert '::' in u, (it.id, u)
    elif it.tur == 'sayi':
        assert '……' in it.cumle and it.dogru and len(it.yanlis) >= 4, (it.id, 'sayı eksik')
    else:
        raise ValueError(it.tur)


# ----------------------------------------------------------------------------- yardımcılar
def sayi_yonelme(n):
    birler = {1: "'e", 2: "'ye", 3: "'e", 4: "'e", 5: "'e", 6: "'ya", 7: "'ye", 8: "'e", 9: "'a"}
    onlar = {1: "'a", 2: "'ye", 3: "'a", 4: "'a", 5: "'ye", 6: "'a", 7: "'e", 8: "'e", 9: "'a"}
    if n % 10:
        return birler[n % 10]
    if n % 100:
        return onlar[(n // 10) % 10]
    return "'e"


ONEK_KAYNAK = [('TDHP', "Tekdüzen Hesap Planı'na göre"), ('MSUGT', "Muhasebe Sistemi Uygulama Genel Tebliği'ne göre"),
               ('VUK', "Vergi Usul Kanunu'na göre"), ('TTK', "Türk Ticaret Kanunu'na göre"), ('TBK', "Türk Borçlar Kanunu'na göre"),
               ('İş K.', "İş Kanunu'na göre"), ('1475', "1475 sayılı İş Kanunu'na göre"), ('5510', "5510 sayılı Kanun'a göre"),
               ('2577', "İdari Yargılama Usulü Kanunu'na göre"),
               ('3568', "3568 sayılı Kanun'a göre"), ('Oda Yön.', "SMMM Odaları Yönetmeliği'ne göre"), ('TÜRMOB Yön.', "TÜRMOB Yönetmeliği'ne göre"),
               ('Çalışma Yön.', "Çalışma Usul ve Esasları Hakkında Yönetmelik'e göre"), ('Ücret Yön.', "Ücretlerin Esasları Hakkında Yönetmelik'e göre"),
               ('Disiplin Yön.', "Disiplin Yönetmeliği'ne göre"), ('Etik Yön.', "Etik İlkeler Hakkında Yönetmelik'e göre"),
               ('HRRY', "Haksız Rekabet ve Reklam Yasağı Yönetmeliği'ne göre"), ('Staj Yön.', "Staj Yönetmeliği'ne göre"),
               ('Sınav Yön.', "Sınav Yönetmeliği'ne göre"), ('SMG Yön.', "Sürekli Mesleki Geliştirme Eğitimi Yönetmeliği'ne göre"),
               ('6362', "6362 sayılı Sermaye Piyasası Kanunu'na göre"), ('İzahname Tebliği', "İzahname ve İhraç Belgesi Tebliği'ne göre"),
               ('Satış Tebliği', "Sermaye Piyasası Araçlarının Satışı Tebliği'ne göre"), ('Pay Tebliği', "Pay Tebliği'ne göre"),
               ('Borçlanma Tebliği', "Borçlanma Araçları Tebliği'ne göre"), ('Teminatlı İhraç Tebliği', "Sermaye Piyasası Araçlarının Teminatlı İhracı Tebliği'ne göre"),
               ('Teminatlı Menkul Kıymetler Tebliği', "Teminatlı Menkul Kıymetler Tebliği'ne göre"), ('Kira Tebliği', "Kira Sertifikaları Tebliği'ne göre"),
               ('Kitle Tebliği', "Kitle Fonlaması Tebliği'ne göre"), ('FR Tebliği', "Sermaye Piyasasında Finansal Raporlamaya İlişkin Esaslar Tebliği'ne göre"),
               ('ÖD Tebliği', "Özel Durumlar Tebliği'ne göre"), ('KY Tebliği', "Kurumsal Yönetim Tebliği'ne göre"), ('Kâr Payı Tebliği', "Kâr Payı Tebliği'ne göre"),
               ('ÖNİ Tebliği', "Önemli Nitelikteki İşlemler ve Ayrılma Hakkı Tebliği'ne göre"), ('PAT Tebliği', "Pay Alım Teklifi Tebliği'ne göre"),
               ('Çıkarma Tebliği', "Ortaklıktan Çıkarma ve Satma Hakları Tebliği'ne göre"), ('Birleşme Tebliği', "Birleşme ve Bölünme Tebliği'ne göre"),
               ('YH Tebliği', "Yatırım Hizmetleri Tebliği'ne göre"), ('YK Tebliği', "Yatırım Kuruluşları Tebliği'ne göre"),
               ('Fon Tebliği', "Yatırım Fonlarına İlişkin Esaslar Tebliği'ne göre"), ('GYO Tebliği', "Gayrimenkul Yatırım Ortaklıklarına İlişkin Esaslar Tebliği'ne göre"),
               ('GSYO Tebliği', "Girişim Sermayesi Yatırım Ortaklıklarına İlişkin Esaslar Tebliği'ne göre"),
               ('MKYO Tebliği', "Menkul Kıymet Yatırım Ortaklıklarına İlişkin Esaslar Tebliği'ne göre"),
               ('GYF Tebliği', "Gayrimenkul Yatırım Fonlarına İlişkin Esaslar Tebliği'ne göre")]


def kaynak_ifadesi(refs):
    refs = [r for r in refs if r]
    if refs and len(set(refs)) == 1:
        m = re.match(r'^(TMS|TFRS) (\d+)$', refs[0])
        if m:
            return f'{m.group(1)} {m.group(2)}{sayi_yonelme(int(m.group(2)))} göre'
    for onek, ifade in ONEK_KAYNAK:
        if refs and all((r == onek or r.startswith(onek + ' ')) and ';' not in r for r in refs):
            return ifade
    if refs and all(r.startswith('BDY') for r in refs):
        return "Bağımsız Denetim Yönetmeliği'ne göre"
    if refs and all(r.startswith(('BDS', 'KYS')) for r in refs):
        return 'Türkiye Denetim Standartlarına göre'
    if refs and all(r.startswith('Etik') for r in refs):
        return 'Bağımsız Denetçiler için Etik Kurallara göre'
    return None


def tr_buyuk(c):
    return {'i': 'İ', 'ı': 'I'}.get(c, c.upper())


def bas_buyuk(s):
    return tr_buyuk(s[0]) + s[1:] if s else s


def konu_metni(konu):
    return re.sub(r'\s*\([^)]*\)', '', konu).strip()


def kelimeler(s):
    return set(w for w in re.findall(r'\w+', s.lower()) if len(w) > 2)


def benzerlik(a, b):
    a, b = kelimeler(a), kelimeler(b)
    return len(a & b) / max(1, min(len(a), len(b)))


def tr_kucuk(c):
    return {'İ': 'i', 'I': 'ı'}.get(c, c.lower())


KORU_BAS = ('Kurul ', 'Kurulun ')


def bas_kucuk(s):
    """İlk harfi Türkçe kurala göre küçültür; kısaltmayla (KAYİK, BDS) veya özel adla (Kurul) başlıyorsa dokunmaz."""
    return tr_kucuk(s[0]) + s[1:] if s and not s[:2].isupper() and not s.startswith(KORU_BAS) else s


class Kurucu:
    """Tek bir soru üretir; deneme içi kullanılmış fakt/öğe kimliklerinden kaçınır, az kullanılanı tercih eder."""

    def __init__(self, facts, items, rng, kaynak_varsayilan='Bağımsız denetimle ilgili'):
        self.rng = rng
        self.facts = facts
        self.items = items
        self.by_k = collections.defaultdict(list)
        for f in facts:
            self.by_k[f.k].append(f)
        self.it_by_k = collections.defaultdict(list)
        for it in items:
            self.it_by_k[(it.k, it.tur)].append(it)
        self.bagli = collections.defaultdict(set)
        for it in items:
            if it.tur == 'sayi':
                metinler = [it.cumle.replace('……', it.dogru)]
            elif it.tur == 'tanim':
                metinler = [u.split('::', 1)[1] for u in it.uye]
            else:
                metinler = it.uye
            for f in facts:
                if f.k != it.k:
                    continue
                if it.tur == 'kume':
                    bag = sum(1 for u in it.uye if u.lower() in f.d[0].lower()) >= 2 or (f.konu == it.konu and any(benzerlik(m, f.d[0]) >= 0.7 for m in metinler))
                else:
                    bag = any(benzerlik(m, f.d[0]) >= 0.6 for m in metinler)
                if bag:
                    self.bagli[it.id].add(f.id)
                    self.bagli[f.id].add(it.id)
        self.kullanim = collections.Counter()
        self.imzalar = set()
        self.kaynak_varsayilan = kaynak_varsayilan

    def varsayilan(self, k):
        v = self.kaynak_varsayilan
        return v.get(k, '') if isinstance(v, dict) else v

    # -- seçim
    def az_kullanilan(self, havuz, n, yasak, anahtar=lambda x: x.id):
        aday = [x for x in havuz if anahtar(x) not in yasak]
        if len(aday) < n:
            return None
        self.rng.shuffle(aday)
        aday.sort(key=lambda x: self.kullanim[anahtar(x)])
        # en az kullanılan ilk 2n içinden rastgele n
        ust = aday[:max(n, min(len(aday), 2 * n + 1))]
        return self.rng.sample(ust, n)

    def isaretle(self, ids):
        for i in ids:
            self.kullanim[i] += 1

    @staticmethod
    def yerlestir(dogru, digerleri, pos):
        o = list(digerleri)
        o.insert(pos, dogru)
        return o

    # -- biçimler
    def y5(self, k, yasak, pos):
        """Hangisi yanlıştır? (1 yanlış + 4 doğru ifade)"""
        adaylar = [f for f in self.by_k[k] if f.y and f.id not in yasak]
        if not adaylar:
            return None
        anahtar = self.az_kullanilan(adaylar, 1, set())[0]
        ayni = [f for f in self.by_k[k] if f.konu == anahtar.konu and f.id != anahtar.id and f.id not in yasak]
        diger = [f for f in self.by_k[k] if f.konu != anahtar.konu and f.id not in yasak]
        sec = self.az_kullanilan(ayni, min(4, len(ayni)), set()) or []
        if len(sec) < 4:
            ek = self.az_kullanilan(diger, 4 - len(sec), set())
            if ek is None:
                return None
            sec += ek
        yanlis = self.rng.choice(anahtar.y)
        dogrular = [self.rng.choice(f.d) for f in sec]
        o = self.yerlestir(yanlis, dogrular, pos)
        if len(set(o)) < 5:
            return None
        hepsi = [anahtar] + sec
        konu_ortak = all(f.konu == anahtar.konu for f in hepsi)
        kay = kaynak_ifadesi([f.ref for f in hepsi])
        if konu_ortak:
            kok = f'{konu_metni(anahtar.konu)} ile ilgili aşağıdaki ifadelerden hangisi yanlıştır?'
            if kay:
                kok = f'{kay} {bas_kucuk(konu_metni(anahtar.konu))} ile ilgili aşağıdaki ifadelerden hangisi yanlıştır?'
        else:
            kok = f'{kay} aşağıdaki ifadelerden hangisi yanlıştır?' if kay else 'Aşağıdaki ifadelerden hangisi yanlıştır?'
        e = f'Yanlış olan ifade: «{yanlis}» Doğrusu: {anahtar.d[0]}'
        ids = [f.id for f in hepsi]
        return dict(k=k, konu=anahtar.konu, tip='Kavram', s=kok, o=o, a=pos, e=e, ref=anahtar.ref, c=anahtar.c,
                    fids=ids, imza=('y5', anahtar.id, yanlis, tuple(sorted(ids))))

    def d5(self, k, yasak, pos):
        """Hangisi doğrudur? (1 doğru + 4 yanlış ifade)"""
        adaylar = [f for f in self.by_k[k] if f.id not in yasak]
        yanlisli = [f for f in self.by_k[k] if f.y and f.id not in yasak]
        if len(yanlisli) < 5:
            return None
        anahtar = self.az_kullanilan(adaylar, 1, set())[0]
        ayni = [f for f in yanlisli if f.konu == anahtar.konu and f.id != anahtar.id]
        diger = [f for f in yanlisli if f.konu != anahtar.konu and f.id != anahtar.id]
        sec = self.az_kullanilan(ayni, min(4, len(ayni)), set()) or []
        if len(sec) < 4:
            ek = self.az_kullanilan(diger, 4 - len(sec), set())
            if ek is None:
                return None
            sec += ek
        dogru = self.rng.choice(anahtar.d)
        yanlislar = [self.rng.choice(f.y) for f in sec]
        o = self.yerlestir(dogru, yanlislar, pos)
        if len(set(o)) < 5:
            return None
        hepsi = [anahtar] + sec
        kay = kaynak_ifadesi([f.ref for f in hepsi])
        if all(f.konu == anahtar.konu for f in hepsi):
            kok = f'{kay + " " + bas_kucuk(konu_metni(anahtar.konu)) if kay else konu_metni(anahtar.konu)} ile ilgili aşağıdaki ifadelerden hangisi doğrudur?'
        else:
            kok = f'{kay} aşağıdaki ifadelerden hangisi doğrudur?' if kay else 'Aşağıdaki ifadelerden hangisi doğrudur?'
        duzelt = ' '.join(f'({L[i]}) {f.d[0]}' for i, f in self._harfli(sec, pos))
        e = f'Diğer seçeneklerin doğru hâli: {duzelt}'
        ids = [f.id for f in hepsi]
        return dict(k=k, konu=anahtar.konu, tip='Kavram', s=kok, o=o, a=pos, e=e, ref=anahtar.ref, c=anahtar.c,
                    fids=ids, imza=('d5', anahtar.id, tuple(sorted(ids))))

    @staticmethod
    def _harfli(sec, pos):
        harfler = [i for i in range(5) if i != pos]
        return list(zip(harfler, sec))

    def oncul(self, k, yasak, pos, n=3):
        """I-II-III(-IV) öncüllü: hangileri doğrudur?"""
        havuz = [f for f in self.by_k[k] if f.id not in yasak]
        yanlisli = [f for f in havuz if f.y]
        if len(havuz) < n or not yanlisli:
            return None
        # doğru öncül sayısı: 1..n (tamamı doğru da olabilir)
        dogru_say = self.rng.choice(list(range(1, n + 1)) + [n - 1])
        yanlis_say = n - dogru_say
        if yanlis_say > len(yanlisli):
            return None
        anahtar = self.az_kullanilan(havuz, 1, set())[0]
        ayni = [f for f in havuz if f.konu == anahtar.konu and f.id != anahtar.id]
        diger = [f for f in havuz if f.konu != anahtar.konu and f.id != anahtar.id]
        sec = [anahtar] + (self.az_kullanilan(ayni, min(n - 1, len(ayni)), set()) or [])
        if len(sec) < n:
            ek = self.az_kullanilan(diger, n - len(sec), set())
            if ek is None:
                return None
            sec += ek
        # yanlış olacakları yanlış söyleyişi olanlardan seç
        y_aday = [f for f in sec if f.y]
        if len(y_aday) < yanlis_say:
            return None
        yanlis_set = set(f.id for f in self.rng.sample(y_aday, yanlis_say))
        self.rng.shuffle(sec)
        ifadeler, dogru_idx = [], set()
        for i, f in enumerate(sec):
            if f.id in yanlis_set:
                ifadeler.append(self.rng.choice(f.y))
            else:
                ifadeler.append(self.rng.choice(f.d))
                dogru_idx.add(i + 1)
        if len(set(ifadeler)) < n:
            return None
        o, a = oncul_secenekleri(dogru_idx, n, pos, self.rng)
        if o is None:
            return None
        kay = kaynak_ifadesi([f.ref for f in sec])
        konu_ortak = all(f.konu == sec[0].konu for f in sec)
        bas = f'{kay + " " + bas_kucuk(konu_metni(sec[0].konu)) if kay else konu_metni(sec[0].konu)} ile ilgili' if konu_ortak else (kay or self.varsayilan(k))
        govde = '\n'.join(f'{ROMA[i]}. {t}' for i, t in enumerate(ifadeler))
        s = f'{bas} aşağıdaki ifadeler veriliyor:\n{govde}\nBu ifadelerden hangileri doğrudur?'
        acik = []
        for i, f in enumerate(sec):
            if f.id in yanlis_set:
                acik.append(f'{ROMA[i]} yanlış: {f.d[0]}')
            else:
                acik.append(f'{ROMA[i]} doğru.')
        ids = [f.id for f in sec]
        return dict(k=k, konu=sec[0].konu if konu_ortak else anahtar.konu, tip='Öncüllü', s=s, o=o, a=a,
                    e=' '.join(acik), ref=anahtar.ref, c=anahtar.c, fids=ids,
                    imza=('on', tuple(ids), tuple(sorted(dogru_idx))))

    def kume(self, k, yasak, pos):
        havuz = [it for it in self.it_by_k[(k, 'kume')] if it.id not in yasak]
        if not havuz:
            return None
        it = self.az_kullanilan(havuz, 1, set())[0]
        eksi_ok = bool(it.kok) and len(it.uye) >= 4
        arti_ok = bool(it.kok_arti) and len(it.dis) >= 4
        arti = arti_ok and (not eksi_ok or self.rng.random() < 0.35)
        if arti:
            dogru = self.rng.choice(it.uye)
            digerleri = self.rng.sample(it.dis, 4)
            kok = it.kok_arti
            e = f'«{dogru}» doğru cevaptır. Diğer seçenekler bu kapsamda yer almaz. Kapsamdakiler: {"; ".join(it.uye)}.'
        else:
            dogru = self.rng.choice(it.dis)
            digerleri = self.rng.sample(it.uye, 4)
            kok = it.kok
            e = f'«{dogru}» bu kapsamda yer almaz. Kapsamdakiler: {"; ".join(it.uye)}.'
        o = self.yerlestir(dogru, digerleri, pos)
        if len(set(o)) < 5:
            return None
        return dict(k=k, konu=it.konu, tip='Kavram', s=kok, o=o, a=pos, e=e, ref=it.ref, c=it.c, fids=[it.id],
                    imza=('kume', it.id, arti, dogru, tuple(sorted(digerleri))))

    def tanim(self, k, yasak, pos):
        havuz = [it for it in self.it_by_k[(k, 'tanim')] if it.id not in yasak]
        if not havuz:
            return None
        it = self.az_kullanilan(havuz, 1, set())[0]
        ciftler = [u.split('::', 1) for u in it.uye]
        ciftler = [(t.strip(), d.strip()) for t, d in ciftler]
        terim, tanim_ = self.rng.choice(ciftler)
        cel = [t for t, _ in ciftler if t != terim] + it.dis
        if len(cel) < 4:
            return None
        digerleri = self.rng.sample(cel, 4)
        o = self.yerlestir(terim, digerleri, pos)
        s = it.kok.replace('{t}', f'«{tanim_}»')
        e = f'{bas_buyuk(tanim_)} → {terim}.'
        return dict(k=k, konu=it.konu, tip='Kavram', s=s, o=o, a=pos, e=e, ref=it.ref, c=it.c, fids=[it.id],
                    imza=('tanim', it.id, terim, tuple(sorted(digerleri))))

    def sayi(self, k, yasak, pos):
        havuz = [it for it in self.it_by_k[(k, 'sayi')] if it.id not in yasak and it.id + 's' not in yasak]
        if not havuz:
            return None
        it = self.az_kullanilan(havuz, 1, set())[0]
        digerleri = self.rng.sample(it.yanlis, 4)
        o = self.yerlestir(it.dogru, digerleri, pos)
        kok = it.kok or 'Aşağıdaki cümlede boş bırakılan yere hangisi gelmelidir?'
        s = f'{kok}\n«{it.cumle}»'
        e = f'Doğru cevap: {it.dogru}. {it.cumle.replace("……", it.dogru)}'
        return dict(k=k, konu=it.konu, tip='Süre-sayı', s=s, o=o, a=pos, e=e, ref=it.ref, c=it.c,
                    fids=[it.id, it.id + 's'], imza=('sayi', it.id, tuple(sorted(digerleri))))


def oncul_secenekleri(dogru_idx, n, pos, rng):
    """Öncüllü sorular için 5 seçenek; doğru birleşim pos konumunda."""
    import itertools
    tum = []
    for r in range(1, n + 1):
        for c in itertools.combinations(range(1, n + 1), r):
            tum.append(frozenset(c))
    hedef = frozenset(dogru_idx)
    if hedef not in tum:
        return None, None
    digerleri = [c for c in tum if c != hedef]
    # makul çeldiriciler: hedefe yakın olanları öne al
    rng.shuffle(digerleri)
    digerleri.sort(key=lambda c: len(c ^ hedef))
    sec = digerleri[:6]
    rng.shuffle(sec)
    sec = sec[:4]
    yaz = lambda c: etiket(sorted(c), n)
    o = [yaz(c) for c in sec]
    o.insert(pos, yaz(hedef))
    return o, pos


def etiket(c, n):
    r = [ROMA[i - 1] for i in c]
    if len(r) == 1:
        return f'Yalnız {r[0]}'
    if len(r) == n and n > 2:
        return ', '.join(r[:-1]) + ' ve ' + r[-1]
    return ', '.join(r[:-1]) + ' ve ' + r[-1]


# ----------------------------------------------------------------------------- planlama ve dizme
def plan(kotalar, deneme=50, soru=20, rng=None):
    assert sum(kotalar.values()) == deneme * soru, sum(kotalar.values())
    taban = {k: q // deneme for k, q in kotalar.items()}
    kalan = {k: q - taban[k] * deneme for k, q in kotalar.items()}
    B = sum(taban.values())
    satirlar = []
    for d in range(deneme):
        ek = soru - B
        sirali = sorted(kalan, key=lambda k: (-kalan[k], rng.random()))
        sec = [k for k in sirali if kalan[k] > 0][:ek]
        assert len(sec) == ek, 'plan oluşturulamadı'
        for k in sec:
            kalan[k] -= 1
        say = dict(taban)
        for k in sec:
            say[k] += 1
        satirlar.append(say)
    return satirlar


def karistir(qs, rng, deneme_sayisi=400):
    """Aynı gruptan arka arkaya en fazla 2, aynı konudan art arda soru yok; mümkünse aynı grup art arda yok."""
    en_iyi, puan = None, None
    for _ in range(deneme_sayisi):
        x = qs[:]
        rng.shuffle(x)
        p = 0
        for i in range(1, len(x)):
            if x[i]['k'] == x[i - 1]['k']:
                p += 1
                if i > 1 and x[i - 2]['k'] == x[i]['k']:
                    p += 10
            if x[i]['konu'] == x[i - 1]['konu']:
                p += 5
            if x[i]['tip'] == x[i - 1]['tip'] == 'Hesaplama':
                p += 2
        if puan is None or p < puan:
            en_iyi, puan = x, p
            if p == 0:
                break
    return en_iyi


def uret(kurucu, satirlar, bicimler, ozel, rng, deneme=50):
    """satirlar: her deneme için {k: adet}; bicimler: {k: [(bicim, agirlik), ...]};
    ozel: {ad: fonksiyon(rng, yasak) -> soru sözlüğü (pos alanı olmadan) veya None} — vaka/hesap üreticileri."""
    tum = []
    harf_say = collections.Counter()
    for d in range(1, deneme + 1):
        yasak = set()
        konu_say = collections.Counter()
        dq = []
        hedef_harf = [i % 5 for i in range(20)]
        rng.shuffle(hedef_harf)
        for k, adet in satirlar[d - 1].items():
            for _ in range(adet):
                q = None
                for deneme_no in range(80):
                    bicim = agirlikli(rng, bicimler[k])
                    pos = hedef_harf[len(dq)] if deneme_no < 40 else rng.randrange(5)
                    if bicim in ozel:
                        q = ozel[bicim](rng, yasak)
                        if q:
                            q = konumla(q, pos)
                    else:
                        q = getattr(kurucu, bicim)(k, yasak, pos)
                    if not q:
                        continue
                    if q['imza'] in kurucu.imzalar or konu_say[q['konu']] >= 3:
                        q = None
                        continue
                    break
                if not q:
                    raise RuntimeError(f'Deneme {d}, grup {k}: soru üretilemedi')
                q['k'] = k
                kurucu.imzalar.add(q['imza'])
                kurucu.isaretle(q['fids'])
                yasak.update(q['fids'])
                for fid in q['fids']:
                    yasak.update(kurucu.bagli.get(fid, ()))
                konu_say[q['konu']] += 1
                harf_say[q['a']] += 1
                dq.append(q)
        dq = karistir(dq, rng)
        for n, q in enumerate(dq, 1):
            q['d'], q['n'] = d, n
        tum.extend(dq)
    for i, q in enumerate(tum, 1):
        q['id'] = i
    return tum


def konumla(q, pos):
    """Özel üreticiler doğru cevabı q['o'][0] olarak verir; burada pos konumuna taşınır."""
    o = list(q['o'])
    dogru = o.pop(0)
    o.insert(pos, dogru)
    q['o'], q['a'] = o, pos
    return q


def agirlikli(rng, liste):
    t = sum(w for _, w in liste)
    r = rng.random() * t
    for b, w in liste:
        r -= w
        if r <= 0:
            return b
    return liste[-1][0]


def temizle(tum):
    alanlar = ['id', 'd', 'n', 'k', 'konu', 'tip', 's', 'o', 'a', 'e', 'ref', 'c']
    return [{a: q.get(a, '') for a in alanlar if q.get(a, '') != '' or a in ('a',)} for q in tum]


def denetle(tum, deneme=50):
    hatalar = []
    for q in tum:
        if len(q['o']) != 5 or len(set(q['o'])) != 5:
            hatalar.append((q['id'], 'seçenek'))
        if not (0 <= q['a'] < 5):
            hatalar.append((q['id'], 'cevap'))
        if not q['s'] or not q['e']:
            hatalar.append((q['id'], 'boş'))
    say = collections.Counter(q['a'] for q in tum)
    sig = collections.Counter((q['s'], tuple(q['o'])) for q in tum)
    tekrar = [k for k, v in sig.items() if v > 1]
    return hatalar, say, len(tekrar)
