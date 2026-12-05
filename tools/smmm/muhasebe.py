"""Muhasebe dersleri için ortak yardımcılar: Tekdüzen Hesap Planı, yevmiye kaydı (K), senaryo (S) ve
senaryodan soru üreten biçimler (kayıt, borç/alacak hesabı, doğru/yanlış ifade, kullanılmayan hesap, hesaplama,
kaydın ait olduğu işlem). Şablonlar doğru cevabı o[0] olarak döndürür; motor doğru konuma taşır."""
import collections
from dataclasses import dataclass, field

HESAP = {
    100: 'Kasa', 101: 'Alınan Çekler', 102: 'Bankalar', 103: 'Verilen Çekler ve Ödeme Emirleri', 108: 'Diğer Hazır Değerler',
    110: 'Hisse Senetleri', 111: 'Özel Kesim Tahvil, Senet ve Bonoları', 112: 'Kamu Kesimi Tahvil, Senet ve Bonoları',
    118: 'Diğer Menkul Kıymetler', 119: 'Menkul Kıymetler Değer Düşüklüğü Karşılığı',
    120: 'Alıcılar', 121: 'Alacak Senetleri', 122: 'Alacak Senetleri Reeskontu', 126: 'Verilen Depozito ve Teminatlar',
    127: 'Diğer Ticari Alacaklar', 128: 'Şüpheli Ticari Alacaklar', 129: 'Şüpheli Ticari Alacaklar Karşılığı',
    131: 'Ortaklardan Alacaklar', 132: 'İştiraklerden Alacaklar', 133: 'Bağlı Ortaklıklardan Alacaklar', 135: 'Personelden Alacaklar',
    136: 'Diğer Çeşitli Alacaklar', 150: 'İlk Madde ve Malzeme', 151: 'Yarı Mamuller - Üretim', 152: 'Mamuller', 153: 'Ticari Mallar',
    157: 'Diğer Stoklar', 158: 'Stok Değer Düşüklüğü Karşılığı', 159: 'Verilen Sipariş Avansları',
    180: 'Gelecek Aylara Ait Giderler', 181: 'Gelir Tahakkukları', 190: 'Devreden KDV', 191: 'İndirilecek KDV', 192: 'Diğer KDV',
    193: 'Peşin Ödenen Vergiler ve Fonlar', 195: 'İş Avansları', 196: 'Personel Avansları', 197: 'Sayım ve Tesellüm Noksanları',
    226: 'Verilen Depozito ve Teminatlar (uzun vadeli)', 240: 'Bağlı Menkul Kıymetler', 242: 'İştirakler', 243: 'İştiraklere Sermaye Taahhütleri',
    244: 'İştirakler Sermaye Payları Değer Düşüklüğü Karşılığı', 245: 'Bağlı Ortaklıklar', 246: 'Bağlı Ortaklıklara Sermaye Taahhütleri', 250: 'Arazi ve Arsalar', 251: 'Yeraltı ve Yerüstü Düzenleri', 252: 'Binalar', 253: 'Tesis, Makine ve Cihazlar',
    254: 'Taşıtlar', 255: 'Demirbaşlar', 256: 'Diğer Maddi Duran Varlıklar', 257: 'Birikmiş Amortismanlar', 258: 'Yapılmakta Olan Yatırımlar',
    259: 'Verilen Avanslar', 260: 'Haklar', 261: 'Şerefiye', 262: 'Kuruluş ve Örgütlenme Giderleri', 263: 'Araştırma ve Geliştirme Giderleri',
    264: 'Özel Maliyetler', 268: 'Birikmiş Amortismanlar (MODV)', 280: 'Gelecek Yıllara Ait Giderler', 281: 'Gelir Tahakkukları (uzun vadeli)',
    294: 'Elden Çıkarılacak Stoklar ve Maddi Duran Varlıklar',
    300: 'Banka Kredileri', 301: 'Finansal Kiralama İşlemlerinden Borçlar', 303: 'Uzun Vadeli Kredilerin Anapara Taksitleri ve Faizleri', 304: 'Tahvil Anapara Borç, Taksit ve Faizleri',
    305: 'Çıkarılmış Bonolar ve Senetler', 308: 'Menkul Kıymetler İhraç Farkı', 309: 'Diğer Mali Borçlar', 320: 'Satıcılar',
    321: 'Borç Senetleri', 322: 'Borç Senetleri Reeskontu', 326: 'Alınan Depozito ve Teminatlar', 329: 'Diğer Ticari Borçlar',
    331: 'Ortaklara Borçlar', 335: 'Personele Borçlar', 336: 'Diğer Çeşitli Borçlar', 340: 'Alınan Sipariş Avansları',
    360: 'Ödenecek Vergi ve Fonlar', 361: 'Ödenecek Sosyal Güvenlik Kesintileri',
    370: 'Dönem Kârı Vergi ve Diğer Yasal Yükümlülük Karşılıkları', 371: 'Dönem Kârının Peşin Ödenen Vergi ve Diğer Yükümlülükleri',
    372: 'Kıdem Tazminatı Karşılığı', 373: 'Maliyet Giderleri Karşılığı', 379: 'Diğer Borç ve Gider Karşılıkları',
    380: 'Gelecek Aylara Ait Gelirler', 381: 'Gider Tahakkukları', 391: 'Hesaplanan KDV', 397: 'Sayım ve Tesellüm Fazlaları',
    400: 'Banka Kredileri (uzun vadeli)', 405: 'Çıkarılmış Tahviller', 408: 'Menkul Kıymetler İhraç Farkı (uzun vadeli)',
    420: 'Satıcılar (uzun vadeli)', 426: 'Alınan Depozito ve Teminatlar (uzun vadeli)', 472: 'Kıdem Tazminatı Karşılığı (uzun vadeli)',
    480: 'Gelecek Yıllara Ait Gelirler', 481: 'Gider Tahakkukları (uzun vadeli)',
    500: 'Sermaye', 501: 'Ödenmemiş Sermaye', 503: 'Sermaye Düzeltmesi Olumsuz Farkları', 520: 'Hisse Senedi İhraç Primleri', 521: 'Hisse Senedi İptal Kârları',
    522: 'MDV Yeniden Değerleme Artışları', 540: 'Yasal Yedekler', 541: 'Statü Yedekleri', 542: 'Olağanüstü Yedekler', 549: 'Özel Fonlar',
    570: 'Geçmiş Yıllar Kârları', 580: 'Geçmiş Yıllar Zararları', 590: 'Dönem Net Kârı', 591: 'Dönem Net Zararı',
    600: 'Yurtiçi Satışlar', 601: 'Yurtdışı Satışlar', 602: 'Diğer Gelirler', 610: 'Satıştan İadeler', 611: 'Satış İskontoları',
    612: 'Diğer İndirimler', 620: 'Satılan Mamuller Maliyeti', 621: 'Satılan Ticari Mallar Maliyeti', 622: 'Satılan Hizmet Maliyeti',
    630: 'Araştırma ve Geliştirme Giderleri', 631: 'Pazarlama, Satış ve Dağıtım Giderleri', 632: 'Genel Yönetim Giderleri',
    640: 'İştiraklerden Temettü Gelirleri', 641: 'Bağlı Ortaklıklardan Temettü Gelirleri', 642: 'Faiz Gelirleri', 643: 'Komisyon Gelirleri',
    644: 'Konusu Kalmayan Karşılıklar', 645: 'Menkul Kıymet Satış Kârları', 646: 'Kambiyo Kârları', 647: 'Reeskont Faiz Gelirleri',
    649: 'Diğer Olağan Gelir ve Kârlar', 653: 'Komisyon Giderleri', 654: 'Karşılık Giderleri', 655: 'Menkul Kıymet Satış Zararları',
    656: 'Kambiyo Zararları', 657: 'Reeskont Faiz Giderleri', 659: 'Diğer Olağan Gider ve Zararlar', 660: 'Kısa Vadeli Borçlanma Giderleri',
    661: 'Uzun Vadeli Borçlanma Giderleri', 671: 'Önceki Dönem Gelir ve Kârları', 679: 'Diğer Olağandışı Gelir ve Kârlar',
    680: 'Çalışmayan Kısım Gider ve Zararları', 681: 'Önceki Dönem Gider ve Zararları', 689: 'Diğer Olağandışı Gider ve Zararlar',
    690: 'Dönem Kârı veya Zararı', 691: 'Dönem Kârı Vergi ve Diğer Yasal Yükümlülük Karşılıkları', 692: 'Dönem Net Kârı veya Zararı',
    710: 'Direkt İlk Madde ve Malzeme Giderleri', 711: 'Direkt İlk Madde ve Malzeme Giderleri Yansıtma',
    720: 'Direkt İşçilik Giderleri', 721: 'Direkt İşçilik Giderleri Yansıtma', 730: 'Genel Üretim Giderleri',
    731: 'Genel Üretim Giderleri Yansıtma', 732: 'Genel Üretim Giderleri Bütçe Farkları', 733: 'Genel Üretim Giderleri Verimlilik Farkları',
    734: 'Genel Üretim Giderleri Kapasite Farkları', 712: 'Direkt İlk Madde ve Malzeme Fiyat Farkı', 713: 'Direkt İlk Madde ve Malzeme Miktar Farkı',
    722: 'Direkt İşçilik Ücret Farkları', 723: 'Direkt İşçilik Süre Farkları', 740: 'Hizmet Üretim Maliyeti', 741: 'Hizmet Üretim Maliyeti Yansıtma',
    751: 'Araştırma ve Geliştirme Giderleri Yansıtma', 750: 'Araştırma ve Geliştirme Giderleri',
    760: 'Pazarlama, Satış ve Dağıtım Giderleri', 761: 'Pazarlama, Satış ve Dağıtım Giderleri Yansıtma', 770: 'Genel Yönetim Giderleri',
    771: 'Genel Yönetim Giderleri Yansıtma', 780: 'Finansman Giderleri', 781: 'Finansman Giderleri Yansıtma',
}

L = 'ABCDE'


def sayi(x):
    x = round(x, 2)
    if abs(x - round(x)) < 0.005:
        return f'{int(round(x)):,}'.replace(',', '.')
    t = f'{x:,.2f}'
    return t.replace(',', '#').replace('.', ',').replace('#', '.')


def tl(x):
    return sayi(x) + ' TL'


def yuzde(x):
    s = f'{x * 100:.2f}'.rstrip('0').rstrip('.')
    return '%' + s.replace('.', ',')


def hs(kod):
    return f'{kod} {HESAP[kod]}'


class K:
    """Yevmiye kaydı: b = borç satırları, a = alacak satırları [(hesap kodu, tutar)]."""

    def __init__(self, b, a):
        self.b = [(k, round(t, 2)) for k, t in b if round(t, 2) != 0]
        self.a = [(k, round(t, 2)) for k, t in a if round(t, 2) != 0]

    def dengeli(self):
        return abs(sum(t for _, t in self.b) - sum(t for _, t in self.a)) < 0.01

    def metin(self):
        b = '; '.join(f'{hs(k)} {sayi(t)}' for k, t in self.b)
        a = '; '.join(f'{hs(k)} {sayi(t)}' for k, t in self.a)
        return f'Borç: {b}\nAlacak: {a}'

    def anahtar(self):
        return (tuple(sorted(self.b)), tuple(sorted(self.a)))

    def satirlar(self):
        return [(k, 'B', t) for k, t in self.b] + [(k, 'A', t) for k, t in self.a]

    def hesaplar(self):
        return {k for k, _ in self.b} | {k for k, _ in self.a}

    def ters(self):
        return K(self.a, self.b)

    def degis(self, eski, yeni):
        f = lambda xs: [((yeni if k == eski else k), t) for k, t in xs]
        return K(f(self.b), f(self.a))

    def tutar(self, kod, yeni, karsi=None):
        """kod satırının tutarını değiştirir; karsi verilirse karşı taraftaki o satır farkı kadar düzeltilir."""
        b, a = list(self.b), list(self.a)
        fark = 0
        for xs in (b, a):
            for i, (k, t) in enumerate(xs):
                if k == kod:
                    fark = yeni - t
                    xs[i] = (k, yeni)
                    break
            else:
                continue
            break
        if karsi is not None and fark:
            for xs in (b, a):
                for i, (k, t) in enumerate(xs):
                    if k == karsi:
                        xs[i] = (k, t + fark)
        return K(b, a)

    def sil(self, kod, karsi=None):
        b, a = list(self.b), list(self.a)
        tut = 0
        for xs in (b, a):
            for i, (k, t) in enumerate(xs):
                if k == kod:
                    tut = t
                    del xs[i]
                    break
        if karsi is not None and tut:
            for xs in (b, a):
                for i, (k, t) in enumerate(xs):
                    if k == karsi:
                        xs[i] = (k, t - tut)
        return K(b, a)

    def ekle(self, taraf, kod, tutar, karsi=None):
        b, a = list(self.b), list(self.a)
        (b if taraf == 'B' else a).append((kod, tutar))
        if karsi is not None:
            for xs in (b, a):
                for i, (k, t) in enumerate(xs):
                    if k == karsi:
                        xs[i] = (k, t + tutar)
        return K(b, a)


@dataclass
class S:
    sablon: str                     # şablon kimliği (aynı denemede tekrar etmez)
    konu: str
    metin: str                      # olay
    kayit: object = None            # K (tek kayıt) — 'kayit' biçimi için
    yanlis: list = field(default_factory=list)   # çeldirici kayıtlar
    ek: list = field(default_factory=list)       # olaya ait diğer kayıtlar (ifade/kullanılmaz soruları için)
    cel: list = field(default_factory=list)      # olayda kullanılmayan ama akla gelebilecek hesaplar
    acik: str = ''                  # açıklama
    ref: str = 'TDHP'
    c: str = ''
    hesap: list = field(default_factory=list)    # [(soru, doğru sayı, [çeldirici sayılar], açıklama, birim)]
    islem: str = ''
    islem_cel: list = field(default_factory=list)
    imza: tuple = ()
    soru_kayit: str = 'Bu işlemle ilgili yapılması gereken yevmiye kaydı aşağıdakilerden hangisidir?'
    yasak_bicim: tuple = ()
    aile: str = ''
    yasak_ifade: list = field(default_factory=list)  # alternatif uygulamada doğru sayılabilecek ifadeler: (kod, taraf, tutar)
    secim: list = field(default_factory=list)   # [(soru, doğru metin, [yanlış metinler], açıklama, tip)] — metin seçenekli sorular


def _kayitlar(s):
    return ([s.kayit] if s.kayit else []) + list(s.ek)


def _tum_satirlar(s):
    out = []
    for k in _kayitlar(s):
        out += k.satirlar()
    return out


def _secenek(dogru, cel, rng):
    c = [x for x in dict.fromkeys(cel) if x != dogru]
    if len(c) < 4:
        return None
    return [dogru] + rng.sample(c, 4)


def _sonuc(s, bicim, kok, o, e, tip):
    return dict(konu=s.konu, tip=tip, s=kok, o=o, e=e, ref=s.ref, c=s.c,
                fids=['fm:' + s.sablon] + (['fm:aile:' + s.aile] if s.aile else []),
                imza=('fm', s.sablon, bicim) + tuple(s.imza))


def _dogru_kayit_metni(s):
    return 'Doğru kayıt:\n' + s.kayit.metin()


def b_kayit(s, rng):
    if not s.kayit or not s.yanlis:
        return None
    dogru = s.kayit.metin()
    cel = [k.metin() for k in s.yanlis if k.anahtar() != s.kayit.anahtar()]
    o = _secenek(dogru, cel, rng)
    if not o:
        return None
    e = _dogru_kayit_metni(s) + ('\n' + s.acik if s.acik else '')
    return _sonuc(s, 'kayit', s.metin + '\n' + s.soru_kayit, o, e, 'Yevmiye kaydı')


def _taraf_sorusu(s, rng, taraf):
    if not s.kayit:
        return None
    satir = s.kayit.b if taraf == 'B' else s.kayit.a
    dogrular = [k for k, _ in satir]
    if not dogrular:
        return None
    dogru = rng.choice(dogrular)
    tum = {(k, tr) for k, tr, _ in _tum_satirlar(s)}
    # çeldiriciler: o tarafta yer almayan hesaplar (karşı taraftakiler + olayla ilgili akla gelebilecek hesaplar)
    karsi = [k for k, tr, _ in _tum_satirlar(s) if tr != taraf and (k, taraf) not in tum]
    cel = [k for k in dict.fromkeys(karsi + list(s.cel)) if (k, taraf) not in tum]
    o = _secenek(hs(dogru), [hs(k) for k in cel], rng)
    if not o:
        return None
    ne = 'borçlandırılır' if taraf == 'B' else 'alacaklandırılır'
    kok = s.metin + f'\nBu işlemin yevmiye kaydında aşağıdaki hesaplardan hangisi {ne}?'
    e = _dogru_kayit_metni(s) + ('\n' + s.acik if s.acik else '')
    return _sonuc(s, 'borc' if taraf == 'B' else 'alacak', kok, o, e, 'Yevmiye kaydı') | {'imza': ('fm', s.sablon, taraf, dogru) + tuple(s.imza)}


def b_borc(s, rng):
    return _taraf_sorusu(s, rng, 'B')


def b_alacak(s, rng):
    return _taraf_sorusu(s, rng, 'A')


def _ifade(k, tr, t):
    return f'{hs(k)} hesabı {tl(t)} {"borçlandırılır" if tr == "B" else "alacaklandırılır"}.'


def _yanlis_ifadeler(s, rng):
    gercek = set(_tum_satirlar(s)) | set(s.yasak_ifade)
    tutarlar = sorted({t for _, _, t in _tum_satirlar(s)})
    aday = []
    for k, tr, t in _tum_satirlar(s):
        aday.append((k, 'A' if tr == 'B' else 'B', t))                    # ters taraf
        for t2 in tutarlar:
            if t2 != t:
                aday.append((k, tr, t2))                                  # yanlış tutar
        for f in (1.2, 1 / 1.2, 2, 0.5):
            t3 = round(t * f, 2)
            if t3 > 0 and abs(t3 - round(t3)) < 0.005:
                aday.append((k, tr, t3))
    for k in s.cel:
        for tr in 'BA':
            aday.append((k, tr, rng.choice(tutarlar)))
    out = []
    for x in aday:
        if x not in gercek and x not in out and x[2] > 0:
            out.append(x)
    return out


def b_ifade(s, rng):
    sat = _tum_satirlar(s)
    if not sat:
        return None
    dogru = rng.choice(sat)
    yan = _yanlis_ifadeler(s, rng)
    # çeldiricileri çeşitlendir: aynı hesaptan en fazla iki ifade
    rng.shuffle(yan)
    sec, say = [], collections.Counter()
    for x in yan:
        if say[x[0]] < 2:
            sec.append(x)
            say[x[0]] += 1
        if len(sec) == 4:
            break
    if len(sec) < 4:
        return None
    o = [_ifade(*dogru)] + [_ifade(*x) for x in sec]
    if len(set(o)) < 5:
        return None
    kok = s.metin + '\nBu işlemin yevmiye kaydıyla ilgili aşağıdaki ifadelerden hangisi doğrudur?'
    e = 'Doğru kayıt:\n' + '\n'.join(k.metin() for k in _kayitlar(s)) + ('\n' + s.acik if s.acik else '')
    q = _sonuc(s, 'ifade', kok, o, e, 'Yevmiye kaydı')
    q['imza'] = ('fm', s.sablon, 'ifade', dogru) + tuple(s.imza)
    return q


def b_yanlis(s, rng):
    """Dört doğru ifade + bir yanlış ifade: 'hangisi yanlıştır?'"""
    sat = list(dict.fromkeys(_tum_satirlar(s)))
    if len(sat) < 4:
        return None
    yan = _yanlis_ifadeler(s, rng)
    if not yan:
        return None
    y = rng.choice(yan)
    dogrular = rng.sample(sat, 4)
    o = [_ifade(*y)] + [_ifade(*x) for x in dogrular]
    if len(set(o)) < 5:
        return None
    kok = s.metin + '\nBu işlemin yevmiye kaydıyla ilgili aşağıdaki ifadelerden hangisi yanlıştır?'
    e = 'Doğru kayıt:\n' + '\n'.join(k.metin() for k in _kayitlar(s)) + ('\n' + s.acik if s.acik else '')
    q = _sonuc(s, 'yanlis', kok, o, e, 'Yevmiye kaydı')
    q['imza'] = ('fm', s.sablon, 'yanlis', y) + tuple(s.imza)
    return q


def b_kullanilmaz(s, rng):
    kullanilan = sorted({k for k, _, _ in _tum_satirlar(s)})
    adaylar = [k for k in s.cel if k not in kullanilan]
    if len(kullanilan) < 4 or not adaylar:
        return None
    dogru = rng.choice(adaylar)
    o = [hs(dogru)] + [hs(k) for k in rng.sample(kullanilan, 4)]
    kok = s.metin + '\nBu işlemin yevmiye kayıtlarında aşağıdaki hesaplardan hangisi kullanılmaz?'
    e = 'Doğru kayıt:\n' + '\n'.join(k.metin() for k in _kayitlar(s)) + ('\n' + s.acik if s.acik else '')
    q = _sonuc(s, 'kullanilmaz', kok, o, e, 'Yevmiye kaydı')
    q['imza'] = ('fm', s.sablon, 'kullanilmaz', dogru) + tuple(s.imza)
    return q


def b_hesap(s, rng):
    if not s.hesap:
        return None
    i = rng.randrange(len(s.hesap))
    h = s.hesap[i]
    soru, dogru, cel, acik = h[:4]
    birim = h[4] if len(h) > 4 else 'TL'
    if birim == 'TL':
        f = tl
    elif birim == '%':
        f = lambda x: '%' + sayi(x)
    else:
        f = lambda x: sayi(x) + (' ' + birim if birim else '')
    if birim == 'TL' and abs(dogru - round(dogru)) < 0.005:
        cel = [round(x) for x in cel]
    o = _secenek(f(dogru), [f(x) for x in cel if x > 0 and abs(x - dogru) > 0.005], rng)
    if not o:
        return None
    q = _sonuc(s, 'hesap', s.metin + '\n' + soru, o, acik, 'Hesaplama')
    q['imza'] = ('fm', s.sablon, 'hesap', i) + tuple(s.imza)
    return q


def b_secim(s, rng):
    if not s.secim:
        return None
    i = rng.randrange(len(s.secim))
    h = s.secim[i]
    soru, dogru, cel, acik = h[:4]
    tip = h[4] if len(h) > 4 else 'Hesaplama'
    o = _secenek(dogru, cel, rng)
    if not o:
        return None
    kok = (s.metin + '\n' + soru) if s.metin else soru
    q = _sonuc(s, 'secim', kok, o, acik, tip)
    q['imza'] = ('fm', s.sablon, 'secim', i) + tuple(s.imza)
    return q


def b_islem(s, rng):
    if not s.islem or len(s.islem_cel) < 4 or not s.kayit:
        return None
    o = _secenek(s.islem, s.islem_cel, rng)
    if not o:
        return None
    kok = 'Aşağıdaki yevmiye kaydı hangi işleme aittir?\n' + s.kayit.metin()
    e = f'Kayıt, «{s.islem}» işlemine aittir.' + ('\n' + s.acik if s.acik else '')
    return _sonuc(s, 'islem', kok, o, e, 'Yevmiye kaydı')


BICIMLER = {'kayit': (b_kayit, 3.0), 'ifade': (b_ifade, 1.6), 'yanlis': (b_yanlis, 0.8), 'borc': (b_borc, 0.9),
            'alacak': (b_alacak, 0.9), 'kullanilmaz': (b_kullanilmaz, 0.9), 'hesap': (b_hesap, 3.6), 'islem': (b_islem, 0.7), 'secim': (b_secim, 3.6)}


def uygun_bicimler(s):
    kay = _kayitlar(s)
    u = set()
    if s.kayit and s.yanlis:
        u.add('kayit')
    if kay:
        u.update(['ifade', 'yanlis'])
    if s.kayit:
        u.update(['borc', 'alacak'])
        if s.islem and len(s.islem_cel) >= 4:
            u.add('islem')
    if kay and s.cel:
        u.add('kullanilmaz')
    if s.hesap:
        u.add('hesap')
    if s.secim:
        u.add('secim')
    return u


class Havuz:
    """Bir gruba ait şablonlardan soru üretir; az kullanılan şablon/biçim önceliklidir."""

    def __init__(self, sablonlar):
        self.sablonlar = sablonlar        # [(ad, fonksiyon(rng) -> S, ağırlık)]
        self.kullanim = collections.Counter()
        self.basarisiz = collections.Counter()

    def __call__(self, rng, yasak):
        adaylar = [(ad, fn, w) for ad, fn, w in self.sablonlar if 'fm:' + ad not in yasak]
        if not adaylar:
            return None
        for _ in range(12):
            agir = [w / (1 + self.kullanim[ad] + 0.5 * self.basarisiz[ad]) ** 1.5 for ad, _, w in adaylar]
            ad, fn, _ = rng.choices(adaylar, weights=agir)[0]
            s = fn(rng)
            if s is None or (s.aile and 'fm:aile:' + s.aile in yasak) or 'fm:' + s.sablon in yasak:
                continue
            uy = uygun_bicimler(s)
            bic = [(b, w / (1 + self.kullanim[(ad, b)])) for b, (_, w) in BICIMLER.items() if b not in s.yasak_bicim and b in uy]
            if not bic:
                continue
            for _ in range(8):
                b = rng.choices([x for x, _ in bic], weights=[w for _, w in bic])[0]
                q = BICIMLER[b][0](s, rng)
                if q:
                    self.kullanim[ad] += 1
                    self.kullanim[(ad, b)] += 1
                    return q
            self.basarisiz[ad] += 1
        return None


def denetle_kayitlar(sablonlar, rng, n=60):
    """Şablonların ürettiği kayıtların dengeli olduğunu ve çeldiricilerin doğrudan farklı olduğunu sınar."""
    hatalar = []
    for ad, fn, _ in sablonlar:
        for _ in range(n):
            s = fn(rng)
            if s is None:
                continue
            for k in _kayitlar(s):
                if not k.dengeli():
                    hatalar.append((ad, 'dengesiz', k.metin()))
            if s.kayit:
                for y in s.yanlis:
                    if y.anahtar() == s.kayit.anahtar():
                        hatalar.append((ad, 'çeldirici=doğru', y.metin()))
            for h in s.hesap:
                if h[1] <= 0:
                    hatalar.append((ad, 'hesap<=0', h[0]))
    return hatalar
