"""SPK Mevzuatı — vaka, tarih ve hesap üreticileri.
Her üretici (rng, yasak) alır ve doğru cevabı o[0] olan bir soru sözlüğü döndürür (motor doğruyu hedef harfe taşır).
Tarih sorularında son gün hafta sonuna veya resmî tatile denk gelirse kurgu reddedilir; böylece süre uzama tartışmasına girmeden tek ve kesin cevap kalır.
Yıllık güncellenen parasal sınırlar (idari para cezası alt-üst sınırı, azami tazmin tutarı) cevaba girmeyecek şekilde kurgulanmıştır."""
import datetime as dt
import math
from hukuk_sablon import tarih, tatil, gun_ekle, secenek, paket, tl, KISI

ORTAKLIK = ['(A) A.Ş.', '(B) A.Ş.', '(K) A.Ş.', '(L) A.Ş.', '(N) A.Ş.', '(P) A.Ş.', '(R) A.Ş.', '(V) A.Ş.']


def say(n):
    return f'{n:,}'.replace(',', '.')


def fiyat(x):
    return f'{x:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.') + ' TL'


def _ortaklik(rng):
    return rng.choice(ORTAKLIK)


def _kisi(rng, haric=()):
    return rng.choice([k for k in KISI if k not in haric])


# ============================================================================= HALKA AÇIK ORTAKLIKLAR
def s_bagimsiz(rng, yasak):
    if 's:bag' in yasak:
        return None
    n = rng.choice([5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 7, 8, 10, 11, 13, 14])
    dogru = max(2, math.ceil(n / 3))
    o = secenek(str(dogru), [str(x) for x in range(1, 8)] + [str(n // 2), str(n // 3)], rng)
    ort = _ortaklik(rng)
    s = (f"Payları borsada işlem gören, banka olmayan ve Kurumsal Yönetim Tebliği'ndeki istisnalardan yararlanmayan {ort}'nin yönetim kurulu {n} üyeden "
         f"oluşmaktadır. Kurumsal Yönetim Tebliği'ne göre bu yönetim kurulunda en az kaç bağımsız üye bulunmalıdır?")
    ucte = n / 3
    if dogru == 2 and math.ceil(ucte) < 2:
        hes = f'{n} ÷ 3 = {ucte:.2f}'.replace('.', ',') + ' olsa da bağımsız üye sayısı ikiden az olamaz'
    elif abs(ucte - round(ucte)) < 1e-9:
        hes = f'{n} ÷ 3 = {int(round(ucte))}'
    else:
        hes = f'{n} ÷ 3 = {ucte:.2f}'.replace('.', ',') + f'; küsurat izleyen tam sayıya tamamlanır → {math.ceil(ucte)}'
    e = (f'Bağımsız üye sayısı toplam üye sayısının üçte birinden az olamaz, küsuratlar izleyen tam sayı olarak dikkate alınır ve her durumda ikiden az olamaz. '
         f'{hes}. Cevap: {dogru}.')
    return paket('Kurumsal yönetim', s, o, e, 'KY Tebliği', 's:bag', ('bag', n))


def s_pat(rng, yasak):
    if 's:pat' in yasak:
        return None
    ort, kisi = _ortaklik(rng), _kisi(rng)
    tur = rng.choice(['fiyat', 'fiyat', 'kontrol'])
    if tur == 'fiyat':
        for _ in range(200):
            a = round(rng.uniform(18, 95), 2)
            b = round(a * rng.choice([rng.uniform(0.78, 0.95), rng.uniform(1.05, 1.28)]), 2)
            c = round(max(a, b) * rng.uniform(1.03, 1.12), 2)
            d = round(min(a, b) * rng.uniform(0.9, 0.98), 2)
            ort_ab = round((a + b) / 2, 2)
            degerler = {max(a, b), min(a, b), c, d, ort_ab}
            if len(degerler) == 5:
                break
        else:
            return None
        dogru = max(a, b)
        s = (f"{ort}'nin yönetim kontrolünü sağlayan payların {kisi}'ye devrine ilişkin anlaşma kamuya duyurulmuştur. Duyurudan önceki altı aylık dönemde borsada "
             f"oluşan günlük düzeltilmiş ağırlıklı ortalama fiyatların aritmetik ortalaması {fiyat(a)}, {kisi}'nin son altı ay içinde aynı grup paylar için ödediği "
             f"en yüksek fiyat {fiyat(b)}, duyuru günündeki kapanış fiyatı ise {fiyat(c)}'dir. Pay Alım Teklifi Tebliği'ne göre zorunlu pay alım teklifi fiyatı "
             f"pay başına en az ne kadar olmalıdır?")
        o = [fiyat(dogru), fiyat(min(a, b)), fiyat(c), fiyat(d), fiyat(ort_ab)]
        e = (f'Zorunlu pay alım teklifi fiyatı; duyurudan önceki altı aylık dönemde oluşan günlük düzeltilmiş ağırlıklı ortalama fiyatların aritmetik ortalaması '
             f'({fiyat(a)}) ile teklifte bulunanın son altı ayda aynı grup paylara ödediği en yüksek fiyattan ({fiyat(b)}) düşük olamaz. Bu nedenle ikisinden '
             f'yüksek olanı, {fiyat(dogru)} esas alınır; duyuru günü kapanış fiyatı dikkate alınmaz.')
        return paket('Pay alım teklifi', s, o, e, 'PAT Tebliği', 's:pat', ('patf', a, b))
    eski = round(rng.uniform(30, 49), 1)
    yeni = round(rng.choice([rng.uniform(50.6, 66), rng.uniform(eski + 0.8, 49.8)]), 1)
    if yeni <= eski or abs(yeni - 50) < 0.5:
        return None
    pct = lambda x: ('%' + f'{x:.1f}').replace('.', ',')
    s = (f"{kisi}, {ort}'nin oy haklarında {pct(eski)} paya sahipken borsadan yaptığı alımlarla oy haklarındaki payını {pct(yeni)} oranına çıkarmıştır. "
         f"{ort}'nin esas sözleşmesinde yönetim kurulu üyelerini seçme imtiyazı bulunmamaktadır. 6362 sayılı Kanun ve Pay Alım Teklifi Tebliği'ne göre "
         f"aşağıdakilerden hangisi doğrudur?")
    s1 = 'Yönetim kontrolü kazanıldığından diğer ortakların paylarını satın almak için pay alım teklifinde bulunma zorunluluğu doğar.'
    s2 = 'Oy haklarının yüzde ellisinden fazlasına ulaşılmadığından pay alım teklifi zorunluluğu doğmaz.'
    diger = ['Pay alım teklifi zorunluluğu ancak oy haklarının yüzde doksan sekizine ulaşılmasıyla doğar.',
             'Pay alım teklifi zorunluluğu için oy haklarının üçte ikisine ulaşılması gerekir.',
             'Borsadan yapılan alımlar yönetim kontrolünün hesabında dikkate alınmaz.',
             'Pay alım teklifi her durumda gönüllüdür; yönetim kontrolünün kazanılması zorunluluk doğurmaz.']
    if yeni > 50:
        o = [s1, s2] + rng.sample(diger, 3)
        e = (f'Yönetim kontrolü, oy haklarının yüzde ellisinden fazlasına sahip olunmasıyla kazanılır. {kisi} payını {pct(yeni)} oranına çıkararak yönetim kontrolünü '
             f'elde ettiğinden diğer ortakların paylarını satın almak için pay alım teklifinde bulunmak zorundadır.')
    else:
        o = [s2, s1] + rng.sample(diger, 3)
        e = (f'Yönetim kontrolü için oy haklarının yüzde ellisinden fazlasına veya yönetim kurulu üyelerinin çoğunluğunu seçme imtiyazına sahip olunması gerekir. '
             f'{pct(yeni)} bu eşiğin altında kaldığından ve imtiyaz da bulunmadığından pay alım teklifi zorunluluğu doğmaz.')
    return paket('Pay alım teklifi', s, o, e, '6362 md. 26', 's:pat', ('patk', eski, yeni))


def s_kar_avans(rng, yasak):
    if 's:avans' in yasak:
        return None
    ort = _ortaklik(rng)
    p = rng.randrange(40, 400) * 100_000
    yarim = p // 2
    tur = rng.choice(['toplam', 'kalan', 'kalan'])
    if tur == 'toplam':
        q = int(yarim * rng.uniform(1.4, 2.6)) // 10_000 * 10_000
        s = (f"{ort}'nin bir önceki yıla ait yıllık finansal tablolarında dönem kârı {tl(p)}'dir. Esas sözleşmesinde hüküm bulunan ve genel kurulca yetkilendirilen "
             f"yönetim kurulu, cari yılın altı aylık ara dönem finansal tablolarında {tl(q)} net dağıtılabilir kâr bulunduğunu tespit etmiştir. 6362 sayılı Kanun'a göre "
             f"bu hesap döneminde dağıtılabilecek kâr payı avansının toplamı en fazla ne kadardır?")
        dogru = yarim
        alt = [p, q, q // 2, p // 4, p // 3 // 10_000 * 10_000, q - yarim]
        e = (f'Bir hesap döneminde dağıtılacak kâr payı avansının toplamı, bir önceki yıla ait dönem kârının yarısını aşamaz: {tl(p)} ÷ 2 = {tl(yarim)}. '
             f'Ara dönemdeki dağıtılabilir kâr ({tl(q)}) bu sınırdan yüksek olduğundan sınırlayıcı olan tutar {tl(yarim)}\'dir.')
    else:
        x = int(yarim * rng.uniform(0.2, 0.7)) // 10_000 * 10_000
        q = int(yarim * rng.uniform(1.3, 2.2)) // 10_000 * 10_000
        s = (f"{ort}'nin bir önceki yıla ait yıllık finansal tablolarında dönem kârı {tl(p)}'dir. Ortaklık, cari yılın ilk üç aylık ara dönem finansal tablolarına "
             f"dayanarak {tl(x)} kâr payı avansı dağıtmıştır. Altı aylık ara dönem finansal tablolarındaki net dağıtılabilir kâr {tl(q)}'dir. 6362 sayılı Kanun'a göre "
             f"ortaklık aynı hesap döneminde en fazla ne kadar ek kâr payı avansı dağıtabilir?")
        dogru = yarim - x
        alt = [yarim, p - x, q - x, x, q // 2 - x, p // 4]
        e = (f'Bir hesap döneminde dağıtılacak kâr payı avansının toplamı bir önceki yıla ait dönem kârının yarısını ({tl(p)} ÷ 2 = {tl(yarim)}) aşamaz. Aynı '
             f'hesap döneminde dağıtılmış olan {tl(x)} bu sınırdan düşülür: {tl(yarim)} − {tl(x)} = {tl(dogru)}.')
    o = secenek(tl(dogru), [tl(a) for a in alt if a > 0], rng)
    return paket('Kâr payı ve kâr payı avansı', s, o, e, '6362 md. 20', 's:avans', ('avans', tur, p), c='2026/1')


def _is_gunu_tarih(rng, aylar, yillar=(2026, 2027)):
    for _ in range(200):
        d = dt.date(rng.choice(yillar), rng.choice(aylar), rng.randint(1, 28))
        if not tatil(d):
            return d
    return None


def s_gk_ilan(rng, yasak):
    if 's:gk' in yasak:
        return None
    t = _is_gunu_tarih(rng, [3, 4, 5, 6, 9, 10, 11])
    if not t:
        return None
    dogru = gun_ekle(t, -22)
    if tatil(dogru):
        return None
    ort = _ortaklik(rng)
    s = (f"Payları borsada işlem gören {ort}'nin genel kurul toplantısı {tarih(t)} tarihinde yapılacaktır. 6362 sayılı Kanun'a göre toplantıya ilişkin ilan "
         f"en geç hangi tarihte yapılmalıdır?")
    alt = [gun_ekle(t, -x) for x in (21, 15, 14, 30, 29, 20)]
    o = secenek(tarih(dogru), [tarih(x) for x in alt], rng)
    e = (f'Halka açık ortaklıklarda genel kurul ilanı, ilan ve toplantı günleri hariç olmak üzere toplantı tarihinden en az üç hafta (21 gün) önce yapılır. '
         f'{tarih(dogru)} tarihinde yapılan ilan ile {tarih(t)} toplantısı arasında {tarih(gun_ekle(dogru, 1))} – {tarih(gun_ekle(t, -1))} arası tam 21 gün kalır; '
         f'daha geç bir ilan bu süreyi sağlamaz.')
    return paket('Genel kurul', s, o, e, '6362 md. 29', 's:gk', ('gk', t), c='2026/2')


# ============================================================================= KAMUYU AYDINLATMA
FR_SENARYO = [
    ('yillik', False, False, 60, 'yıllık finansal raporlarını', 'Konsolide finansal tablo hazırlama yükümlülüğü bulunmayan borsa şirketleri yıllık finansal raporlarını hesap döneminin bitimini izleyen 60 gün içinde kamuya açıklar.'),
    ('yillik', True, False, 70, 'konsolide yıllık finansal raporlarını', 'Konsolide finansal tablo hazırlama yükümlülüğü bulunan borsa şirketleri yıllık finansal raporlarını hesap döneminin bitimini izleyen 70 gün içinde kamuya açıklar.'),
    ('3', False, False, 30, 'üç aylık ara dönem finansal raporlarını', 'Konsolide tablo hazırlama yükümlülüğü yoksa ara dönem finansal raporlar ara dönemin bitimini izleyen 30 gün içinde açıklanır.'),
    ('9', True, False, 40, 'konsolide dokuz aylık ara dönem finansal raporlarını', 'Konsolide tablo hazırlama yükümlülüğü varsa ara dönem finansal raporlar ara dönemin bitimini izleyen 40 gün içinde açıklanır.'),
    ('9', False, False, 30, 'dokuz aylık ara dönem finansal raporlarını', 'Konsolide tablo hazırlama yükümlülüğü yoksa ara dönem finansal raporlar ara dönemin bitimini izleyen 30 gün içinde açıklanır.'),
    ('3', True, False, 40, 'konsolide üç aylık ara dönem finansal raporlarını', 'Konsolide tablo hazırlama yükümlülüğü varsa ara dönem finansal raporlar ara dönemin bitimini izleyen 40 gün içinde açıklanır.'),
    ('6', False, True, 40, 'sınırlı bağımsız denetimden geçen altı aylık ara dönem finansal raporlarını', 'Konsolide tablo yükümlülüğü yoksa süre 30 gündür; ara dönem tabloların sınırlı bağımsız denetime tabi olması hâlinde 10 gün eklenir: 30 + 10 = 40 gün.'),
    ('6', True, True, 50, 'sınırlı bağımsız denetimden geçen konsolide altı aylık ara dönem finansal raporlarını', 'Konsolide tablo yükümlülüğü varsa süre 40 gündür; sınırlı bağımsız denetim nedeniyle 10 gün eklenir: 40 + 10 = 50 gün.'),
]


def s_fin_rapor(rng, yasak):
    if 's:fr' in yasak:
        return None
    for _ in range(60):
        donem, kons, sd, n, ad, kural = rng.choice(FR_SENARYO)
        y = rng.choice([2025, 2026])
        son_gun = {'yillik': dt.date(y, 12, 31), '3': dt.date(y + 1, 3, 31), '6': dt.date(y + 1, 6, 30), '9': dt.date(y, 9, 30)}[donem]
        son = gun_ekle(son_gun, n)
        if tatil(son):
            continue
        ort = _ortaklik(rng)
        s = (f"Payları borsada işlem gören {ort}, {tarih(son_gun)} tarihinde sona eren döneme ilişkin {ad} kamuya açıklayacaktır. Sermaye Piyasasında Finansal "
             f"Raporlamaya İlişkin Esaslar Tebliği'ne göre bu raporlar en geç hangi tarihe kadar kamuya açıklanmalıdır?")
        alt = [gun_ekle(son_gun, x) for x in (30, 40, 50, 60, 70, 90, 45) if x != n]
        o = secenek(tarih(son), [tarih(x) for x in alt], rng)
        if not o:
            continue
        e = f'{kural} {tarih(son_gun)} + {n} gün = {tarih(son)}.'
        return paket('Finansal raporlama', s, o, e, 'FR Tebliği md. 10, 11', 's:fr', ('fr', donem, kons, sd, y))
    return None


# ============================================================================= DENETİM, TEDBİRLER VE YAPTIRIMLAR
def s_ceza(rng, yasak):
    if 's:ceza' in yasak:
        return None
    kisi = _kisi(rng)
    if rng.random() < 0.62:
        m = rng.randrange(12, 300) * 100_000
        s = (f"Kurul, {kisi}'nin sermaye piyasası düzenlemelerine aykırı işlemleri nedeniyle {tl(m)} menfaat sağladığını tespit etmiştir. 6362 sayılı Kanun'a göre "
             f"{kisi}'ye verilecek idari para cezası en az ne kadar olmalıdır?")
        o = secenek(tl(2 * m), [tl(m), tl(3 * m), tl(m // 2), tl(4 * m), tl(m + m // 2)], rng)
        e = (f'Aykırılık yoluyla menfaat sağlanmışsa idari para cezası bu menfaatin iki katından az olamaz: 2 × {tl(m)} = {tl(2 * m)}. Bu tutar Kanunda öngörülen '
             f'(yeniden değerleme oranında güncellenen) alt sınırın üzerinde kaldığından en az ceza {tl(2 * m)}\'dir.')
        return paket('İdari para cezaları', s, o, e, '6362 md. 103', 's:ceza', ('ceza', m), c='2026/2')
    c = rng.randrange(8, 160) * 300_000
    s = (f"Kurulca verilen ve kesinleşen {tl(c)} tutarındaki idari para cezası tahsil edilmiştir. 6362 sayılı Kanun'a göre bu tutarın ne kadarı "
         f"Yatırımcı Tazmin Merkezine aktarılır?")
    o = secenek(tl(c // 2), [tl(c), tl(c // 4), tl(c // 3), tl(c * 3 // 4), tl(c // 10)], rng)
    e = f'Tahsil edilen idari para cezalarının yarısı genel bütçeye, yarısı Yatırımcı Tazmin Merkezine aktarılır: {tl(c)} ÷ 2 = {tl(c // 2)}.'
    return paket('İdari para cezaları', s, o, e, '6362 md. 105', 's:ceza', ('cezay', c))


SUCLAR = {
    'Bilgi suistimali': [
        "{ort}'nin yönetim kurulu üyesi {k}, ortaklığın henüz kamuya açıklanmamış birleşme kararını öğrenmiş; açıklamadan önce ortaklık paylarını satın alıp "
        "açıklamanın ardından fiyat yükselince satarak kazanç sağlamıştır.",
        "{ort}'nin bağımsız denetimini yürüten ekipte görevli {k}, görevi sırasında öğrendiği ve henüz kamuya açıklanmamış yüksek zarar bilgisine dayanarak "
        "elindeki {ort} paylarını açıklamadan önce satmış ve zarardan kurtulmuştur."],
    'İşlem bazlı piyasa dolandırıcılığı': [
        "{k}, birlikte hareket ettiği kişilerin hesapları arasında karşılıklı alım satım emirleri vererek {ort} paylarında yapay işlem hacmi ve fiyat artışı "
        "izlenimi yaratmış, fiyat yükselince elindeki payları satmıştır.",
        "{k}, {ort} paylarında piyasaya yoğun talep varmış izlenimi uyandırmak amacıyla gerçekleşmesini istemediği büyük hacimli alış emirleri girip kısa süre "
        "içinde iptal ederek fiyatı yükseltmiş ve bu sırada satış yapmıştır."],
    'Bilgi bazlı piyasa dolandırıcılığı': [
        "{k}, sosyal medyada {ort}'nin büyük bir uluslararası ihaleyi kazandığına dair asılsız bir haber yaymış; pay fiyatı yükselince elindeki payları "
        "satarak kazanç sağlamıştır.",
        "{k}, {ort} hakkında gerçeğe aykırı varsayımlara dayanan ve fiyatı etkilemeyi amaçlayan bir analiz raporu hazırlayıp yaymış, oluşan fiyat hareketinden "
        "menfaat sağlamıştır."],
    'Örtülü kazanç aktarımı': [
        "Halka açık {ort}'nin yönetim kurulu, ortaklığa ait bir fabrika binasını hâkim ortağın sahibi olduğu şirkete emsal değerinin çok altında bir bedelle "
        "satarak ortaklığın malvarlığını azaltmıştır."],
    'İzinsiz sermaye piyasası faaliyeti': [
        "{k}, Kuruldan herhangi bir izin almaksızın kurduğu internet sitesi üzerinden yatırımcılardan para toplayarak kaldıraçlı alım satım işlemlerine "
        "aracılık etmiştir."],
    'Kripto varlık hizmet sağlayıcısında zimmet': [
        "Kurul izniyle faaliyet gösteren bir kripto varlık platformunun çalışanı {k}, görevi nedeniyle zilyetliğine bırakılan müşteri kripto varlıklarını "
        "kendi cüzdanına aktararak mal edinmiştir."],
    'Piyasa bozucu eylem': [
        "{k}, makul bir ekonomik gerekçesi bulunmaksızın birçok seansın kapanışına yakın küçük hacimli emirler vererek {ort} paylarının kapanış fiyatını "
        "etkilemiş; ancak eylemler suç unsurlarını taşımadığından idari yaptırım konusu yapılmıştır."],
}
SUC_ACIKLAMA = {
    'Bilgi suistimali': 'Henüz kamuya açıklanmamış bilgiye dayanarak emir verip menfaat sağlamak bilgi suistimalidir (6362 md. 106).',
    'İşlem bazlı piyasa dolandırıcılığı': 'Fiyatlara veya arz ve talebe ilişkin yanıltıcı izlenim uyandırmak amacıyla alım satım yapmak, emir vermek veya emir iptal etmek işlem bazlı piyasa dolandırıcılığıdır (6362 md. 107/1).',
    'Bilgi bazlı piyasa dolandırıcılığı': 'Fiyatları etkilemek amacıyla yalan, yanlış veya yanıltıcı bilgi, haber ya da rapor yayarak menfaat sağlamak bilgi bazlı piyasa dolandırıcılığıdır (6362 md. 107/2).',
    'Örtülü kazanç aktarımı': 'Halka açık ortaklığın kârını veya malvarlığını ilişkili taraflarla emsallerine aykırı işlemlerle azaltmak örtülü kazanç aktarımıdır (6362 md. 21); bu fiil güveni kötüye kullanma suçu kapsamında da cezalandırılır.',
    'İzinsiz sermaye piyasası faaliyeti': 'Kurul izni gerektiren sermaye piyasası faaliyetlerinin izinsiz yürütülmesi izinsiz sermaye piyasası faaliyeti suçudur (6362 md. 109).',
    'Kripto varlık hizmet sağlayıcısında zimmet': 'Kripto varlık hizmet sağlayıcılarında görevi nedeniyle zilyetliğe bırakılan varlıkların zimmetlenmesi ayrı bir suç olarak düzenlenmiştir (6362 md. 110/A).',
    'Piyasa bozucu eylem': 'Makul ekonomik gerekçeyle açıklanamayan ve suç oluşturmayan, piyasaların işleyişini bozan eylemler piyasa bozucu eylemdir ve idari para cezası gerektirir (6362 md. 104).',
}


def s_suc(rng, yasak):
    if 's:suc' in yasak:
        return None
    ad = rng.choice(list(SUCLAR))
    k, ort = _kisi(rng), _ortaklik(rng)
    olay = rng.choice(SUCLAR[ad]).format(k=k, ort=ort)
    s = f'{olay} 6362 sayılı Kanun\'a göre {k}\'nin eylemi aşağıdakilerden hangisini oluşturur?'
    if ad == 'Örtülü kazanç aktarımı':
        s = f'{olay} 6362 sayılı Kanun\'a göre bu işlem aşağıdakilerden hangisini oluşturur?'
    o = [ad] + rng.sample([x for x in SUCLAR if x != ad], 4)
    return paket('Sermaye piyasası suçları', s, o, SUC_ACIKLAMA[ad], '6362 md. 104-110/A', 's:suc', ('suc', ad, olay[:40]))


# ============================================================================= PİYASA KURUMLARI
YTM_UYGUN = [
    "{ad} adlı ve aracı kurumla başka hiçbir ilişkisi bulunmayan bireysel yatırımcının, yatırım hizmeti kapsamında aracı kurumda saklanan ve iade edilmeyen {tutar} nakdi",
    "{ad} adlı ve aracı kurumla başka hiçbir ilişkisi bulunmayan bireysel yatırımcının, aracı kurumda saklanan ancak kendisine teslim edilmeyen payları",
]
YTM_UYGUN_DEGIL = [
    ('Aracı kurumun yönetim kurulu üyesi {ad}\'nin hesabında bulunan ve iade edilmeyen {tutar} nakdi', 'yönetim kurulu üyeleri tazmin edilmez'),
    ('Aracı kurumun genel müdürü {ad}\'nin hesabında bulunan ve iade edilmeyen {tutar} nakdi', 'yöneticiler tazmin edilmez'),
    ('Aracı kurumun sermayesinin {oran} sahip ortak {ad}\'nin hesabında bulunan ve iade edilmeyen {tutar} nakdi', 'sermayenin %5 veya daha fazlasına sahip ortaklar tazmin edilmez'),
    ('Aracı kurumla aynı gruptaki bir şirketin aracı kurumda saklanan ve teslim edilmeyen tahvilleri', 'aynı gruptaki şirketler tazmin edilmez'),
    ('{ad}\'nin, aracı kurum aracılığıyla aldığı payların fiyatının düşmesi nedeniyle uğradığı {tutar} zarar', 'fiyat hareketlerinden doğan zararlar kapsam dışıdır'),
    ('{ad}\'nin, aracı kurumun yatırım danışmanlığı hizmetine dayanarak yaptığı yatırımdan uğradığı {tutar} zarar', 'yatırım danışmanlığından doğan zararlar kapsam dışıdır'),
    ('{ad}\'nin, kitle fonlaması platformu aracılığıyla yaptığı yatırımdan uğradığı {tutar} zarar', 'kitle fonlaması yatırımcı tazminine tabi değildir'),
]


def s_ytm(rng, yasak):
    if 's:ytm' in yasak:
        return None
    adlar = rng.sample(KISI, 5)
    tut = lambda: tl(rng.randrange(4, 90) * 5_000)
    dogru = rng.choice(YTM_UYGUN).format(ad=adlar[0], tutar=tut())
    yan = rng.sample(YTM_UYGUN_DEGIL, 4)
    oranlar = ["%5'ine", "%6'sına", "%8'ine", "%10'una", "%12'sine", "%15'ine"]
    o = [dogru] + [m.format(ad=adlar[i + 1], tutar=tut(), oran=rng.choice(oranlar)) for i, (m, _) in enumerate(yan)]
    s = ("Hakkında tazmin kararı verilen bir aracı kurumdan alacaklı olanlara ilişkin aşağıdaki taleplerden hangisi 6362 sayılı Kanun'a göre Yatırımcı Tazmin "
         "Merkezinin tazmin kapsamındadır?")
    e = ('Tazmin kapsamı, yatırım hizmeti kapsamında saklanan veya yönetilen nakit ve sermaye piyasası araçlarına ilişkin taleplerdir; bu nedenle ilişkisiz bireysel '
         'yatırımcının talebi kapsamdadır. Diğerlerinde: ' + '; '.join(neden for _, neden in yan) + '.')
    return paket('Yatırımcı tazmini', s, o, e, '6362 md. 84', 's:ytm', ('ytm', dogru[:30], tuple(sorted(m[:12] for m, _ in yan))), c='2026/1')


# ============================================================================= YATIRIM KURULUŞLARI
UYG = [
    ("Bir aracı kurumun genel müşterisi {k}, aracı kurumdan kendisine özel yatırım tavsiyesi almak üzere yatırım danışmanlığı hizmeti talep etmektedir.",
     'Yerindelik testi yapılması zorunludur.',
     'Bireysel portföy yöneticiliği ve yatırım danışmanlığı hizmetlerinden önce yerindelik testi yapılması zorunludur.'),
    ("Bir aracı kurumun genel müşterisi {k}, portföyünün vekil sıfatıyla yönetilmesi için aracı kurumla bireysel portföy yöneticiliği sözleşmesi imzalamak istemektedir.",
     'Yerindelik testi yapılması zorunludur.',
     'Bireysel portföy yöneticiliği hizmetinden önce müşterinin yatırım amaçları, mali durumu ile bilgi ve tecrübesini değerlendiren yerindelik testi yapılır.'),
    ("Bir aracı kurumun genel müşterisi {k}, aracı kurum aracılığıyla kaldıraçlı alım satım işlemi yapmak için emir iletmek istemektedir.",
     'Uygunluk testi yapılması zorunludur.',
     'Genel müşterilere pazarlanan veya talep edilen ürün ve hizmetler için uygunluk testi yapılır; kaldıraçlı işlemler muafiyet kapsamında değildir.'),
    ("Bir aracı kurumun genel müşterisi {k}, borsada işlem gören ve Hazine tarafından ihraç edilmiş bir devlet tahvilini aracı kurum aracılığıyla satın almak istemektedir.",
     'Uygunluk testi yapılması zorunlu değildir.',
     'Borsada ve teşkilatlanmış diğer pazar yerlerinde işlem gören kamu borçlanma araçları için uygunluk testi yapılması zorunlu değildir; müşteri bu konuda bilgilendirilir.'),
    ("Bir aracı kurumun profesyonel müşteri olarak sınıflandırdığı bir emeklilik fonu, aracı kurum aracılığıyla türev araç işlemleri için emir iletmek istemektedir.",
     'Uygunluk testi yapılması zorunlu değildir.',
     'Uygunluk testi yükümlülüğü genel müşterilere yöneliktir; profesyonel müşterilere uygunluk testi yapılması zorunlu değildir.'),
]
UYG_SECENEK = ['Yerindelik testi yapılması zorunludur.', 'Uygunluk testi yapılması zorunludur.', 'Uygunluk testi yapılması zorunlu değildir.',
               'Hizmet ancak işlem bazında Kurul onayı alınarak sunulabilir.', 'Müşteriyle sözleşme imzalanmasına gerek yoktur.']


def s_uygunluk(rng, yasak):
    if 's:uyg' in yasak:
        return None
    olay, dogru, neden = rng.choice(UYG)
    k = _kisi(rng)
    s = (f"{olay.format(k=k)} Yatırım Hizmetleri ve Yatırım Kuruluşları tebliğlerine göre aracı kurumun bu hizmeti sunmadan önceki yükümlülüğü "
         f"bakımından aşağıdakilerden hangisi doğrudur?")
    o = [dogru] + [x for x in UYG_SECENEK if x != dogru]
    return paket('Müşteri ilişkileri ve müşteri varlıkları', s, o, neden, 'YH Tebliği md. 40', 's:uyg', ('uyg', olay[:30]), c='2026/2')


# ============================================================================= KOLEKTİF YATIRIM KURULUŞLARI
def s_para_piyasasi(rng, yasak):
    if 's:ppf' in yasak:
        return None
    for _ in range(50):
        uzun = rng.randint(190, 420)
        kisalar = rng.sample(range(7, 184), 4)
        araclar = ['Hazine bonosu', 'devlet tahvili', 'banka bonosu', 'finansman bonosu', 'ters repo sözleşmesi']
        a_uzun = rng.choice(araclar[:4])
        d = rng.sample(araclar, 4)
        o = [f'Vadesine {uzun} gün kalmış {a_uzun}'] + [f'Vadesine {g} gün kalmış {a}' for g, a in zip(kisalar, d)]
        if len(set(o)) == 5:
            break
    else:
        return None
    s = ("Bir para piyasası fonunun portföy yöneticisi portföye yeni varlıklar almayı değerlendirmektedir. Yatırım Fonlarına İlişkin Esaslar Tebliği'ne göre "
         "aşağıdaki varlıklardan hangisinin portföye alınması, para piyasası fonları için öngörülen tek tek varlık vade sınırı nedeniyle mümkün değildir?")
    e = (f'Para piyasası fonlarının portföyü devamlı olarak vadesine en fazla 184 gün kalmış likiditesi yüksek araçlardan oluşur ve portföyün günlük ağırlıklı '
         f'ortalama vadesi 45 günü aşamaz. Vadesine {uzun} gün kalmış araç 184 gün sınırını aştığından portföye alınamaz; diğerleri bu sınırın içindedir.')
    return paket('Fon türleri', s, o, e, 'Fon Tebliği md. 6', 's:ppf', ('ppf', uzun, tuple(sorted(kisalar))), c='2026/1')


def s_cikarma(rng, yasak):
    if 's:cik' in yasak:
        return None
    ort, kisi = _ortaklik(rng), _kisi(rng)
    pct = lambda x: ('%' + f'{x:.1f}').replace('.', ',')
    eski = round(rng.uniform(90.5, 95.5), 1)
    if rng.random() < 0.6:
        yeni = round(rng.uniform(98.1, 99.4), 1)
    else:
        yeni = round(rng.uniform(max(eski + 0.5, 96.0), 97.8), 1)
    s = (f"{kisi}, {ort}'nin oy haklarında {pct(eski)} paya sahipken borsadan yaptığı pay alımlarıyla oy haklarındaki payını {pct(yeni)} oranına çıkarmış ve durumu kamuya "
         f"açıklamıştır. Ortaklıktan Çıkarma ve Satma Hakları Tebliği'ne göre aşağıdakilerden hangisi doğrudur?")
    s_dogar = 'Diğer ortakların satma hakkı doğar ve bu hak iki aylık hak düşürücü süre içinde kullanılabilir.'
    s_dogmaz = 'Ortaklıktan çıkarma ve satma hakları doğmaz; bunun için oy haklarının en az yüzde doksan sekizine ulaşılması gerekir.'
    diger = ['Diğer ortakların satma hakkı doğar ve bu hak üç yıllık süre içinde kullanılabilir.',
             f'{kisi}, diğer ortaklara satma hakkı tanınmaksızın hemen ortaklıktan çıkarma hakkını kullanabilir.',
             'Haklar yalnızca pay alım teklifi yoluyla eşik aşıldığında doğar; borsadan yapılan alımlar dikkate alınmaz.',
             'Ortaklıktan çıkarma hakkı için oy haklarının tamamına sahip olunması gerekir.']
    if yeni >= 98:
        o = [s_dogar, s_dogmaz] + rng.sample(diger, 3)
        e = (f'Oy haklarının yüzde doksan sekizine veya daha fazlasına ulaşılması hâlinde hâkim ortak için ortaklıktan çıkarma, diğer ortaklar için satma hakkı doğar. '
             f'{pct(yeni)} bu eşiği aştığından diğer ortaklar satma haklarını iki aylık hak düşürücü süre içinde kullanabilir; hâkim ortak ise bu sürenin sonunu izleyen '
             f'üç iş günü içinde çıkarma hakkını kullanabilir.')
    else:
        o = [s_dogmaz, s_dogar] + rng.sample(diger, 3)
        e = (f'Ortaklıktan çıkarma ve satma hakları, oy haklarının yüzde doksan sekizine veya daha fazlasına ulaşılmasıyla doğar. {pct(yeni)} bu eşiğin altında '
             f'olduğundan haklar doğmaz.')
    return paket('Ortaklıktan çıkarma ve satma hakları', s, o, e, 'Çıkarma Tebliği', 's:cik', ('cik', eski, yeni))


HAO = {'s_bagimsiz': s_bagimsiz, 's_pat': s_pat, 's_kar_avans': s_kar_avans, 's_gk_ilan': s_gk_ilan, 's_cikarma': s_cikarma}
KA = {'s_fin_rapor': s_fin_rapor}
YAPTIRIM = {'s_ceza': s_ceza, 's_suc': s_suc}
PIYASA = {'s_ytm': s_ytm}
YK = {'s_uygunluk': s_uygunluk}
KOLEKTIF = {'s_para_piyasasi': s_para_piyasasi}
OZEL = {**HAO, **KA, **YAPTIRIM, **PIYASA, **YK, **KOLEKTIF}
