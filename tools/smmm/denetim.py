"""Muhasebe Denetimi — 1000 soru (50 deneme × 20). Çalıştırma: python3 tools/smmm/denetim.py"""
import random, datetime as dt, pathlib, sys, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import motor
from paketle import yaz

KOK = pathlib.Path(__file__).resolve().parent
SEED = 20261201
AYLAR = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık']
SIRKET = ['(A) AŞ', '(B) AŞ', '(K) AŞ', '(M) AŞ', '(T) AŞ', '(Y) AŞ', '(Z) AŞ', '(S) AŞ']
DENETCI = ['(X) Bağımsız Denetim AŞ', '(Q) Bağımsız Denetim AŞ', '(R) Bağımsız Denetim AŞ', '(W) Bağımsız Denetim AŞ']
TATIL = {(1, 1), (4, 23), (5, 1), (5, 19), (7, 15), (8, 30), (10, 29)}
BAYRAM = {dt.date(2026, 3, d) for d in range(19, 23)} | {dt.date(2026, 5, d) for d in range(26, 31)} | \
         {dt.date(2027, 3, d) for d in range(8, 12)} | {dt.date(2027, 5, d) for d in range(15, 20)}


def tarih(d):
    return f'{d.day} {AYLAR[d.month - 1]} {d.year}'


def is_gunu(d):
    return d.weekday() < 5 and (d.month, d.day) not in TATIL and d not in BAYRAM


def tl(n):
    return f'{int(round(n)):,}'.replace(',', '.') + ' TL'


def yuzde(x):
    s = f'{x * 100:.1f}'.rstrip('0').rstrip('.')
    return '%' + s.replace('.', ',')


def secenek(dogru, celdirici, rng):
    """Doğru cevap önde, 4 benzersiz çeldirici; motor doğruyu hedef konuma taşır."""
    c = [x for x in dict.fromkeys(celdirici) if x != dogru]
    if len(c) < 4:
        return None
    return [dogru] + rng.sample(c, 4)


# ----------------------------------------------------------------------------- vakalar
YANLISLIK = [
    'şüpheli ticari alacaklar için karşılık ayrılmamıştır',
    'kıdem tazminatı karşılığı finansal tablolara alınmamıştır',
    'stoklar net gerçekleşebilir değerinin üzerinde değerlenmiştir',
    'aleyhe sonuçlanması muhtemel bir dava için karşılık ayrılmamıştır',
    'maddi duran varlıklar için cari dönem amortismanı ayrılmamıştır',
    'yabancı para cinsinden borçlar dönem sonu kuruyla değerlenmemiştir',
    'yatırım amaçlı gayrimenkuller gerçeğe uygun değerlerinin üzerinde gösterilmiştir',
    'dönem sonunda gerçekleşmemiş satışlar hasılat olarak kaydedilmiştir',
]
KANIT = [
    'denetçi dönem sonu stok sayımına katılamamış ve alternatif prosedürlerle de yeterli kanıt elde edememiştir',
    'yönetim ticari alacaklar için teyit mektubu gönderilmesine izin vermemiş, alternatif prosedürler de uygulanamamıştır',
    'yurt dışındaki bir iştirakin finansal bilgilerine ve denetçisine erişim sağlanamamıştır',
    'muhasebe kayıtlarının bir kısmı yangında yok olmuş ve yeniden oluşturulamamıştır',
    'işletmenin hukuk müşavirinden davalara ilişkin bilgi alınamamış ve başka kanıt da elde edilememiştir',
]
GORUSLER = ['Olumlu görüş', 'Sınırlı olumlu görüş', 'Olumsuz görüş', 'Görüş bildirmekten kaçınma']


def v_gorus(rng, yasak):
    if 'v:gorus' in yasak:
        return None
    sirket = rng.choice(SIRKET)
    onem = rng.choice([400_000, 600_000, 800_000, 1_000_000, 1_500_000])
    tur = rng.choice(['y', 'y', 'k', 'k', 'gc', 'em'])
    if tur in ('y', 'k'):
        etki = rng.choice(['onemsiz', 'onemli', 'onemli', 'yaygin', 'yaygin'])
        if tur == 'y':
            durum = rng.choice(YANLISLIK)
            tutar = {'onemsiz': onem * rng.choice([0.05, 0.08, 0.1]), 'onemli': onem * rng.choice([1.5, 2, 2.5]),
                     'yaygin': onem * rng.choice([6, 8, 10])}[etki]
            ek = {'onemsiz': f'Yanlışlığın tutarı {tl(tutar)} olup önemlilik düzeyi {tl(onem)}dir; yönetim düzeltme yapmamıştır.',
                  'onemli': f'Yanlışlığın tutarı {tl(tutar)} olup önemlilik düzeyi {tl(onem)}dir; etkisi ilgili kalemle sınırlıdır ve finansal tabloların bütününe yayılmamaktadır.',
                  'yaygin': f'Yanlışlığın tutarı {tl(tutar)} olup önemlilik düzeyi {tl(onem)}dir; yanlışlık birçok kalemi etkilemekte ve finansal tabloların önemli bir kısmını temsil etmektedir.'}[etki]
            s = f'{sirket}\'nin finansal tablolarının denetiminde {durum}. {ek} Yönetim düzeltme yapmayı reddetmiştir. Denetçinin bildirmesi gereken görüş aşağıdakilerden hangisidir?'
            if etki == 'onemsiz':
                s = s.replace(' Yönetim düzeltme yapmayı reddetmiştir.', '')
            dogru = {'onemsiz': GORUSLER[0], 'onemli': GORUSLER[1], 'yaygin': GORUSLER[2]}[etki]
            gerekce = {'onemsiz': 'Yanlışlık önemlilik düzeyinin altında kaldığından görüşün değiştirilmesi gerekmez; olumlu görüş verilir.',
                       'onemli': 'Yanlışlık önemli ancak yaygın değildir; BDS 705\'e göre sınırlı olumlu görüş verilir. Yaygın olsaydı olumsuz görüş verilirdi.',
                       'yaygin': 'Yeterli kanıt elde edilmiş ve yanlışlık hem önemli hem yaygındır; BDS 705\'e göre olumsuz görüş verilir. Kanıt elde edilemeseydi görüş bildirmekten kaçınılırdı.'}[etki]
        else:
            durum = rng.choice(KANIT)
            ek = {'onemsiz': f'İlgili kalemin toplam tutarı önemlilik düzeyinin ({tl(onem)}) altındadır.',
                  'onemli': 'Tespit edilemeyen olası yanlışlıkların etkileri önemli olabilir ancak yaygın değildir.',
                  'yaygin': 'Tespit edilemeyen olası yanlışlıkların etkileri hem önemli hem de yaygın olabilir.'}[etki]
            s = f'{sirket}\'nin denetiminde {durum}. {ek} Denetçinin bildirmesi gereken görüş aşağıdakilerden hangisidir?'
            dogru = {'onemsiz': GORUSLER[0], 'onemli': GORUSLER[1], 'yaygin': GORUSLER[3]}[etki]
            gerekce = {'onemsiz': 'Kanıt elde edilemeyen kalem önemli olmadığından görüşün değiştirilmesi gerekmez.',
                       'onemli': 'Yeterli ve uygun kanıt elde edilememiş, olası etkiler önemli fakat yaygın değildir; sınırlı olumlu görüş verilir.',
                       'yaygin': 'Yeterli ve uygun kanıt elde edilememiş, olası etkiler önemli ve yaygındır; görüş bildirmekten kaçınılır. Bu durumda olumsuz görüş verilmez; olumsuz görüş, kanıt elde edilip yanlışlık önemli ve yaygın bulunduğunda verilir.'}[etki]
        cel = [g for g in GORUSLER if g != dogru] + ['Olumlu görüş ve dikkat çekme paragrafı']
        o = [dogru] + cel
        imza = ('gorus', tur, etki, durum[:30], onem)
    elif tur == 'gc':
        alt = rng.choice(['acik', 'yetersiz', 'uygunsuz'])
        if alt == 'acik':
            s = f'{sirket}\'nin işletmenin sürekliliği konusunda önemli bir belirsizlik bulunmaktadır. Yönetim bu belirsizliği ve planlarını finansal tablo dipnotlarında yeterli şekilde açıklamıştır. BDS 570\'e göre denetçinin raporlaması nasıl olmalıdır?'
            dogru = 'Olumlu görüş; raporda "İşletmenin Sürekliliğine İlişkin Önemli Belirsizlik" bölümüne yer verilir'
            gerekce = 'Önemli belirsizlik yeterince açıklandığında görüş değiştirilmez; raporda ayrı bir "İşletmenin Sürekliliğine İlişkin Önemli Belirsizlik" bölümü yer alır.'
            cel = ['Sınırlı olumlu görüş', 'Olumsuz görüş', 'Görüş bildirmekten kaçınma', 'Olumlu görüş; ek bir bölüme gerek yoktur']
        elif alt == 'yetersiz':
            s = f'{sirket}\'nin işletmenin sürekliliği konusunda önemli bir belirsizlik bulunmaktadır. Yönetim bu belirsizliği dipnotlarda açıklamamıştır; açıklama eksikliğinin etkileri önemli ancak yaygın değildir. BDS 570\'e göre denetçinin görüşü ne olmalıdır?'
            dogru = 'Sınırlı olumlu görüş'
            gerekce = 'Önemli belirsizlik yeterince açıklanmamışsa denetçi duruma göre sınırlı olumlu veya olumsuz görüş verir; etkiler yaygın olmadığından sınırlı olumlu görüş verilir.'
            cel = ['Olumlu görüş; raporda "İşletmenin Sürekliliğine İlişkin Önemli Belirsizlik" bölümüne yer verilir', 'Görüş bildirmekten kaçınma', 'Olumlu görüş ve dikkat çekme paragrafı', 'Olumlu görüş']
        else:
            s = f'{sirket} dönem sonundan sonra faaliyetlerini sona erdirme kararı almış olmasına rağmen finansal tablolarını işletmenin sürekliliği esasına göre hazırlamıştır. BDS 570\'e göre denetçinin görüşü ne olmalıdır?'
            dogru = 'Olumsuz görüş'
            gerekce = 'İşletmenin sürekliliği esasının kullanılması uygun değilken tablolar bu esasa göre hazırlanmışsa denetçi olumsuz görüş verir.'
            cel = ['Olumlu görüş', 'Sınırlı olumlu görüş', 'Görüş bildirmekten kaçınma', 'Olumlu görüş ve dikkat çekme paragrafı']
        o = [dogru] + cel
        imza = ('gorus', 'gc', alt, sirket)  # metin önem düzeyine bağlı değil; aynı metin iki kez çıkmasın
    else:
        alt = rng.choice(['dikkat', 'diger', 'denetlenmemis'])
        if alt == 'dikkat':
            olay = rng.choice(['dönem sonrasında meydana gelen ve üretimi aylarca durduran bir sel felaketi',
                               'sonucu belirsiz önemli bir vergi davası', 'dönem sonrasında gerçekleşen önemli bir birleşme'])
            s = f'{sirket}\'nin finansal tablolarında, {olay} yeterli şekilde açıklanmıştır. Denetçi bu konunun kullanıcıların anlayışı için temel nitelikte olduğunu düşünmektedir. Tablolarda başka bir sorun yoktur. Denetçinin raporu nasıl olmalıdır?'
            dogru = 'Olumlu görüş ve dikkat çekme paragrafı'
            gerekce = 'Tablolarda uygun şekilde açıklanmış ve kullanıcılar için temel nitelikte olan konuya dikkat çekme paragrafıyla dikkat çekilir; görüş değiştirilmez (BDS 706).'
            cel = ['Sınırlı olumlu görüş', 'Olumsuz görüş', 'Görüş bildirmekten kaçınma', 'Olumlu görüş ve diğer hususlar paragrafı']
            imza = ('gorus', 'em', olay[:20], sirket)
        elif alt == 'diger':
            s = f'{sirket}\'nin önceki dönem finansal tabloları başka bir denetçi tarafından denetlenmiş ve olumlu görüş verilmiştir. Cari dönem tablolarında sorun bulunmamaktadır. Denetçi önceki dönemin başka bir denetçi tarafından denetlendiğini raporunda belirtmek istemektedir. Bu durum raporda hangi şekilde yer alır?'
            dogru = 'Olumlu görüş ve diğer hususlar paragrafı'
            gerekce = 'Tablolarda açıklanması gerekmeyen ancak raporun anlaşılmasıyla ilgili konular diğer hususlar paragrafında belirtilir; görüş değişmez (BDS 706, BDS 710).'
            cel = ['Olumlu görüş ve dikkat çekme paragrafı', 'Sınırlı olumlu görüş', 'Görüş bildirmekten kaçınma', 'Olumsuz görüş']
            imza = ('gorus', 'om', sirket)
        else:
            s = f'{sirket}\'nin önceki dönem finansal tabloları denetlenmemiştir. Cari dönem tablolarında sorun bulunmamakta olup açılış bakiyeleri için yeterli kanıt elde edilmiştir. BDS 710\'a göre denetçi raporunda bu duruma nasıl yer verir?'
            dogru = 'Olumlu görüş ve önceki dönem bilgilerinin denetlenmediğini belirten diğer hususlar paragrafı'
            gerekce = 'Önceki dönem tabloları denetlenmemişse karşılaştırmalı bilgilerin denetlenmediği diğer hususlar paragrafında belirtilir; açılış bakiyeleri için kanıt elde edildiğinden görüş değişmez.'
            cel = ['Görüş bildirmekten kaçınma', 'Sınırlı olumlu görüş', 'Olumlu görüş ve dikkat çekme paragrafı', 'Olumsuz görüş']
            imza = ('gorus', 'unaud', sirket)
        o = [dogru] + cel
    if len(set(o)) < 5:
        return None
    return dict(konu='Görüş türleri', tip='Vaka', s=s, o=o, e=gerekce, ref='BDS 705, BDS 706, BDS 570', c='2026/2',
                fids=['v:gorus'], imza=imza)


def v_rotasyon(rng, yasak):
    if 'v:rot' in yasak:
        return None
    sirket, firma = rng.choice(SIRKET), rng.choice(DENETCI)
    tur = rng.choice(['ilk', 'ilk', 'kalan', 'ag'])
    if tur == 'ilk':
        bas = rng.randint(2012, 2018)
        son = bas + 6
        s = f'{firma}, {sirket}\'nin {bas}–{son} hesap dönemlerine ait finansal tablolarını kesintisiz olarak denetlemiştir. Bağımsız Denetim Yönetmeliği\'ne göre {firma}\'nin {sirket}\'nin denetimini yeniden üstlenebileceği ilk hesap dönemi hangisidir?'
        dogru = str(son + 4)
        o = secenek(dogru, [str(son + 1), str(son + 2), str(son + 3), str(son + 5), str(son + 6)], rng)
        e = f'Son on yılda yedi yıl ({bas}–{son}) denetim yapıldığından üç yıl ({son + 1}, {son + 2} ve {son + 3}) geçmedikçe aynı işletmenin denetimi üstlenilemez; ilk uygun dönem {son + 4}.'
        imza = ('rot', 'ilk', bas, sirket)
    elif tur == 'kalan':
        n = rng.choice([3, 4, 5, 6])
        son = rng.randint(2022, 2025)
        bas = son - n + 1
        s = f'{firma}, {sirket}\'nin {bas}–{son} hesap dönemlerini ({n} yıl) kesintisiz denetlemiştir; daha önce bu işletmenin denetimini yapmamıştır. Bağımsız Denetim Yönetmeliği\'ne göre {firma}, {son + 1} hesap döneminden başlayarak bu işletmeyi en fazla kaç yıl daha kesintisiz denetleyebilir?'
        dogru = f'{7 - n} yıl'
        o = secenek(dogru, [f'{x} yıl' for x in range(1, 8) if x != 7 - n], rng)
        e = f'Son on yıllık dönemde yedi yıl denetim yapılan işletmenin denetimi üç yıl ara verilmeden yeniden üstlenilemez. {n} yıl denetim yapıldığından en fazla {7 - n} yıl daha denetim yapılabilir; ardından üç yıl beklenir.'
        imza = ('rot', 'kalan', n, son, sirket)
    else:
        a = rng.randint(2016, 2019)
        b = a + rng.choice([2, 3, 4])
        son = a + 6
        s = (f'Denetçi (D), {a}–{b - 1} yıllarında (A) Bağımsız Denetim AŞ\'de, {b}–{son} yıllarında ise aynı denetim ağında yer alan '
             f'(B) Bağımsız Denetim AŞ\'de {sirket}\'nin denetim ekibinde görev almıştır. Bağımsız Denetim Yönetmeliği\'ne göre (D)\'nin {sirket}\'nin denetiminde yeniden görev alabileceği ilk hesap dönemi hangisidir?')
        dogru = str(son + 4)
        o = secenek(dogru, [str(son + 1), str(son + 2), str(son + 3), str(son + 5), str(b + 4)], rng)
        e = f'Rotasyon sürelerinin hesabında aynı ağdaki kuruluşlarda ve denetçinin aynı işletmede geçirdiği süreler birlikte dikkate alınır: {a}–{son} toplam yedi yıl. Üç yıl ({son + 1}–{son + 3}) geçmedikçe görev alınamaz; ilk uygun dönem {son + 4}.'
        imza = ('rot', 'ag', a, b, sirket)
    if not o:
        return None
    return dict(konu='Denetim kısıtlamaları ve rotasyon', tip='Vaka', s=s, o=o, e=e, ref='BDY md. 26', c='2026/1',
                fids=['v:rot'], imza=imza)


def v_sorumlu(rng, yasak):
    if 'v:sor' in yasak:
        return None
    tur = rng.choice(['sorumlu', 'sorumlu', 'unvan'])
    if tur == 'sorumlu':
        t = rng.choice([7, 8, 9, 11, 12, 13, 14, 16, 18, 20])
        s = f'Bağımsız denetçi (D)\'nin {t} yıllık mesleki tecrübesi bulunmaktadır. Diğer şartları sağladığı varsayıldığında, Bağımsız Denetim Yönetmeliği\'ne göre (D) hangi denetimlerde sorumlu denetçi olarak görevlendirilebilir?'
        sec = ['Hiçbir denetimde sorumlu denetçi olarak görevlendirilemez', 'Yalnızca KAYİK dışındaki işletmelerin denetiminde',
               'KAYİK dahil tüm işletmelerin denetiminde', 'Yalnızca KAYİK\'lerin denetiminde', 'Yalnızca bankaların denetiminde']
        dogru = sec[0] if t < 10 else sec[1] if t < 15 else sec[2]
        o = [dogru] + [x for x in sec if x != dogru]
        e = f'Sorumlu denetçi olabilmek için KAYİK denetimlerinde en az 15, diğer denetimlerde en az 10 yıllık mesleki tecrübe gerekir. {t} yıllık tecrübe ile: {dogru.lower()}.'
        imza = ('sor', t)
        ref = 'BDY md. 28'
    else:
        t = rng.choice([2, 4, 5, 7, 8, 9, 11, 12])
        s = f'Denetçi (D) denetçilikte {t} yılını doldurmuştur. Bağımsız Denetim Yönetmeliği\'nin denetim ekiplerine ilişkin hükümleri dikkate alındığında (D)\'ye verilebilecek en üst unvan hangisidir?'
        sec = ['Denetçi', 'Kıdemli denetçi', 'Başdenetçi', 'Uzman denetçi', 'Kıdemli başdenetçi']
        dogru = sec[0] if t < 6 else sec[1] if t < 10 else sec[2]
        o = [dogru] + [x for x in sec if x != dogru]
        e = f'Denetçilikte altı yılını doldurmayanlara kıdemli denetçi, on yılını doldurmayanlara başdenetçi unvanı verilemez. {t} yıl ile verilebilecek en üst unvan: {dogru.lower()}.'
        imza = ('unvan', t)
        ref = 'BDY md. 27'
    return dict(konu='Sorumlu denetçi', tip='Vaka', s=s, o=o, e=e, ref=ref, c='2026/1', fids=['v:sor'], imza=imza)


def gun_sec(rng, yil, ofset, ileri=True):
    for _ in range(200):
        d = dt.date(yil, rng.randint(1, 12), rng.randint(1, 28))
        son = d + dt.timedelta(days=ofset) if ileri else d - dt.timedelta(days=ofset)
        if is_gunu(son) and is_gunu(d):
            return d, son
    return None, None


def v_tarih(rng, yasak):
    if 'v:tar' in yasak:
        return None
    sirket, firma = rng.choice(SIRKET), rng.choice(DENETCI)
    tur = rng.choice(['secim', 'sozbil', 'fesih', 'degisiklik', 'rapor', 'rapor', 'seffaf', 'gelir'])
    yil = rng.choice([2026, 2027])
    if tur == 'secim':
        d, son = gun_sec(rng, yil, 60)
        s = f'{sirket}\'nin genel kurulu {tarih(d)} tarihinde {firma}\'yi denetçi olarak seçmiştir. Bağımsız Denetim Yönetmeliği\'ne göre denetim sözleşmesi en geç hangi tarihe kadar imzalanmalıdır?'
        alt = [d + dt.timedelta(days=x) for x in (10, 30, 45, 90)]
        e = f'Denetim sözleşmesi denetçinin seçilmesinden itibaren en geç 60 gün içinde imzalanır: {tarih(d)} + 60 gün = {tarih(son)}.'
        konu, ref = 'Denetim sözleşmesi', 'BDY md. 29'
    elif tur == 'sozbil':
        d, son = gun_sec(rng, yil, 30)
        s = f'{firma} ile {sirket} arasındaki denetim sözleşmesi {tarih(d)} tarihinde imzalanmıştır. Bağımsız Denetim Yönetmeliği\'ne göre sözleşme Kuruma en geç hangi tarihe kadar bildirilmelidir?'
        alt = [d + dt.timedelta(days=x) for x in (10, 15, 45, 60)]
        e = f'Denetim sözleşmeleri imzalandıkları tarihten itibaren 30 gün içinde Kuruma bildirilir: {tarih(d)} + 30 gün = {tarih(son)}.'
        konu, ref = 'Bildirimler', 'BDY md. 34'
    elif tur == 'fesih':
        d, son = gun_sec(rng, yil, 10)
        s = f'{firma}, {sirket} ile yaptığı denetim sözleşmesini haklı sebeple {tarih(d)} tarihinde feshetmiştir. Fesih Kuruma en geç hangi tarihe kadar yazılı olarak bildirilmelidir?'
        alt = [d + dt.timedelta(days=x) for x in (3, 7, 15, 30)]
        e = f'Sözleşmenin feshi 10 gün içinde yazılı olarak Kuruma bildirilir: {tarih(d)} + 10 gün = {tarih(son)}.'
        konu, ref = 'Denetim sözleşmesi', 'BDY md. 29, 34'
    elif tur == 'degisiklik':
        d, son = gun_sec(rng, yil, 10)
        s = f'{firma}\'nin ortaklık yapısında {tarih(d)} tarihinde değişiklik olmuştur. Bağımsız Denetim Yönetmeliği\'ne göre bu değişiklik Kuruma en geç hangi tarihe kadar bildirilmelidir?'
        alt = [d + dt.timedelta(days=x) for x in (5, 15, 30, 60)]
        e = f'Kuruma daha önce bildirilen bilgilerdeki değişiklikler, değişikliği izleyen 10 gün içinde bildirilir: {tarih(d)} + 10 gün = {tarih(son)}.'
        konu, ref = 'Bildirimler', 'BDY md. 34'
    elif tur == 'rapor':
        for _ in range(100):
            gk = dt.date(yil, rng.choice([3, 4, 5]), rng.randint(1, 28))
            son = gk - dt.timedelta(days=20)
            if is_gunu(gk) and is_gunu(son):
                break
        d = gk
        s = f'{sirket}\'nin {yil - 1} hesap dönemine ilişkin olağan genel kurul toplantısı {tarih(gk)} tarihinde yapılacaktır. Bağımsız Denetim Yönetmeliği\'ne göre denetim raporu en geç hangi tarihte yönetim organına teslim edilmelidir?'
        alt = [gk - dt.timedelta(days=x) for x in (3, 7, 10, 15, 30)][:4]
        e = f'TTK uyarınca yapılan denetimlerde rapor, olağan genel kurul toplantısından en az 20 gün önce yönetim organına teslim edilir: {tarih(gk)} − 20 gün = {tarih(son)}.'
        konu, ref = 'Raporlama yükümlülüğü', 'BDY md. 30'
    elif tur == 'seffaf':
        d = None
        son = dt.date(yil + 1, 4, 30)
        s = f'{firma}, {yil} takvim yılında KAYİK niteliğindeki işletmelerin denetimini yapmıştır. Bağımsız Denetim Yönetmeliği\'ne göre {yil} yılına ilişkin şeffaflık raporu en geç hangi tarihe kadar Kuruma bildirilip internet sitesinde yayımlanmalıdır?'
        alt = [dt.date(yil + 1, 1, 31), dt.date(yil + 1, 3, 31), dt.date(yil + 1, 5, 31), dt.date(yil + 1, 6, 30)]
        e = f'Şeffaflık raporu, KAYİK denetimi yapılan takvim yılını izleyen yılın dördüncü ayının sonuna kadar bildirilir ve yayımlanır: {tarih(son)}. Rapor beş yıl süreyle kamuya açık tutulur.'
        konu, ref = 'Şeffaflık raporu', 'BDY md. 36'
    else:
        d = None
        son = dt.date(yil + 1, 5, 15)
        s = f'{firma}\'nin {yil} takvim yılına ait gelirlerinin Bağımsız Denetim Yönetmeliği uyarınca Kuruma bildirilmesi gereken son tarih hangisidir?'
        alt = [dt.date(yil + 1, 3, 31), dt.date(yil + 1, 4, 30), dt.date(yil + 1, 5, 31), dt.date(yil + 1, 6, 30)]
        e = f'Önceki takvim yılına ait gelirler Mayıs ayının on beşinci günü sonuna kadar bildirilir: {tarih(son)}.'
        konu, ref = 'Bildirimler', 'BDY md. 34'
    if son is None:
        return None
    o = [tarih(son)] + [tarih(x) for x in alt]
    if len(set(o)) < 5:
        return None
    return dict(konu=konu, tip='Vaka', s=s, o=o, e=e, ref=ref, fids=['v:tar'], imza=('tar', tur, d or yil, son))


def v_egitim(rng, yasak):
    if 'v:egt' in yasak:
        return None
    for _ in range(200):
        durum = rng.choice(['tamam', 'yillik', 'toplam', 'etik'])
        y = [rng.randint(20, 28) for _ in range(3)]
        etik = rng.randint(5, 8)
        if durum == 'yillik':
            y[rng.randrange(3)] = rng.randint(12, 18)
        if durum == 'etik':
            etik = rng.randint(2, 4)
        temel = sum(y)
        if durum == 'toplam':
            destek = rng.randint(max(0, 100 - temel), 119 - temel)
        else:
            destek = rng.randint(max(0, 120 - temel), 70)
        toplam = temel + min(destek, 60)
        hatalar = []
        if min(y) < 20:
            hatalar.append('yillik')
        if toplam < 120:
            hatalar.append('toplam')
        if etik < 5:
            hatalar.append('etik')
        if (durum == 'tamam' and not hatalar) or hatalar == [durum]:
            break
    else:
        return None
    yillar = rng.choice([(2023, 2024, 2025), (2024, 2025, 2026)])
    s = (f'Bağımsız denetçi (D)\'nin {yillar[0]}–{yillar[2]} üç yıllık dönemindeki sürekli eğitim kredileri şöyledir: temel mesleki konulardan '
         f'{yillar[0]} yılında {y[0]}, {yillar[1]} yılında {y[1]}, {yillar[2]} yılında {y[2]} kredi (bunların toplam {etik} kredisi Etik Kurallar konusundan); '
         f'destekleyici konulardan toplam {destek} kredi. Sürekli Eğitim Tebliği\'ne göre aşağıdakilerden hangisi doğrudur?')
    sec = {'tamam': 'Sürekli eğitim yükümlülüğü tamamlanmıştır.',
           'yillik': 'Temel mesleki konulardan her yıl en az 20 kredi şartı sağlanmadığından yükümlülük tamamlanmamıştır.',
           'toplam': 'Üç yıllık dönemde 120 kredi şartı sağlanmadığından yükümlülük tamamlanmamıştır.',
           'etik': 'Etik Kurallar konusundan en az 5 kredi şartı sağlanmadığından yükümlülük tamamlanmamıştır.',
           'cap': 'Destekleyici konulardan en az 70 kredi alınması gerektiğinden yükümlülük tamamlanmamıştır.'}
    dogru = sec[durum]
    o = [dogru] + [v for k, v in sec.items() if k != durum]
    e = (f'Koşullar: her yıl temel konulardan en az 20 kredi ({", ".join(map(str, y))}), üç yılda en az 60 temel kredi ({temel}), '
         f'destekleyici kredilerin en çok 60\'ı sayılarak toplam en az 120 kredi ({temel} + {min(destek, 60)} = {toplam}) ve Etik Kurallar\'dan en az 5 kredi ({etik}). '
         f'Sonuç: {dogru}')
    return dict(konu='Sürekli eğitim', tip='Vaka', s=s, o=o, e=e, ref='Sürekli Eğitim Tebliği md. 5', fids=['v:egt'],
                imza=('egt', tuple(y), etik, destek))


YAPTIRIM = {
    'İkaz': ['personelinden yazılı bağımsızlık, tarafsızlık ve sır saklama taahhüdü almamıştır'],
    'Uyarı': ['mesleki sorumluluk sigortası yaptırmamıştır', 'KAYİK denetimi yaptığı yıla ilişkin şeffaflık raporunu yayımlamamıştır',
              'Kuruma yapması gereken bildirimleri zamanında yapmamıştır', 'sürekli eğitimini tamamlamamış bir denetçiyi denetim ekibinde çalıştırmıştır',
              'denetim raporunu zamanında teslim etmemiştir', 'Kurumun belirlediği ücret tarifesine uymamıştır',
              'bağımsızlığa yönelik tehditleri ele almamış ve belgelememiştir'],
    'Faaliyetin kısıtlanması': ['reklam yasağına aykırı olarak gazetede ücretli ilan vermiştir', 'meslektaşlarını zarara uğratacak şekilde haksız rekabette bulunmuştur'],
    'Faaliyet izninin askıya alınması': ['rotasyon hükmüne aykırı olarak aynı işletmenin denetimini üstlenmiştir',
                                         'denetim ekibini Yönetmelikte öngörülen asgari şartlara uymadan oluşturmuştur',
                                         'sorumlu denetçi şartlarını taşımayan bir denetçiyi sorumlu denetçi olarak görevlendirmiştir',
                                         'özen göstermeden gerçeğe aykırı görüş bildirmiştir',
                                         'denetlediği işletmeye tasdik ve vergi danışmanlığı dışında yönetim danışmanlığı hizmeti vermiştir'],
    'Faaliyet izninin iptali': ['yetkilendirmeyi gerçeğe aykırı beyanla almıştır', 'kasıtlı olarak gerçeğe aykırı görüş bildirmiştir',
                                'yetkilendirme şartlarını sonradan kaybetmiştir'],
}


def v_yaptirim(rng, yasak):
    if 'v:yap' in yasak:
        return None
    dogru = rng.choice(list(YAPTIRIM))
    eylem = rng.choice(YAPTIRIM[dogru])
    firma = rng.choice(DENETCI)
    s = f'{firma} {eylem}. Bağımsız Denetim Yönetmeliği\'ne göre bu eylem için öngörülen idari yaptırım aşağıdakilerden hangisidir?'
    o = [dogru] + [x for x in YAPTIRIM if x != dogru]
    sure = {'Faaliyetin kısıtlanması': ' Kısıtlama iki yıla kadar uygulanır.', 'Faaliyet izninin askıya alınması': ' Askı iki yıla kadar uygulanır.',
            'Faaliyet izninin iptali': ' İptal süresizdir.'}.get(dogru, '')
    e = f'BDY md. 39–42\'deki sınıflandırmaya göre bu eylem için öngörülen yaptırım: {dogru.lower()}.{sure} Kurul gerekçesini belirterek bir alt yaptırıma karar verebilir.'
    return dict(konu='İdari yaptırımlar', tip='Vaka', s=s, o=o, e=e, ref='BDY md. 39-42', fids=['v:yap'], imza=('yap', eylem))


def h_onemlilik(rng, yasak):
    if 'h:onem' in yasak:
        return None
    baz, oranlar = rng.choice([('vergi öncesi kârın', [0.05]), ('hasılatın', [0.01, 0.005]), ('toplam varlıkların', [0.01, 0.02])])
    oran = rng.choice(oranlar)
    onem_hedef = rng.choice([200_000, 300_000, 400_000, 500_000, 600_000, 800_000, 1_000_000, 1_200_000])
    tutar = onem_hedef / oran
    po = rng.choice([0.75, 0.6, 0.5])
    aco = rng.choice([0.05, 0.03])
    onem = onem_hedef
    perf = onem * po
    acik = onem * aco
    sor = rng.choice(['perf', 'perf', 'acik', 'onem'])
    sirket = rng.choice(SIRKET)
    s = (f'{sirket}\'nin denetiminde denetçi; önemliliği {baz} {yuzde(oran)}\'i, performans önemliliğini önemliliğin {yuzde(po)}\'i, '
         f'açıkça önemsiz eşiğini ise önemliliğin {yuzde(aco)}\'i olarak belirlemiştir. İlgili tutar {tl(tutar)} olduğuna göre '
         + {'perf': 'performans önemliliği', 'acik': 'açıkça önemsiz eşik', 'onem': 'finansal tabloların bütünü için önemlilik'}[sor]
         + ' kaç TL\'dir?')
    dogru = {'perf': perf, 'acik': acik, 'onem': onem}[sor]
    aday = [onem, perf, acik, tutar * po, onem * (1 - po), perf * aco, onem * 2, onem / 2, tutar * aco]
    cel = [tl(x) for x in aday if abs(x - dogru) > 1]
    o = secenek(tl(dogru), cel, rng)
    if not o:
        return None
    e = (f'Önemlilik = {tl(tutar)} × {yuzde(oran)} = {tl(onem)}. Performans önemliliği = {tl(onem)} × {yuzde(po)} = {tl(perf)}. '
         f'Açıkça önemsiz eşik = {tl(onem)} × {yuzde(aco)} = {tl(acik)}. Performans önemliliği, önemlilikten düşük belirlenir (BDS 320).')
    return dict(konu='Önemlilik (BDS 320, BDS 450)', tip='Hesaplama', s=s, o=o, e=e, ref='BDS 320, BDS 450', fids=['h:onem'],
                imza=('onem', baz, oran, onem_hedef, po, aco, sor))


def h_risk(rng, yasak):
    if 'h:risk' in yasak:
        return None
    kombi = [(0.05, 0.5, 0.4), (0.06, 0.6, 0.5), (0.04, 0.8, 0.5), (0.05, 1.0, 0.5), (0.03, 0.6, 0.25), (0.06, 0.8, 0.25),
             (0.05, 0.5, 0.5), (0.04, 0.5, 0.4), (0.06, 1.0, 0.6), (0.05, 0.8, 0.25)]
    ar, ir, cr = rng.choice(kombi)
    tr = ar / (ir * cr)
    s = (f'Denetçi, bir hesap bakiyesi için doğal riski {yuzde(ir)}, kontrol riskini {yuzde(cr)} olarak değerlendirmiş ve kabul edilebilir denetim riskini '
         f'{yuzde(ar)} olarak belirlemiştir. "Denetim riski = Doğal risk × Kontrol riski × Tespit riski" modeline göre kabul edilebilir tespit riski kaçtır?')
    aday = [ar * ir * cr, ir * cr, ar / ir, ar / cr, 1 - tr, tr * 2, tr / 2]
    cel = [yuzde(x) for x in aday if abs(x - tr) > 1e-9 and 0 < x <= 1]
    o = secenek(yuzde(tr), cel, rng)
    if not o:
        return None
    e = (f'Tespit riski = Denetim riski ÷ (Doğal risk × Kontrol riski) = {yuzde(ar)} ÷ ({yuzde(ir)} × {yuzde(cr)}) = {yuzde(tr)}. '
         'Önemli yanlışlık riski (doğal × kontrol) yükseldikçe kabul edilebilir tespit riski düşer ve daha fazla maddi doğrulama gerekir.')
    return dict(konu='Denetim riski', tip='Hesaplama', s=s, o=o, e=e, ref='BDS 200, BDS 330', fids=['h:risk'], imza=('risk', ar, ir, cr))


def h_ornek(rng, yasak):
    if 'h:orn' in yasak:
        return None
    tur = rng.choice(['aralik', 'yansit', 'yansit'])
    if tur == 'aralik':
        aralik = rng.choice([50_000, 80_000, 100_000, 120_000, 150_000, 200_000, 250_000])
        n = rng.choice([40, 50, 60, 75, 80])
        kitle = aralik * n
        s = f'Ticari alacaklar kitlesinin defter değeri {tl(kitle)}\'dir. Denetçi parasal birim örneklemesi ile {n} birimlik bir örneklem seçecektir. Örnekleme aralığı kaç TL olur?'
        dogru = aralik
        aday = [aralik * 2, aralik // 2, aralik * 1.5, aralik * 0.75, kitle // (n // 2)]
        e = f'Örnekleme aralığı = kitlenin defter değeri ÷ örneklem büyüklüğü = {tl(kitle)} ÷ {n} = {tl(aralik)}. Seçim, rastgele bir başlangıç noktasından itibaren her {tl(aralik)}\'de bir yapılır.'
        imza = ('orn', 'ar', aralik, n)
    else:
        oran = rng.choice([0.02, 0.025, 0.03, 0.04, 0.05])
        ornek = rng.choice([1_000_000, 2_000_000, 2_500_000, 4_000_000])
        kitle = ornek * rng.choice([4, 5, 6, 8, 10])
        hata = ornek * oran
        dogru = kitle * oran
        s = (f'Denetçi, defter değeri toplamı {tl(ornek)} olan örneklem kalemlerinde toplam {tl(hata)} fazla gösterim tespit etmiştir. '
             f'Kitlenin defter değeri {tl(kitle)}\'dir. Oran yöntemine göre kitleye yansıtılan tahmini yanlışlık kaç TL\'dir?')
        aday = [hata, (kitle - ornek) * oran, dogru + hata, dogru / 2, dogru * 2]
        e = f'Yanlışlık oranı = {tl(hata)} ÷ {tl(ornek)} = {yuzde(oran)}. Kitleye yansıtılan yanlışlık = {yuzde(oran)} × {tl(kitle)} = {tl(dogru)} (BDS 530: örneklemde bulunan yanlışlıklar kitleye yansıtılır).'
        imza = ('orn', 'yn', oran, ornek, kitle)
    cel = [tl(x) for x in aday if abs(x - dogru) > 1]
    o = secenek(tl(dogru), cel, rng)
    if not o:
        return None
    return dict(konu='Denetim örneklemesi (BDS 530)', tip='Hesaplama', s=s, o=o, e=e, ref='BDS 530', fids=['h:orn'], imza=imza)


OZEL = {'v_gorus': v_gorus, 'v_rotasyon': v_rotasyon, 'v_sorumlu': v_sorumlu, 'v_tarih': v_tarih, 'v_egitim': v_egitim,
        'v_yaptirim': v_yaptirim, 'h_onemlilik': h_onemlilik, 'h_risk': h_risk, 'h_ornek': h_ornek}

KOTA = {'Kavramlar': 150, 'Yetkilendirme': 150, 'Faaliyet': 190, 'Gözetim': 50, 'Etik/KYS': 100, 'Risk': 190, 'Kanıt': 100, 'Rapor': 70}
BICIM = {
    'Kavramlar': [('y5', 3), ('d5', 1.5), ('oncul', 2), ('kume', 0.6), ('tanim', 3)],
    'Yetkilendirme': [('y5', 3), ('d5', 1.5), ('oncul', 2), ('kume', 1.6), ('sayi', 2), ('v_sorumlu', 1.2)],
    'Faaliyet': [('y5', 3), ('d5', 1.5), ('oncul', 2), ('kume', 1.6), ('sayi', 2.2), ('v_rotasyon', 1), ('v_tarih', 1.4), ('v_egitim', 0.8)],
    'Gözetim': [('y5', 2), ('d5', 1), ('oncul', 1), ('kume', 1.6), ('sayi', 1.2), ('v_yaptirim', 2.4)],
    'Etik/KYS': [('y5', 3), ('d5', 1.5), ('oncul', 2), ('kume', 1), ('tanim', 2.4), ('sayi', 0.4)],
    'Risk': [('y5', 3), ('d5', 1.5), ('oncul', 2), ('kume', 1.6), ('tanim', 1.2), ('sayi', 0.4), ('h_onemlilik', 1), ('h_risk', 0.6)],
    'Kanıt': [('y5', 3), ('d5', 1.5), ('oncul', 2), ('kume', 1.4), ('tanim', 1.6), ('sayi', 0.8), ('h_ornek', 1)],
    'Rapor': [('y5', 2), ('d5', 1), ('oncul', 1.5), ('v_gorus', 4.5)],
}
SIRA = ['Kavramlar', 'Yetkilendirme', 'Faaliyet', 'Gözetim', 'Etik/KYS', 'Risk', 'Kanıt', 'Rapor']
PAST = {'Kavramlar': 8, 'Yetkilendirme': 8, 'Faaliyet': 7, 'Gözetim': 0, 'Etik/KYS': 5, 'Risk': 9, 'Kanıt': 2, 'Rapor': 1}


def uret():
    rng = random.Random(SEED)
    metin = (KOK / 'banka' / 'denetim_1.txt').read_text(encoding='utf-8') + '\n\n' + (KOK / 'banka' / 'denetim_2.txt').read_text(encoding='utf-8')
    facts, items = motor.oku_banka(metin, 'dn')
    kurucu = motor.Kurucu(facts, items, rng)
    satirlar = motor.plan(KOTA, rng=rng)
    tum = motor.uret(kurucu, satirlar, BICIM, OZEL, rng)
    return motor.temizle(tum), facts, items


ANALIZ = (KOK / 'analiz_denetim.html')


def meta():
    return {
        'kod': 'denetim', 'ad': 'Muhasebe Denetimi', 'kisa': 'Denetim', 'oturum': 2, 'sira_no': 6,
        'alt': '2026 test sınavlarının dağılımına göre · Bağımsız Denetim Yönetmeliği ve Türkiye Denetim Standartları · 50 deneme × 20 soru · 4 yanlış 1 doğruyu götürür',
        'soru': 1000, 'deneme': 50, 'kAd': 'bölümler', 'sira': SIRA, 'past': PAST, 'pastN': 40,
        'pastEtiket': '2026/1 + 2026/2 (40 soru)', 'tipler': ['Kavram', 'Öncüllü', 'Süre-sayı', 'Vaka', 'Hesaplama'],
        'tipNot': '2026/1 ve 2026/2 Muhasebe Denetimi testlerinde hesaplama sorusu çıkmadı; soruların çoğu tek kavram, "yanlıştır/değildir", boşluk doldurma ve kısa vaka sorularıydı. Bu bankadaki az sayıdaki hesaplama sorusu (önemlilik, örnekleme, risk modeli) konuyu pekiştirmek içindir.',
        'not': 'Her deneme, 2026/1 ve 2026/2 Muhasebe Denetimi testlerindeki dağılıma göre yaklaşık yarısı Bağımsız Denetim Yönetmeliği (Kavramlar, Yetkilendirme, Faaliyet, Gözetim), yarısı Türkiye Denetim Standartları, KYS ve Etik Kurallar sorularından oluşur. Sorular karışık sıradadır; bir ifade aynı denemede iki kez kullanılmaz. Puan sınavdaki gibi hesaplanır: net = doğru − yanlış ÷ 4, puan = net × 5.',
        'mevzuat': '01.12.2026',
        'analiz': ANALIZ.read_text(encoding='utf-8'),
    }


if __name__ == '__main__':
    qs, facts, items = uret()
    h, harf, tekrar = motor.denetle(qs)
    import collections
    print('fakt', len(facts), 'öğe', len(items), 'soru', len(qs), 'hata', h[:5], 'harf', dict(sorted(harf.items())), 'aynı soru', tekrar)
    print('tip', collections.Counter(q['tip'] for q in qs))
    print('grup', collections.Counter(q['k'] for q in qs))
    if '--yaz' in sys.argv:
        yaz(meta(), qs)
    else:
        json.dump(qs, open('/tmp/denetim_onizleme.json', 'w'), ensure_ascii=False, indent=1)
