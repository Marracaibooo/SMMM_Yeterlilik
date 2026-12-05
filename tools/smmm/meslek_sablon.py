"""Meslek Hukuku — vaka ve süre/sayı hesabı üreticileri.
Her üretici (rng, yasak) alır ve doğru cevabı o[0] olan bir soru sözlüğü döndürür (motor doğruyu hedef harfe taşır).
Tarih sorularında süre, olay/tebliğ gününü izleyen günden başlar; son günü hafta sonuna, resmî tatile veya bayrama düşen ve
temmuz-ağustos (mali tatil) dönemine giren kurgular reddedilir; böylece cevap uzama tartışmasına girmeden tek ve kesin olur."""
import datetime as dt
import math
from hukuk_sablon import tarih, tatil, gun_ekle, ay_ekle, secenek, paket, tl, KISI

CEZALAR = ['Uyarma', 'Kınama', 'Geçici olarak mesleki faaliyetten alıkoyma', 'Yeminli sıfatını kaldırma', 'Meslekten çıkarma']


def say(n):
    return f'{n:,}'.replace(',', '.')


def ondalik(x):
    return f'{x:.2f}'.replace('.', ',')


def _kisi(rng, n=1):
    return rng.sample(KISI, n) if n > 1 else rng.choice(KISI)


def _ceza_secenek(dogru_idx, rng):
    digerleri = [c for i, c in enumerate(CEZALAR) if i != dogru_idx]
    rng.shuffle(digerleri)
    return [CEZALAR[dogru_idx]] + digerleri


def _uye_sayisi(rng, alt=260):
    """Oda üye sayısı: 1.000 ve 5.000 sınırlarının kendisi seçilmez."""
    bant = rng.choice(['k', 'o', 'b'])
    if bant == 'k':
        return rng.randrange(max(alt, 260), 1000, 10)
    if bant == 'o':
        return rng.randrange(1010, 5000, 10)
    return rng.randrange(5010, 42000, 10)


def _yk(n):
    return 5 if n < 1000 else (7 if n <= 5000 else 9)


def _yk_aciklama(n):
    return ("Üye sayısı 1.000'in altında olan odalarda yönetim kurulu 5 asıl ve 5 yedek, 1.000 ile 5.000 arasında olanlarda 7 asıl ve 7 yedek, "
            f"5.000'i aşanlarda 9 asıl ve 9 yedek üyeden oluşur. {say(n)} üyeli odada yönetim kurulu {_yk(n)} asıl ve {_yk(n)} yedek üyedir.")


# ============================================================================= ODA VE BİRLİK
def m_oda_yk(rng, yasak):
    if 'm:odayk' in yasak:
        return None
    n = _uye_sayisi(rng)
    y = _yk(n)
    s = (f"Kayıtlı üye sayısı {say(n)} olan bir serbest muhasebeci mali müşavirler odasında, SMMM Odaları Yönetmeliği'ne göre "
         f"yönetim kurulu kaç asıl ve kaç yedek üyeden oluşur?")
    havuz = [f'{a} asıl, {b} yedek' for a, b in [(5, 5), (7, 7), (9, 9), (7, 5), (9, 7), (5, 3), (11, 11), (3, 3)]]
    o = secenek(f'{y} asıl, {y} yedek', havuz, rng)
    return paket('Oda yönetim kurulu', s, o, _yk_aciklama(n), 'Oda Yön. md. 10', 'm:odayk', ('odayk', n))


def m_gk_yeter(rng, yasak):
    if 'm:gkyeter' in yasak:
        return None
    tur = rng.choice(['ikinci', 'ikinci', 'ilk', 'olaganustu'])
    if tur == 'olaganustu':
        n = rng.randrange(360, 9000, 60)
        dogru = f'{say(n // 5)} üye; en geç 15 gün içinde'
        cel = [f'{say(n // 5)} üye; en geç 30 gün içinde', f'{say(n // 3)} üye; en geç 15 gün içinde', f'{say(n // 10)} üye; en geç 15 gün içinde',
               f'{say(n // 2 + 1)} üye; en geç 30 gün içinde', f'{say(n // 4)} üye; en geç 15 gün içinde', f'{say(n // 5)} üye; en geç 60 gün içinde']
        s = (f"Kayıtlı üye sayısı {say(n)} olan bir SMMM odasının üyeleri, gündemi belirterek genel kurulun olağanüstü toplanmasını istemektedir. "
             f"SMMM Odaları Yönetmeliği'ne göre en az kaç üyenin yazılı talebi gerekir ve başkan genel kurulu en geç ne kadar süre içinde toplantıya çağırmalıdır?")
        e = (f"Üyelerin beşte birinin gündemi belirten yazılı talebi üzerine başkan, genel kurulu en geç 15 gün içinde toplantıya çağırmak zorundadır: "
             f"{say(n)} ÷ 5 = {say(n // 5)} üye.")
        return paket('Oda genel kurulu', s, secenek(dogru, cel, rng), e, 'Oda Yön. md. 9', 'm:gkyeter', ('olg', n))
    n = _uye_sayisi(rng)
    y = _yk(n)
    top = y + 5 + 3
    if tur == 'ikinci':
        dogru = 2 * top
        cel = [2 * y, 2 * (y + 3), top, 3 * top, 2 * (y + 5), 2 * (y + y + 5 + 3), 4 * top]
        s = (f"Kayıtlı üye sayısı {say(n)} olan bir SMMM odasının olağan genel kurulunun ilk toplantısında çoğunluk sağlanamamıştır. "
             f"SMMM Odaları Yönetmeliği'ne göre ikinci toplantının yapılabilmesi için toplantıya en az kaç üyenin katılması gerekir?")
        e = (f"İkinci toplantıda çoğunluk aranmaz; ancak katılan üye sayısı yönetim, disiplin ve denetleme kurulları asıl üyeleri toplamının iki katından az olamaz. "
             f"{say(n)} üyeli odada yönetim kurulu {y}, disiplin kurulu 5 (50'den fazla üye), denetleme kurulu 3 asıl üyedir: 2 × ({y} + 5 + 3) = {dogru}.")
        imza = ('gk2', n)
    else:
        dogru = n // 2 + 1
        cel = [n // 2, n // 3 + 1, (2 * n) // 3 + 1, 2 * top, n // 4 + 1, (3 * n) // 4 + 1]
        s = (f"Kayıtlı üye sayısı {say(n)} olan bir SMMM odasının olağan genel kurulunun ilk toplantıda toplanabilmesi için "
             f"SMMM Odaları Yönetmeliği'ne göre en az kaç üyenin hazır bulunması gerekir?")
        e = f'Oda genel kurulu üye tam sayısının salt çoğunluğu ile toplanır: {say(n)} üyenin salt çoğunluğu {say(dogru)} üyedir.'
        imza = ('gk1', n)
    o = secenek(say(dogru), [say(x) for x in cel], rng)
    return paket('Oda genel kurulu', s, o, e, 'Oda Yön. md. 9', 'm:gkyeter', imza)


def m_oda_dk(rng, yasak):
    if 'm:odadk' in yasak:
        return None
    bant = rng.choice(['k', 'o', 'b', 'b'])
    n = rng.randint(24, 50) if bant == 'k' else (rng.randint(51, 99) if bant == 'o' else rng.randrange(120, 9000, 10))
    asil, yedek = (3, 1) if n <= 50 else (5, 3)
    kidem = 'aranmaz' if n < 100 else 'aranır'
    ifade = lambda a, b, k: f'{a} asıl ve {b} yedek üyeden oluşur; üyelerinde üç yıllık kıdem şartı {k}.'
    dogru = ifade(asil, yedek, kidem)
    cel = [ifade(a, b, k) for a, b in [(3, 1), (5, 3), (5, 5), (7, 7), (3, 3)] for k in ('aranır', 'aranmaz')]
    not_ = ' (Oda, kuruluş şartlarının değiştiği tarihten önce kurulmuştur.)' if n < 250 else ''
    s = f"Kayıtlı üye sayısı {say(n)} olan bir SMMM odasının{not_} disiplin kurulu ile ilgili aşağıdaki ifadelerden hangisi doğrudur?"
    e = ("Disiplin kurulu, üye sayısı 50'ye kadar olan odalarda 3 asıl ve 1 yedek, 50'den fazla olan odalarda 5 asıl ve 3 yedek üyeden oluşur; "
         f"üye sayısı yüzden az olan odalarda üç yıllık kıdem şartı aranmaz. {say(n)} üyeli oda: {dogru}")
    return paket('Oda disiplin ve denetleme kurulları', s, secenek(dogru, cel, rng), e, 'Oda Yön. md. 19', 'm:odadk', ('odadk', n))


def m_secilme(rng, yasak):
    if 'm:secilme' in yasak:
        return None
    kisi = _kisi(rng)
    tur = rng.choice(['kucuk', 'kidem', 'baskan', 'uygun'])
    if tur == 'kucuk':
        n, k = rng.randint(60, 99), rng.choice([1, 2])
    elif tur == 'kidem':
        n, k = rng.randrange(150, 6000, 10), rng.choice([1, 2])
    else:
        n, k = rng.randrange(150, 6000, 10), rng.randint(4, 12)
    ek = ' Son iki olağan genel kurulda üst üste iki kez oda yönetim kurulu başkanı seçilmiştir.' if tur == 'baskan' else ''
    s = (f"{kisi}, kayıtlı üye sayısı {say(n)} olan bir SMMM odasına {k} yıldır kayıtlıdır ve serbest olarak fiilen mesleki faaliyette bulunmaktadır.{ek} "
         f"SMMM Odaları Yönetmeliği'ne göre {kisi}'nin yapılacak ilk olağan genel kurulda oda yönetim kurulu üyeliğine aday olabilmesi ile ilgili aşağıdakilerden hangisi doğrudur?")
    olabilir = {
        'kucuk': 'Aday olabilir; üye sayısı yüzden az olan odalarda üç yıllık kıdem şartı aranmaz.',
        'uygun': 'Aday olabilir; yönetim kurulu üyeliği için aranan seçilme yeterliğini taşımaktadır.',
        'x1': 'Aday olabilir; kıdem şartı yalnızca yönetim kurulu başkanlığı için aranır.',
        'x2': 'Aday olabilir; yönetim kurulu üyeliği için bir yıllık kıdem yeterlidir.',
        'x3': 'Aday olabilir; üst üste iki dönem başkanlık sınırı yalnızca başkanlığı engeller, üyeliği engellemez.',
    }
    olamaz = {
        'kidem': 'Aday olamaz; yönetim kurulu üyeliği için kayıtlı olunan odada en az üç yıl kıdem gerekir.',
        'baskan': 'Aday olamaz; üst üste iki seçim döneminde iki defa başkan seçilenler aradan iki seçim dönemi geçmedikçe yönetim kurulu üyeliğine seçilemez.',
        'y1': 'Aday olamaz; yönetim kurulu üyeliği için odada en az beş yıl kıdem gerekir.',
        'y2': 'Aday olamaz; oda yönetim kurulu üyeleri yalnızca yeminli mali müşavirler arasından seçilir.',
    }
    if tur in olabilir:
        dogru, cel = olabilir[tur], list(olamaz.values())
    else:
        dogru, cel = olamaz[tur], [v for kk, v in olabilir.items()]
    e = ('Yönetim kurulu üyeleri, kayıtlı oldukları odada en az üç yıl kıdemli olup fiilen mesleki faaliyette bulunanlar arasından seçilir; '
         'üye sayısı yüzden az olan odalarda üç yıllık süre şartı aranmaz. Üst üste iki seçim döneminde iki defa başkan seçilenler aradan iki seçim dönemi '
         f'geçmedikçe yönetim kurulu üyeliğine seçilemez. Bu olayda doğru ifade: {dogru}')
    return paket('Oda yönetim kurulu', s, secenek(dogru, cel, rng), e, 'Oda Yön. md. 11', 'm:secilme', ('sec', tur, n, k))


def m_delege(rng, yasak):
    if 'm:delege' in yasak:
        return None
    for _ in range(200):
        n = rng.randrange(300, 60000, 1 if rng.random() < 0.5 else 10)
        x = n / 75
        kes = x - math.floor(x)
        if abs(kes - 0.5) < 0.06 or kes < 0.03 or kes > 0.97:
            continue
        k = math.floor(x) + (1 if kes > 0.5 else 0)
        dogru = 3 + k
        cel = [3 + math.floor(x), 3 + math.ceil(x), k, 3 + round(n / 100), 3 + round(n / 50), 1 + k, 2 * dogru]
        cel = [c for c in cel if c != dogru]
        s = (f"Kayıtlı üye sayısı {say(n)} olan bir serbest muhasebeci mali müşavirler odası, TÜRMOB Yönetmeliği'ne göre "
             f"Birlik genel kuruluna kaç asıl temsilci seçer?")
        e = (f"Her oda, üye sayısına bağlı olmaksızın seçtiği 3 temsilciye ek olarak üyelerinin yetmiş beşte biri oranında temsilci seçer; oranın yarısından "
             f"az olan kesirler dikkate alınmaz, fazla olanlar tama tamamlanır. {say(n)} ÷ 75 = {ondalik(x)} → {k}; toplam 3 + {k} = {dogru}.")
        o = secenek(say(dogru), [say(c) for c in cel], rng)
        if o:
            return paket('TÜRMOB ve genel kurulu', s, o, e, 'TÜRMOB Yön. md. 11', 'm:delege', ('del', n))
    return None


DONEMLER = [('ocak-mart', 'Ocak–Mart', 4), ('temmuz-eylul', 'Temmuz–Eylül', 10), ('ekim-aralik', 'Ekim–Aralık', 13)]


def m_birlik_pay(rng, yasak):
    if 'm:birlikpay' in yasak:
        return None
    if rng.random() < 0.5:
        b = rng.randrange(480, 9600) * 10_000
        g = round(b * rng.uniform(0.55, 0.9), -4)
        dogru = b / 10
        cel = [(b - g) / 10, b / 5, b / 20, b * 0.15, (b - g) / 5, b / 4]
        s = (f"Bir serbest muhasebeci mali müşavirler odasının bir yıllık brüt gelirleri {tl(b)}, giderleri ise {tl(g)}'dir. "
             f"TÜRMOB Yönetmeliği'ne göre Birliğin bu odadan alabileceği pay en fazla ne kadardır?")
        e = (f"Birlik gelirleri arasında, Birliğe dahil odaların brüt gelirlerinin yüzde onunu geçmemek üzere alınacak paylar yer alır; hesap nete göre değil "
             f"brüt gelire göre yapılır: {tl(b)} × %10 = {tl(dogru)}.")
        return paket('TÜRMOB gelirleri', s, secenek(tl(dogru), [tl(c) for c in cel], rng), e, 'TÜRMOB Yön. md. 8', 'm:birlikpay', ('pay', b, g))
    for _ in range(50):
        kod, ad, ay = rng.choice(DONEMLER)
        yil = rng.choice([2026, 2027])
        yy, mm = (yil + 1, 1) if ay == 13 else (yil, ay)
        son = dt.date(yy, mm, 15)
        if tatil(son):
            continue
        ceyrek_son = ay_ekle(dt.date(yy, mm, 1), 0) - dt.timedelta(days=1)
        alt = [dt.date(yy, mm, 1) + dt.timedelta(days=0) - dt.timedelta(days=1), ay_ekle(son, 1), dt.date(yy, mm, 5), dt.date(yy, mm, 20),
               ay_ekle(dt.date(yy, mm, 1), 1) - dt.timedelta(days=1), dt.date(yy, mm, 10)]
        s = (f"Bir SMMM odası, {yil} yılının {ad} döneminde tahsil ettiği bütçe gelirlerinden Birlik payına isabet eden tutarı, "
             f"TÜRMOB Yönetmeliği'ne göre en geç hangi tarihin akşamına kadar Birliğe ödemelidir?")
        e = (f"Her oda, üç ay içinde tahsil ettiği bütçe gelirlerinden Birlik payına isabet eden tutarı izleyen ayın on beşinci günü akşamına kadar Birliğe "
             f"ödemek zorundadır. {ad} döneminin izleyen ayı: {tarih(son)}. (Dönem sonu: {tarih(ceyrek_son)}.)")
        o = secenek(tarih(son), [tarih(x) for x in alt], rng)
        return paket('TÜRMOB gelirleri', s, o, e, 'TÜRMOB Yön. md. 9', 'm:birlikpay', ('paytarih', kod, yil))
    return None


BILESIM = {
    'yk': ("TÜRMOB Yönetmeliği'ne göre Birlik yönetim kurulunun asıl üyelerinden en fazla kaçı serbest muhasebeci mali müşavir olabilir?", '4',
           ['5', '9', '3', '6', '2'], 'Birlik yönetim kurulu 9 asıl üyeden oluşur ve asıl üyelerinden beşinin yeminli mali müşavir olması zorunludur: 9 − 5 = 4.'),
    'dk': ("TÜRMOB Yönetmeliği'ne göre, genel kurulda yeterli sayıda yeminli mali müşavir bulunduğu varsayıldığında Birlik disiplin kurulunun asıl üyelerinden "
           "en fazla kaçı serbest muhasebeci mali müşavir olabilir?", '2', ['3', '5', '1', '4'],
           'Birlik disiplin kurulu 5 asıl üyeden oluşur ve asıl üyelerinin üçünün yeminli mali müşavir olması zorunludur: 5 − 3 = 2.'),
    'dn': ("TÜRMOB Yönetmeliği'ne göre Birlik denetleme kurulunun asıl üyelerinden en fazla kaçı serbest muhasebeci mali müşavir olabilir?", '2',
           ['3', '1', 'Hiçbiri', '4'], 'Birlik denetleme kurulu 3 asıl üyeden oluşur ve üyelerinden en az birinin yeminli mali müşavir olması zorunludur: 3 − 1 = 2.'),
    'ymm': ("TÜRMOB Yönetmeliği'ne göre Birlik yönetim, disiplin ve denetleme kurullarının asıl üyelerinden toplam en az kaçının yeminli mali müşavir olması gerekir?",
            '9', ['8', '10', '17', '5', '13'], 'Yönetim kurulunda 5, disiplin kurulunda 3, denetleme kurulunda en az 1 yeminli mali müşavir bulunur: 5 + 3 + 1 = 9.'),
    'gk2': ("TÜRMOB Yönetmeliği'ne göre Birlik genel kurulunun ilk toplantısında çoğunluk sağlanamazsa ikinci toplantıya en az kaç üyenin katılması gerekir?",
            '24', ['34', '12', '36', '18', '17'],
            'İkinci toplantıda çoğunluk aranmaz; ancak katılan üye sayısı Birlik yönetim (9) ve denetleme (3) kurulları asıl üyeleri toplamının iki katından az olamaz: '
            '2 × (9 + 3) = 24. Oda genel kurulundan farklı olarak disiplin kurulu bu hesaba katılmaz.'),
    'top': ("TÜRMOB Yönetmeliği'ne göre Birlik yönetim, disiplin ve denetleme kurullarında toplam kaç asıl üye bulunur?", '17', ['15', '19', '21', '23', '13'],
            'Yönetim kurulu 9, disiplin kurulu 5, denetleme kurulu 3 asıl üyeden oluşur: 9 + 5 + 3 = 17.'),
}


def m_kurul_bilesim(rng, yasak):
    if 'm:bilesim' in yasak:
        return None
    kod = rng.choice(list(BILESIM))
    s, dogru, cel, e = BILESIM[kod]
    return paket('TÜRMOB kurulları', s, secenek(dogru, cel, rng), e, 'TÜRMOB Yön. md. 21-38', 'm:bilesim', ('bil', kod))


# ============================================================================= DİSİPLİN
EYLEMLER = {
    # anahtar: (ceza indeksi, YMM mi, eylem, dayanak)
    'u1': (0, False, 'en az iki kez yazı ile istenmesine rağmen oda aidat borcunu haklı bir gerekçe olmaksızın ödememiştir', 'md. 5'),
    'u2': (0, False, 'işyeri adres değişikliğini süresi içinde odaya bildirmemiştir', 'md. 5'),
    'u3': (0, False, 'mevzuata aykırı bir tabela kullanmıştır', 'md. 5'),
    'u4': (0, False, 'oda yönetim kurulunun yazılı olarak istediği belge ve bilgileri vermemiştir', 'md. 5'),
    'u5': (0, False, 'sözleşmenin feshinden sonra iş sahibinin defter ve belgelerini 30 gün içinde devir teslim tutanağıyla teslim etmemiştir', 'md. 5'),
    'k1': (1, False, 'asgari ücret tarifesinin altında bir ücretle iş kabul etmiştir', 'md. 6'),
    'k2': (1, False, 'sahip olmadığı bir unvanı kartvizitinde kullanmıştır', 'md. 6'),
    'k3': (1, False, 'reklam yasağına aykırı olarak yerel bir gazetede büro ilanı vermiştir', 'md. 6'),
    'k4': (1, False, 'büro tescil belgesi almamıştır', 'md. 6'),
    'k5': (1, False, 'yazılı hizmet sözleşmesi yapmadan bir işletmenin defter tutma işini kabul etmiştir', 'md. 6'),
    'k6': (1, False, 'gerekli özeni göstermeden yasal normlara aykırı bir beyannameyi imzalamıştır', 'md. 6'),
    'a1': (2, False, 'çalışanlar listesine kayıtlı olduğu hâlde bir şirkette hizmet sözleşmesiyle bağımlı olarak çalışmıştır', 'md. 7'),
    'a2': (2, False, 'iş sahibinden vergi ödemesi için tahsil ettiği parayı kendisine mal etmiştir', 'md. 7'),
    'a3': (2, False, 'ticari faaliyet yasağına aykırı olarak bir kollektif şirkete ortak olmuştur', 'md. 7'),
    'a4': (2, False, 'ticari faaliyet yasağına aykırı olarak bir limited şirkette müdürlük görevi üstlenmiştir', 'md. 7'),
    'a5': (2, False, 'mesleği yapmaya yetkili olmayan kişilerle mevzuata aykırı işbirliği yapmıştır', 'md. 7'),
    'a6': (2, True, 'tasdik yetkisini gerçeğe aykırı kullandığı Hazine ve Maliye Bakanlığınca ilk kez tespit edilerek rapora bağlanmıştır', 'md. 7'),
    'c1': (4, False, 'ruhsatnamesini meslek mensubu olmayan bir kişiye kiraya vermiştir', 'md. 9'),
    'c2': (4, False, 'başka bir meslek mensubunun ad ve unvanını kullanarak beyanname düzenleyip imzalamıştır', 'md. 9'),
    'c3': (4, False, 'kasten vergi ziyaına sebebiyet verdiği mahkeme kararıyla kesinleşmiştir', 'md. 9'),
    'c4': (4, False, 'mühür ve kaşesinin başkaları tarafından izinsiz kullanılmasına izin vermiştir', 'md. 9'),
    'y1': (3, True, None, 'md. 8'),
}


def m_ceza(rng, yasak):
    if 'm:ceza' in yasak:
        return None
    kod = rng.choice(list(EYLEMLER))
    idx, ymm, eylem, md = EYLEMLER[kod]
    kisi = _kisi(rng)
    if kod == 'y1':
        s = (f"Yeminli mali müşavir {kisi}'nin tasdik yetkisini gerçeğe aykırı olarak kullanması tekerrür etmiş ve bu durum mahkeme kararıyla kesinleşmiştir. "
             f"Disiplin Yönetmeliği'ne göre {kisi} hakkında hangi disiplin cezası uygulanır?")
        e = ('Tasdik yetkisini gerçeğe aykırı kullandığı ilk kez tespit edilen yeminli mali müşavire geçici olarak mesleki faaliyetten alıkoyma, '
             'bu durumun tekerrür edip mahkeme kararıyla kesinleşmesi hâlinde yeminli sıfatını kaldırma cezası verilir.')
    else:
        unvan = 'Yeminli mali müşavir' if ymm else 'Meslek mensubu'
        s = (f"Daha önce hiç disiplin cezası almamış olan {unvan.lower()} {kisi}, {eylem}. "
             f"Disiplin Yönetmeliği'ne göre bu eylem hangi disiplin cezasını gerektirir?")
        e = f'Bu eylem Disiplin Yönetmeliği {md} kapsamında «{CEZALAR[idx].lower()}» cezasını gerektirir.'
        if idx == 0:
            e += ' Uyarma, meslek mensubuna mesleğinin icrasında daha dikkatli davranması gerektiğinin yazı ile bildirilmesidir.'
        elif idx == 1:
            e += ' Kınama, meslek mensubuna görevinde ve davranışında kusurlu sayıldığının yazı ile bildirilmesidir.'
        elif idx == 2:
            e += ' Bu ceza, mesleki sıfat saklı kalmak şartıyla altı aydan az, bir yıldan çok olmamak üzere uygulanır.'
        else:
            e += ' Meslekten çıkarmada ruhsatname geri alınır ve kişinin bir daha mesleki faaliyette bulunmasına izin verilmez.'
    return paket('Cezayı gerektiren hâller', s, _ceza_secenek(idx, rng), e, f'Disiplin Yön. {md}', 'm:ceza', ('ceza', kod))


TEKERRUR = {
    'uyarma': (0, 1, ['u1', 'u2', 'u3', 'u4', 'u5'], 'uyarma', 3,
               'Üç yıllık bir dönem içinde üçüncü kez uyarma cezasını gerektiren bir eylemde bulunmak kınama cezasını gerektirir (md. 6).'),
    'kinama': (1, 2, ['k1', 'k2', 'k3', 'k4', 'k5', 'k6'], 'kınama', 3,
               'Üç yıllık bir dönem içinde üçüncü kez kınama cezasını gerektiren bir eylemde bulunmak geçici olarak mesleki faaliyetten alıkoyma cezasını gerektirir (md. 7).'),
    'alikoyma': (2, 4, ['a1', 'a2', 'a3', 'a4', 'a5'], 'geçici olarak mesleki faaliyetten alıkoyma', 5,
                 'Beş yıllık bir dönem içinde iki kez geçici olarak mesleki faaliyetten alıkoyma cezası aldıktan sonra yine bu cezayı gerektiren bir eylemde bulunmak '
                 'meslekten çıkarma cezasını gerektirir (md. 9).'),
}


def m_tekerrur(rng, yasak):
    if 'm:tekerrur' in yasak:
        return None
    tur = rng.choice(list(TEKERRUR))
    onceki, sonraki, eylemler, ad, pencere, kural = TEKERRUR[tur]
    kod = rng.choice(eylemler)
    eylem = EYLEMLER[kod][2]
    kisi = _kisi(rng)
    d = dt.date(2026, rng.randint(1, 11), rng.randint(1, 28))
    if pencere == 3:
        p1 = d - dt.timedelta(days=rng.randint(560, 820))
    else:
        p1 = d - dt.timedelta(days=rng.randint(1100, 1500))
    p2 = d - dt.timedelta(days=rng.randint(150, 400))
    s = (f"Meslek mensubu {kisi} hakkında verilen iki ayrı {ad} cezası {tarih(p1)} ve {tarih(p2)} tarihlerinde kesinleşerek kendisine tebliğ edilmiştir. "
         f"{kisi}, {tarih(d)} tarihinde {eylem}. Disiplin Yönetmeliği'ne göre bu son eylem nedeniyle {kisi}'ye verilmesi gereken ceza aşağıdakilerden hangisidir?")
    e = (f'{kural} {kisi}\'nin iki {ad} cezası kesinleşip tebliğ edildikten sonra ve {pencere} yıllık süre içinde yeniden aynı cezayı gerektiren bir eylemde '
         f'bulunduğundan «{CEZALAR[sonraki].lower()}» cezası verilir.')
    ref = {'uyarma': 'Disiplin Yön. md. 6, 11', 'kinama': 'Disiplin Yön. md. 7, 11', 'alikoyma': 'Disiplin Yön. md. 9, 11'}[tur]
    return paket('Cezayı gerektiren hâller', s, _ceza_secenek(sonraki, rng), e, ref, 'm:tekerrur', ('tek', tur, kod, d))


# ============================================================================= SÜRE (TARİH) SORULARI
def _son(d, birim, n):
    return gun_ekle(d, n) if birim == 'gun' else ay_ekle(d, n)


def _sure_soru(rng, kural, fid, kisi2=False):
    konu, ref, birim, n, kok, kural_metni = kural
    for _ in range(120):
        d = dt.date(rng.choice([2026, 2027]), rng.randint(1, 12), rng.randint(1, 28))
        son = _son(d, birim, n)
        if tatil(son) or d.month in (7, 8) or son.month in (7, 8) or (d.month == 6 and d.day > 20):
            continue
        k1, k2 = rng.sample(KISI, 2)
        s = kok.format(k=k1, k2=k2, d=tarih(d))
        alt = [gun_ekle(d, x) for x in (7, 10, 15, 20, 30, 45, 60, 90)] + [ay_ekle(d, x) for x in (1, 2, 3, 4, 6)] + [gun_ekle(son, -1)]
        alt = [x for x in alt if x != son]
        o = secenek(tarih(son), [tarih(x) for x in alt], rng)
        if not o:
            continue
        sure = f'{n} gün' if birim == 'gun' else f'{n} ay'
        e = (f'{kural_metni} Süre, {tarih(d)} tarihini izleyen günden başlar ve {sure} sonra, {tarih(son)} tarihinde biter.')
        return paket(konu, s, o, e, ref, fid, ('sure', fid, kok[:30], d))
    return None


SURE_RUHSAT = [
    ('Kütük, ruhsat ve kimlik', 'Çalışma Yön. md. 62', 'gun', 30,
     "{k}, {d} tarihinde meslekten ayrıldığını odaya yazılı olarak bildirmiştir. Çalışma Usul ve Esasları Hakkında Yönetmelik'e göre {k} kimlik, kaşe, mühür ve "
     "ruhsatını en geç hangi tarihe kadar odaya iade etmelidir?",
     'Ruhsatın iptali, meslekten çıkarılma veya ayrılma hâllerinde kimlik, kaşe, mühür ve ruhsat 30 gün içinde tutanak karşılığında odaya iade edilir.'),
    ('Kütük, ruhsat ve kimlik', 'Çalışma Yön. md. 62', 'ay', 4,
     "Meslek mensubu {k}, {d} tarihinde hayatını kaybetmiştir. Çalışma Usul ve Esasları Hakkında Yönetmelik'e göre mirasçılar, {k}'ye ait kimlik, kaşe, mühür ve "
     "ruhsatı en geç hangi tarihe kadar odaya iade etmelidir?",
     'Meslek mensubunun ölümü hâlinde iade işlemleri mirasçılar tarafından 4 ay içinde yapılır.'),
    ('Kütük, ruhsat ve kimlik', 'Çalışma Yön. md. 62', 'gun', 30,
     "{k}, {d} tarihinde başka bir oda bölgesine naklolmuştur. Çalışma Usul ve Esasları Hakkında Yönetmelik'e göre {k} ruhsatını en geç hangi tarihe kadar "
     "değiştirmelidir?",
     'Başka bir oda bölgesine nakleden veya adı ya da soyadı değişen meslek mensubu, değişiklik tarihinden sonraki 30 gün içinde ruhsatını değiştirir.'),
    ('Kütük, ruhsat ve kimlik', 'Çalışma Yön. md. 36', 'gun', 15,
     "Oda yönetim kurulunun {k}'yi çalışanlar listesinden silen kararı {k}'ye {d} tarihinde tebliğ edilmiştir. Çalışma Usul ve Esasları Hakkında Yönetmelik'e göre "
     "{k} bu karara karşı en son hangi tarihte Birliğe itiraz edebilir?",
     'Çalışanlar listesinden silinme kararlarına karşı tebliğden itibaren 15 gün içinde Birliğe itiraz edilebilir.'),
]
SURE_ODA = [
    ('Oda genel kurulu', 'Oda Yön. md. 9', 'gun', 15,
     "Bir SMMM odasının kayıtlı üyelerinin beşte biri, gündemi belirterek {d} tarihinde oda başkanlığına yazılı olarak olağanüstü genel kurul talebinde bulunmuştur. "
     "SMMM Odaları Yönetmeliği'ne göre başkan, genel kurulu en geç hangi tarihe kadar toplantıya çağırmalıdır?",
     'Üyelerin beşte birinin gündemi belirten yazılı talebi üzerine başkan, genel kurulu en geç 15 gün içinde toplantıya çağırmak zorundadır.'),
]
SURE_CALISMA = [
    ('Büro, tabela ve ortaklıklar', 'Çalışma Yön. md. 14', 'gun', 30,
     "{k}, {d} tarihinde işyerini açarak mesleki faaliyete başlamıştır. Çalışma Usul ve Esasları Hakkında Yönetmelik'e göre {k} işyeri açılışını en geç hangi tarihe "
     "kadar odaya bildirmelidir?",
     'İşyeri açılış ve kapanışları en geç otuz gün içinde odaya bildirilir.'),
    ('Büro, tabela ve ortaklıklar', 'Çalışma Yön. md. 14', 'gun', 30,
     "{k}, {d} tarihinde işyerini kapatmıştır. Çalışma Usul ve Esasları Hakkında Yönetmelik'e göre {k} işyeri kapanışını en geç hangi tarihe kadar odaya "
     "bildirmelidir?",
     'İşyeri açılış ve kapanışları en geç otuz gün içinde odaya bildirilir.'),
    ('Büro, tabela ve ortaklıklar', 'Çalışma Yön. md. 30', 'gun', 30,
     "Serbest muhasebeci mali müşavirler {k} ve {k2}'nin kurduğu mali müşavirlik şirketi {d} tarihinde ticaret siciline tescil edilmiştir. Çalışma Usul ve Esasları "
     "Hakkında Yönetmelik'e göre ortaklar, ortaklık durumlarını en geç hangi tarihe kadar kayıtlı oldukları odaya bildirmelidir?",
     'Meslek mensuplarının kurdukları şirketlerin ortakları, şirketin tescilini izleyen 30 gün içinde ortaklık durumlarını kayıtlı oldukları odaya bildirir.'),
    ('Büro, tabela ve ortaklıklar', 'Çalışma Yön. md. 14', 'ay', 3,
     "{k}, {d} tarihinde odaya kaydolmuştur. Çalışma Usul ve Esasları Hakkında Yönetmelik'e göre {k} büro tescil belgesini en geç hangi tarihe kadar almalıdır?",
     'Büro tescil belgesinin odaya kayıttan itibaren üç ay içinde alınması gerekir.'),
    ('İş kabulü ve sözleşme', 'Çalışma Yön. md. 26', 'ay', 1,
     "{k} ile bir iş sahibi arasındaki defter tutma sözleşmesi {d} tarihinde karşılıklı anlaşmayla sona ermiştir. Çalışma Usul ve Esasları Hakkında Yönetmelik'e "
     "göre {k}, iş sahibine ait defter ve belgeleri en geç hangi tarihe kadar devir teslim tutanağıyla iade etmelidir?",
     'Sözleşmenin sona ermesi hâlinde iş sahibine ait defter ve belgeler bir ay içinde devir teslim tutanağıyla iade edilir.'),
    ('Ücret esasları', 'Ücret Yön. md. 19', 'gun', 7,
     "İş sahibi, işe başka bir meslek mensubunu da katmak istediğini {d} tarihinde sözleşmeli meslek mensubu {k}'ye yazılı olarak bildirmiştir. Ücretlerin Esasları "
     "Hakkında Yönetmelik'e göre {k} en geç hangi tarihe kadar muvafakat vermezse sözleşme sona ermiş sayılır?",
     'İş sahibinin yazılı talebinden itibaren bir hafta (7 gün) içinde muvafakat verilmezse sözleşme sona ermiş sayılır.'),
]
SURE_DISIPLIN = [
    ('İtiraz, kesinleşme ve uygulama', 'Disiplin Yön. md. 28', 'gun', 30,
     "Oda disiplin kurulunun {k} hakkında verdiği kınama cezası kararı {k}'ye {d} tarihinde tebliğ edilmiştir. Disiplin Yönetmeliği'ne göre {k} bu karara karşı en son "
     "hangi tarihte Birlik disiplin kuruluna itiraz edebilir?",
     'Oda disiplin kurulu kararlarına karşı bildirim tarihinden itibaren 30 gün içinde Birlik disiplin kuruluna itiraz edilebilir.'),
    ('İtiraz, kesinleşme ve uygulama', 'Disiplin Yön. md. 21', 'gun', 30,
     "Meslek mensubu {k2} hakkındaki şikâyet üzerine verilen kovuşturmaya yer olmadığı kararı, şikâyetçi meslek mensubu {k}'ye {d} tarihinde bildirilmiştir. "
     "Disiplin Yönetmeliği'ne göre {k} bu karara karşı en son hangi tarihte Birlik disiplin kuruluna itiraz edebilir?",
     'Kovuşturmaya yer olmadığı kararına karşı bildirimden itibaren 30 gün içinde Birlik disiplin kuruluna itiraz edilebilir.'),
]
SURE_SINAV = [
    ('Sınav', 'Sınav Yön. md. 20', 'gun', 7,
     "SMMM sınav sonuçları {d} tarihinde açıklanmıştır. Sınav Yönetmeliği'ne göre sonucuna itiraz etmek isteyen aday {k}, en son hangi tarihte itirazda bulunabilir?",
     'Sınav sonuçlarına, sonuçların açıklandığı tarihten itibaren 7 gün içinde elektronik sistem üzerinden Birliğe itiraz edilir.'),
    ('Staj', 'Staj Yön. md. 24', 'gun', 15,
     "Oda yönetim kurulunun aday meslek mensubu {k}'nin stajını iptal eden kararı {k}'ye {d} tarihinde tebliğ edilmiştir. Staj Yönetmeliği'ne göre {k} bu karara "
     "karşı en son hangi tarihte Birliğe itiraz edebilir?",
     'Staj iptali kararına karşı tebliğden itibaren 15 gün içinde Birliğe itiraz edilebilir.'),
]


def _sure_uretici(kurallar, fid):
    def f(rng, yasak):
        if fid in yasak:
            return None
        return _sure_soru(rng, rng.choice(kurallar), fid)
    return f


m_sure_ruhsat = _sure_uretici(SURE_RUHSAT, 'm:sure_r')
m_sure_oda = _sure_uretici(SURE_ODA, 'm:sure_o')
m_sure_calisma = _sure_uretici(SURE_CALISMA, 'm:sure_c')
m_sure_disiplin = _sure_uretici(SURE_DISIPLIN, 'm:sure_d')
m_sure_sinav = _sure_uretici(SURE_SINAV, 'm:sure_s')


# ============================================================================= STAJ, SINAV VE SMG
DERSLER = ['Finansal Muhasebe', 'Finansal Tablolar ve Analizi', 'Maliyet Muhasebesi', 'Muhasebe Denetimi', 'Vergi Mevzuatı ve Uygulaması', 'Hukuk',
           'Meslek Hukuku', 'Sermaye Piyasası Mevzuatı']


def _puanlar(rng, tur):
    for _ in range(5000):
        tez = rng.randint(80, 98)
        if tur == 'trap':
            p = [rng.randint(50, 68) for _ in DERSLER]
        elif tur == 'konu':
            p = [rng.randint(55, 85) for _ in DERSLER]
            p[rng.randrange(8)] = rng.randint(38, 49)
        elif tur == 'ort':
            p = [rng.randint(50, 64) for _ in DERSLER]
        else:
            p = [rng.randint(52, 88) for _ in DERSLER]
        a8, a9 = sum(p) / 8, (sum(p) + tez) / 9
        if abs(a9 - 60) < 0.2 or abs(a8 - 60) < 0.2:
            continue
        ok = {'trap': min(p) >= 50 and a8 < 60 <= a9, 'konu': a9 >= 60 and sorted(p)[1] >= 50,
              'ort': min(p) >= 50 and a9 < 60, 'hesap': min(p) >= 50}[tur]
        if ok:
            return p, tez, a8, a9
    return None


def m_sinav_ort(rng, yasak):
    if 'm:sinavort' in yasak:
        return None
    tur = rng.choice(['hesap', 'hesap', 'trap', 'konu', 'ort'])
    r = _puanlar(rng, tur)
    if not r:
        return None
    p, tez, a8, a9 = r
    kisi = _kisi(rng)
    liste = '; '.join(f'{dd} {pp}' for dd, pp in zip(DERSLER, p))
    giris = (f"Staj tezkiye not ortalaması {tez} olan aday {kisi}, ilk SMMM sınavında sekiz konunun tamamına girmiş ve şu puanları almıştır: {liste}. ")
    kural = ("Başarı için her konudan 100 tam puan üzerinden en az 50 almak ve aritmetik ortalamanın en az 60 olması gerekir; staj tezkiye not ortalaması "
             "ayrı bir ders gibi ortalamaya dahil edilir.")
    hesap = f'Ortalama = ({sum(p)} + {tez}) ÷ 9 = {ondalik(a9)} (tezkiye hariç olsaydı {sum(p)} ÷ 8 = {ondalik(a8)}).'
    if tur == 'hesap':
        s = giris + "Sınav Yönetmeliği'ne göre adayın başarı ortalaması kaçtır?"
        cel = [ondalik(a8), ondalik((a8 + tez) / 2), ondalik((sum(p) + tez) / 8), ondalik(sum(p) / 9), ondalik(a9 + 1), ondalik((sum(p) + 2 * tez) / 10)]
        o = secenek(ondalik(a9), cel, rng)
        return paket('Sınav', s, o, f'{kural} {hesap}', 'Sınav Yön. md. 16', 'm:sinavort', ('ort', tuple(p), tez))
    s = giris + "Sınav Yönetmeliği'ne göre adayın durumu ile ilgili aşağıdakilerden hangisi doğrudur?"
    dusuk = DERSLER[p.index(min(p))]
    if tur == 'trap':
        dogru = f'Başarılıdır; staj tezkiye not ortalaması ayrı bir ders gibi hesaba katıldığında ortalaması {ondalik(a9)} olur.'
        cel = [f'Başarılı sayılmaz; tezkiye notu ortalamaya katılmadığından ortalaması {ondalik(a8)} olup 60\'ın altındadır.',
               'Başarılı sayılmaz; her konudan en az 60 puan alınması gerekir.',
               'Başarılı sayılmaz; staj tezkiye notu yalnızca sınava giriş şartı olup başarı ortalamasına katılmaz.',
               f'Başarılı sayılmaz; tezkiye dahil ortalamanın en az 65 olması gerekir.',
               'Başarılı sayılmaz; ortalamanın hesabında yalnızca 60 ve üzeri puan alınan konular dikkate alınır.']
    elif tur == 'konu':
        dogru = f'Başarılı sayılmaz; ortalaması {ondalik(a9)} olsa da {dusuk} konusundan 50\'nin altında puan almıştır.'
        cel = [f'Başarılıdır; ortalaması {ondalik(a9)} olduğundan bir konudaki düşük puan telafi edilir.',
               'Başarılıdır; her konudan en az 40 puan alınması yeterlidir.',
               'Başarılıdır; düşük puan aldığı konu dışındaki konuların ortalaması 60\'ın üzerindedir.',
               'Başarılıdır; ortalaması 60\'ı geçtiğinden konu bazında puan şartı aranmaz.',
               'Başarılıdır; staj tezkiye notu 80\'in üzerinde olduğundan konu puanları dikkate alınmaz.']
    else:
        dogru = f'Başarılı sayılmaz; tezkiye dahil ortalaması {ondalik(a9)} olup 60\'ın altındadır.'
        cel = ['Başarılıdır; her konudan en az 50 puan aldığından ortalama şartı aranmaz.',
               'Başarılıdır; aritmetik ortalamanın en az 50 olması yeterlidir.',
               'Başarılıdır; ortalama şartı yalnızca yeminli mali müşavirlik sınavı için öngörülmüştür.',
               'Başarılıdır; staj tezkiye not ortalaması 80\'in üzerinde olduğundan ortalama şartı aranmaz.',
               f'Başarılıdır; tezkiye hariç ortalaması {ondalik(a8)} olup yeterlidir.']
    o = secenek(dogru, cel, rng)
    return paket('Sınav', s, o, f'{kural} {hesap}', 'Sınav Yön. md. 16', 'm:sinavort', ('dur', tur, tuple(p), tez))


def m_smg(rng, yasak):
    if 'm:smg' in yasak:
        return None
    yillar = [2024, 2025, 2026]
    tur = rng.choice(['yil30', 'top120', 'dog15', 'etik', 'denetim', 'hepsi'])
    for _ in range(3000):
        D = [rng.randint(17, 30) for _ in yillar]
        T = [d + rng.randint(9, 20) for d in D]
        etik, den = rng.randint(3, 8), rng.randint(2, 6)
        bozuk_yil = rng.randrange(3)
        if tur == 'yil30':
            T[bozuk_yil] = rng.randint(22, 29)
            D[bozuk_yil] = min(D[bozuk_yil], T[bozuk_yil] - 4)
        elif tur == 'top120':
            T = [rng.randint(31, 41) for _ in yillar]
            D = [rng.randint(18, t - 9) for t in T]
        elif tur == 'dog15':
            D[bozuk_yil] = rng.randint(8, 14)
            T[bozuk_yil] = max(T[bozuk_yil], 32)
        elif tur == 'etik':
            etik = rng.choice([1, 2])
        elif tur == 'denetim':
            den = rng.choice([0, 1])
        O = [t - d for t, d in zip(T, D)]
        k = {'yil30': all(t >= 30 for t in T), 'top120': sum(T) >= 120, 'dog15': all(d >= 15 for d in D), 'dog60': sum(D) >= 60,
             'etik': etik >= 3, 'denetim': den >= 2, 'diger60': sum(O) <= 60}
        bozuklar = [x for x, v in k.items() if not v]
        if tur == 'hepsi' and not bozuklar:
            break
        if tur != 'hepsi' and bozuklar == [tur]:
            break
    else:
        return None
    kisi = _kisi(rng)
    tablo = '\n'.join(f'{y}: toplam {t} kredi (doğrulanabilir {d})' for y, t, d in zip(yillar, T, D))
    s = (f"Ruhsatını 2015 yılında alan ve kesintisiz olarak faaliyette bulunan meslek mensubu {kisi}'nin 2024–2026 dönemine ait sürekli mesleki geliştirme "
         f"kredileri aşağıdaki gibidir (doğrulanabilir dışındaki krediler diğer faaliyetlerden elde edilmiştir):\n{tablo}\n"
         f"Üç yıllık dönemde \"Mesleki Çalışma Standartları ve Etik İlkeler\" konusundan {etik}, \"Denetim; Denetim ve Güvence Standartları\" konusundan {den} kredi "
         f"almıştır. Sürekli Mesleki Geliştirme Eğitimi Yönetmeliği'ne göre aşağıdakilerden hangisi doğrudur?")
    iyi_yil_t = [y for y, t in zip(yillar, T) if t >= 30]
    iyi_yil_d = [y for y, d in zip(yillar, D) if d >= 15]
    ifade = {
        'top120': 'Üç yıllık dönemde en az 120 kredi alma şartını sağlamamıştır.',
        'etik': 'Etik ilkeler konusunda üç yılda en az 3 kredi alma şartını sağlamamıştır.',
        'denetim': 'Denetim konusunda üç yılda en az 2 kredi alma şartını sağlamamıştır.',
        'dog60': 'Üç yıllık dönemde en az 60 kredilik doğrulanabilir eğitim şartını sağlamamıştır.',
        'hepsi': 'Sürekli mesleki geliştirme yükümlülüklerinin tamamını yerine getirmiştir.',
    }
    if tur == 'yil30':
        dogru = f'{yillar[bozuk_yil]} yılı için yılda en az 30 kredi alma şartını sağlamamıştır.'
    elif tur == 'dog15':
        dogru = f'{yillar[bozuk_yil]} yılı için yılda en az 15 kredilik doğrulanabilir eğitim şartını sağlamamıştır.'
    else:
        dogru = ifade[tur]
    cel = [v for kk, v in ifade.items() if kk != tur]
    if iyi_yil_t:
        cel.append(f'{rng.choice(iyi_yil_t)} yılı için yılda en az 30 kredi alma şartını sağlamamıştır.')
    if iyi_yil_d:
        cel.append(f'{rng.choice(iyi_yil_d)} yılı için yılda en az 15 kredilik doğrulanabilir eğitim şartını sağlamamıştır.')
    cel = [c for c in cel if c != dogru]
    o = secenek(dogru, cel, rng)
    e = (f"Yükümlülük: yılda en az 30, üç yılda en az 120 kredi; bunların yılda en az 15, üç yılda en az 60 kredisi doğrulanabilir eğitimden; üç yılda etik konusundan "
         f"en az 3, denetim konusundan en az 2 kredi. {kisi}: yıllık toplamlar {', '.join(map(str, T))} (toplam {sum(T)}); doğrulanabilir {', '.join(map(str, D))} "
         f"(toplam {sum(D)}); etik {etik}, denetim {den}. Doğru ifade: {dogru}")
    return paket('Sürekli mesleki geliştirme', s, o, e, 'SMG Yön. md. 11', 'm:smg', ('smg', tur, tuple(T), tuple(D), etik, den))


EGITIM = {
    'tezli': ('muhasebe ve finansman alanında tezli yüksek lisans öğrenimini', 12,
              'İlgili alanlarda tezli yüksek lisans yapanların bu süreleri en fazla bir yıl staj süresinden sayılır.'),
    'tezsiz': ('işletme alanında tezsiz yüksek lisans öğrenimini', 6,
               'Tezsiz yüksek lisans yapanların bu süreleri en fazla altı ay staj süresinden sayılır.'),
    'uzaktan': ('maliye alanında uzaktan öğretim yoluyla yüksek lisans öğrenimini', 6,
                'Uzaktan öğretim yoluyla yüksek lisans yapanların bu süreleri en fazla altı ay staj süresinden sayılır.'),
    'doktora': ('iktisat alanında doktora öğrenimini', 18, 'Doktora yapanların bu süreleri en fazla on sekiz ay staj süresinden sayılır.'),
    'dil': ('Birlik tarafından akredite edilen dört aylık bir yabancı dil programını', 3,
            'Birlik tarafından akredite edilen yabancı dil programlarında geçen süreler en fazla üç ay staj süresinden sayılır.'),
    'karma': ('önce muhasebe alanında tezli yüksek lisans, ardından maliye alanında doktora öğrenimini ve ayrıca Birlikçe akredite bir yabancı dil programını', 18,
              'Doktora yapanların bu süreleri en fazla on sekiz ay staj süresinden sayılır ve bunlar yabancı dil ile yüksek lisans haklarından ayrıca yararlanamaz.'),
}


def m_staj_sure(rng, yasak):
    if 'm:stajsure' in yasak:
        return None
    kod = rng.choice(list(EGITIM))
    metin, sayilan, kural = EGITIM[kod]
    kisi = _kisi(rng)
    dogru = 36 - sayilan
    cel = [36, 24, 30, 33, 18, 27, 12, 6, 3, 21]
    s = (f"Staja başlayacak olan aday {kisi}, {metin} tamamlamış ve diplomasını ya da belgesini almıştır. Staj Yönetmeliği'ne göre bu süreler dikkate alındığında "
         f"{kisi}'nin meslek mensubu yanında fiilen yapması gereken staj süresi en az kaç aydır?")
    e = f'Staj süresi üç yıldır (36 ay). {kural} Fiilen yapılması gereken staj: 36 − {sayilan} = {dogru} ay.'
    o = secenek(f'{dogru} ay', [f'{c} ay' for c in cel], rng)
    return paket('Staj', s, o, e, 'Staj Yön. md. 8-9', 'm:stajsure', ('staj', kod))


ODA = {'m_oda_yk': m_oda_yk, 'm_gk_yeter': m_gk_yeter, 'm_oda_dk': m_oda_dk, 'm_secilme': m_secilme, 'm_delege': m_delege,
       'm_birlik_pay': m_birlik_pay, 'm_kurul_bilesim': m_kurul_bilesim, 'm_sure_oda': m_sure_oda}
RUHSAT = {'m_sure_ruhsat': m_sure_ruhsat}
CALISMA = {'m_sure_calisma': m_sure_calisma}
DISIPLIN = {'m_ceza': m_ceza, 'm_tekerrur': m_tekerrur, 'm_sure_disiplin': m_sure_disiplin}
STAJ = {'m_sinav_ort': m_sinav_ort, 'm_smg': m_smg, 'm_staj_sure': m_staj_sure, 'm_sure_sinav': m_sure_sinav}
OZEL = {**ODA, **RUHSAT, **CALISMA, **DISIPLIN, **STAJ}
