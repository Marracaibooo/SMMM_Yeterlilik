"""Hukuk — vaka ve süre/tutar hesabı üreticileri.
Her üretici (rng, yasak) alır ve doğru cevabı o[0] olan bir soru sözlüğü döndürür (motor doğruyu hedef harfe taşır).
Tarih soruları 2026–2027 içinde kurulur; resmî tatil, dini bayram (arife dahil, tampon günlerle) ve adli tatil dönemlerine
düşen kurgular reddedilir; böylece cevap tatil/uzama tartışmasına girmeden tek ve kesin olur. İYUK sorularında
sürenin son günü hafta sonuna denk gelirse İYUK md. 8 uyarınca ilk iş gününe uzatılır ve bu açıklamada gösterilir."""
import datetime as dt

AYLAR = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık']
GUN = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar']
SABIT = {(1, 1), (4, 23), (5, 1), (5, 19), (7, 15), (8, 30), (10, 28), (10, 29)}  # 28 Ekim yarım gün: güvenli tarafta tutulur


def _aralik(a, b):
    d, s = a, set()
    while d <= b:
        s.add(d)
        d += dt.timedelta(days=1)
    return s


# 2026–2027 bayramları (arife dahil) ± tampon; 2028–2038 için yaklaşık tarihler geniş tamponla (yıl bazlı sürelerin son günü için)
DINI = set()
for a, b in [((2026, 3, 17), (2026, 3, 24)), ((2026, 5, 24), (2026, 6, 1)), ((2027, 3, 6), (2027, 3, 13)), ((2027, 5, 13), (2027, 5, 21))]:
    DINI |= _aralik(dt.date(*a), dt.date(*b))
for y, m, d in [(2028, 2, 26), (2028, 5, 4), (2029, 2, 14), (2029, 4, 23), (2030, 2, 4), (2030, 4, 12), (2031, 1, 24), (2031, 4, 1),
                (2032, 1, 14), (2032, 3, 21), (2033, 1, 2), (2033, 3, 11), (2033, 12, 22), (2034, 2, 28), (2034, 12, 11), (2035, 2, 17),
                (2035, 11, 30), (2036, 2, 6), (2036, 11, 19), (2037, 1, 26), (2037, 11, 8), (2038, 1, 15), (2038, 10, 29)]:
    b = dt.date(y, m, d)
    DINI |= _aralik(b - dt.timedelta(days=4), b + dt.timedelta(days=7))

SIRKET = ['(A) AŞ', '(B) AŞ', '(K) AŞ', '(M) AŞ', '(T) AŞ', '(Y) AŞ', '(Z) AŞ', '(S) AŞ']
KISI = ['(B)', '(C)', '(D)', '(E)', '(M)', '(S)', '(T)', '(Z)']
ILLER = {'İstanbul': "İstanbul'da", 'Ankara': "Ankara'da", 'İzmir': "İzmir'de", 'Bursa': "Bursa'da", 'Kocaeli': "Kocaeli'de",
         'Antalya': "Antalya'da", 'Konya': "Konya'da", 'Kayseri': "Kayseri'de"}
YAZI = {2: 'iki', 3: 'üç', 4: 'dört', 5: 'beş', 6: 'altı', 7: 'yedi', 8: 'sekiz', 10: 'on', 12: 'on iki'}


# ----------------------------------------------------------------------------- yardımcılar
def tarih(d):
    return f'{d.day} {AYLAR[d.month - 1]} {d.year}'


def tarih_g(d):
    return f'{tarih(d)} {GUN[d.weekday()]}'


def tatil(d):
    return d.weekday() >= 5 or (d.month, d.day) in SABIT or d in DINI


def is_gunu(d):
    return not tatil(d)


def adli(d):
    """Adli tatil ve 7 günlük uzama penceresi (tampon dahil)."""
    return (d.month == 7 and d.day >= 15) or d.month == 8 or (d.month == 9 and d.day <= 10)


def gun_ekle(d, n):
    return d + dt.timedelta(days=n)


def ay_sonu(y, m):
    return (dt.date(y + m // 12, m % 12 + 1, 1) - dt.timedelta(days=1))


def ay_ekle(d, n):
    m = d.month - 1 + n
    y, m = d.year + m // 12, m % 12 + 1
    return dt.date(y, m, min(d.day, ay_sonu(y, m).day))


def ay_sonu_ekle(d, n):
    m = d.month - 1 + n
    y, m = d.year + m // 12, m % 12 + 1
    return ay_sonu(y, m)


def yil_ekle(d, n):
    if d.month == 2 and d.day == 29:
        return dt.date(d.year + n, 2, 28)
    return dt.date(d.year + n, d.month, d.day)


def is_gunu_ekle(d, n):
    say = 0
    while say < n:
        d += dt.timedelta(days=1)
        if is_gunu(d):
            say += 1
    return d


def ilk_is_gunu(d):
    while tatil(d):
        d += dt.timedelta(days=1)
    return d


def temiz(a, b, adli_kontrol=False):
    """a..b arasında bayram/sabit tatil yok; istenirse adli tatil penceresi de yok."""
    d = a
    while d <= b:
        if (d.month, d.day) in SABIT or d in DINI or (adli_kontrol and adli(d)):
            return False
        d += dt.timedelta(days=1)
    return True


def rastgele_gun(rng, yillar=(2026, 2027)):
    return dt.date(rng.choice(yillar), rng.randint(1, 12), rng.randint(1, 28))


def tl(n):
    n = round(n, 2)
    if abs(n - round(n)) < 1e-9:
        return f'{int(round(n)):,}'.replace(',', '.') + ' TL'
    s = f'{n:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return s + ' TL'


def yuzde(x):
    s = f'{x:.2f}'.rstrip('0').rstrip('.')
    return '%' + s.replace('.', ',')


def yuzde_ini(n):
    """'%n' + 3. tekil iyelik + belirtme eki: %55'ini, %40'ını, %30'unu, %20'sini, %100'ünü."""
    if n % 100 == 0 and n:
        son = 'yüz'
    elif n % 10:
        son = ['', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz'][n % 10]
    else:
        son = ['', 'on', 'yirmi', 'otuz', 'kırk', 'elli', 'altmış', 'yetmiş', 'seksen', 'doksan'][(n // 10) % 10]
    unlu = [c for c in son if c in 'aeıioöuü'][-1]
    ek = {'a': 'ı', 'ı': 'ı', 'e': 'i', 'i': 'i', 'o': 'u', 'u': 'u', 'ö': 'ü', 'ü': 'ü'}[unlu]
    return f"%{n}'" + ('s' if son[-1] in 'aeıioöuü' else '') + ek + 'n' + ek


def secenek(dogru, celdirici, rng):
    c = [x for x in dict.fromkeys(celdirici) if x != dogru]
    if len(c) < 4:
        return None
    return [dogru] + rng.sample(c, 4)


def paket(konu, s, o, e, ref, fid, imza, c=''):
    if not o or len(set(o)) < 5:
        return None
    q = dict(konu=konu, tip='Vaka', s=s, o=o, e=e, ref=ref, fids=[fid], imza=imza)
    if c:
        q['c'] = c
    return q


def tarih_secenek(dogru, adaylar, rng):
    return secenek(tarih(dogru), [tarih(x) for x in adaylar], rng)


# ============================================================================= TİCARET HUKUKU
def t_cek(rng, yasak):
    if 'h:cek' in yasak:
        return None
    for _ in range(200):
        d = rastgele_gun(rng)
        tur = rng.choice(['ayni', 'farkli', 'zaman', 'zaman'])
        farkli = tur == 'farkli' or (tur == 'zaman' and rng.random() < 0.5)
        son = ay_ekle(d, 1) if farkli else gun_ekle(d, 10)
        if not is_gunu(son) or not temiz(d, son):
            continue
        il1, il2 = rng.sample(list(ILLER), 2)
        yer = (f'{ILLER[il1]} {tarih(d)} tarihinde düzenlenen ve {ILLER[il2]}ki bir banka şubesinde ödenecek' if farkli
               else f'{ILLER[il1]} {tarih(d)} tarihinde düzenlenen ve aynı yerdeki bir banka şubesinde ödenecek')
        if tur != 'zaman':
            s = f'{yer} çek, hamil tarafından muhatap bankaya en geç hangi tarihte ibraz edilmelidir?'
            alt = [gun_ekle(d, 10), ay_ekle(d, 1), gun_ekle(d, 15), gun_ekle(d, 7), ay_ekle(d, 3), gun_ekle(d, 30), gun_ekle(d, 8)]
            alt = [x for x in alt if x != son]
            o = tarih_secenek(son, alt, rng)
            e = (f'Türkiye\'de ödenecek çek, düzenlendiği yerde ödenecekse on gün, başka bir yerde ödenecekse bir ay içinde ibraz edilir; süre düzenleme '
                 f'tarihinden itibaren işler. {"Ödeme yeri farklı olduğundan bir ay" if farkli else "Aynı yerde ödeneceğinden on gün"}: {tarih(son)}.')
            imza = ('cek', d, farkli)
        else:
            zs = yil_ekle(son, 3)
            if not is_gunu(zs):
                continue
            s = (f'{yer} çek, ibraz süresi içinde ibraz edilmiş ve karşılıksız çıkmıştır. Hamilin düzenleyene karşı '
                 f'başvurma hakkı hangi tarihte zamanaşımına uğrar?')
            alt = [yil_ekle(d, 3), gun_ekle(son, 182), yil_ekle(son, 1), yil_ekle(son, 10), yil_ekle(son, 5), yil_ekle(gun_ekle(d, 10) if farkli else ay_ekle(d, 1), 3)]
            alt = [x for x in alt if x != zs]
            o = tarih_secenek(zs, alt, rng)
            e = (f'Çekte hamilin düzenleyen ve cirantalara karşı başvurma hakları ibraz süresinin bitiminden itibaren üç yılda zamanaşımına uğrar. '
                 f'İbraz süresi {"bir ay" if farkli else "on gün"} olduğundan {tarih(son)} tarihinde biter; + 3 yıl = {tarih(zs)}.')
            imza = ('cekz', d, farkli)
        return paket('Kambiyo senetleri', s, o, e, 'TTK md. 796, 814', 'h:cek', imza)
    return None


def t_bono(rng, yasak):
    if 'h:bono' in yasak:
        return None
    for _ in range(200):
        v = rastgele_gun(rng)
        if not is_gunu(v):
            continue
        tur = rng.choice(['duzenleyen', 'ciranta', 'ciranta2', 'duzenleyen'])
        a, b, c = rng.sample(KISI, 3)
        if tur == 'duzenleyen':
            son = yil_ekle(v, 3)
            s = (f'{a} tarafından düzenlenen ve {b} lehine verilen bononun vadesi {tarih(v)}\'dir. Vadede ödenmeyen bono için hamilin düzenleyene '
                 f'karşı kambiyo senedinden doğan istemi hangi tarihte zamanaşımına uğrar?')
            alt = [yil_ekle(v, 1), gun_ekle(v, 182), yil_ekle(v, 10), yil_ekle(v, 5), yil_ekle(v, 2)]
            e = f'Bonoyu düzenleyen, poliçeyi kabul eden gibi sorumludur; ona karşı istemler vadeden itibaren üç yılda zamanaşımına uğrar: {tarih(son)}.'
        elif tur == 'ciranta':
            p = is_gunu_ekle(v, rng.choice([1, 2]))
            if not temiz(v, p):
                continue
            son = yil_ekle(p, 1)
            s = (f'Vadesi {tarih(v)} olan bir bono ödenmemiş ve hamil süresi içinde {tarih(p)} tarihinde ödememe protestosu çektirmiştir. '
                 f'Hamilin cirantalara karşı istemi hangi tarihte zamanaşımına uğrar?')
            alt = [yil_ekle(v, 1), yil_ekle(p, 3), yil_ekle(v, 3), gun_ekle(p, 182), yil_ekle(p, 2)]
            e = f'Hamilin cirantalara karşı istemleri süresinde çekilen protesto tarihinden itibaren bir yılda zamanaşımına uğrar: {tarih(p)} + 1 yıl = {tarih(son)}.'
        else:
            od = gun_ekle(v, rng.randint(15, 60))
            if not is_gunu(od) or od.day > 28:
                continue
            son = ay_ekle(od, 6)
            s = (f'Vadesi {tarih(v)} olan bononun bedelini, başvuru üzerine ciranta {a} {tarih(od)} tarihinde hamile ödemiştir. Ciranta {a}\'nin '
                 f'kendisinden önceki cirantaya karşı istemi hangi tarihte zamanaşımına uğrar?')
            alt = [yil_ekle(od, 1), ay_ekle(v, 6), yil_ekle(v, 1), yil_ekle(od, 3), ay_ekle(od, 3)]
            e = f'Bir cirantanın diğer cirantalara karşı istemleri, senedi ödediği günden itibaren altı ayda zamanaşımına uğrar: {tarih(od)} + 6 ay = {tarih(son)}.'
        if not is_gunu(son):
            continue
        o = tarih_secenek(son, [x for x in alt if x != son], rng)
        return paket('Kambiyo senetleri', s, o, e, 'TTK md. 749, 778', 'h:bono', ('bono', tur, v))
    return None


def t_genel_kurul(rng, yasak):
    if 'h:gk' in yasak:
        return None
    sirket = rng.choice(SIRKET)
    tur = rng.choice(['olagan', 'ilan', 'ilan', 'iptal'])
    for _ in range(200):
        if tur == 'olagan':
            donem = rng.choice([(12, 31), (6, 30), (3, 31), (9, 30)])
            y = rng.choice([2025, 2026])
            ds = dt.date(y, *donem)
            son = {12: dt.date(y + 1, 3, 31), 6: dt.date(y, 9, 30), 3: dt.date(y, 6, 30), 9: dt.date(y, 12, 31)}[donem[0]]
            ozel = '' if donem == (12, 31) else ' (özel hesap dönemi kullanmaktadır)'
            s = f'{sirket}{ozel} faaliyet dönemi {tarih(ds)} tarihinde sona ermiştir. Türk Ticaret Kanunu\'na göre olağan genel kurul toplantısı en geç hangi tarihe kadar yapılmalıdır?'
            alt = [ay_sonu_ekle(ds, 1), ay_sonu_ekle(ds, 2), ay_sonu_ekle(ds, 4), ay_sonu_ekle(ds, 6), ay_sonu_ekle(ds, 12)]
            e = f'Olağan genel kurul her faaliyet dönemi sonundan itibaren üç ay içinde toplanır: {tarih(ds)} + 3 ay = {tarih(son)}.'
            ref, imza = 'TTK md. 409', ('gk', 'olagan', ds)
        elif tur == 'ilan':
            t = rastgele_gun(rng)
            son = gun_ekle(t, -15)
            if not temiz(son, t):
                continue
            s = (f'{sirket}\'nin genel kurul toplantısı {tarih(t)} tarihinde yapılacaktır. Toplantı çağrısının Türkiye Ticaret Sicili Gazetesinde ve '
                 f'şirketin internet sitesinde ilanı en geç hangi tarihte yapılmalıdır?')
            alt = [gun_ekle(t, -14), gun_ekle(t, -7), gun_ekle(t, -21), gun_ekle(t, -30), gun_ekle(t, -16), gun_ekle(t, -10)]
            e = (f'Çağrı, ilan ve toplantı günleri hariç olmak üzere toplantı tarihinden en az iki hafta önce yapılır. Arada tam 14 gün kalması için ilan en geç '
                 f'{tarih(son)} tarihinde yapılmalıdır ({tarih(gun_ekle(son, 1))}–{tarih(gun_ekle(t, -1))} arası 14 gün).')
            ref, imza = 'TTK md. 414', ('gk', 'ilan', t)
        else:
            k = rastgele_gun(rng)
            son = ay_ekle(k, 3)
            if not is_gunu(son) or not temiz(k, son):
                continue
            s = (f'{sirket}\'nin {tarih(k)} tarihli genel kurul toplantısında alınan bir karara, toplantıda olumsuz oy veren ve muhalefetini tutanağa '
                 f'geçirten pay sahibi {rng.choice(KISI)} iptal davası açmak istemektedir. Dava en geç hangi tarihte açılmalıdır?')
            alt = [ay_ekle(k, 1), ay_ekle(k, 2), ay_ekle(k, 6), yil_ekle(k, 1), gun_ekle(k, 30)]
            e = f'Genel kurul kararlarına karşı iptal davası karar tarihinden itibaren üç ay içinde açılır: {tarih(k)} + 3 ay = {tarih(son)}.'
            ref, imza = 'TTK md. 445', ('gk', 'iptal', k)
        o = tarih_secenek(son, [x for x in alt if x != son], rng)
        return paket('Anonim şirket', s, o, e, ref, 'h:gk', imza)
    return None


def t_yedek(rng, yasak):
    if 'h:yedek' in yasak:
        return None
    for _ in range(100):
        S = rng.choice([1, 2, 2.5, 3, 4, 5, 6, 8, 10]) * 1_000_000
        limit = S * 0.20
        R0 = rng.choice([0, 0.05, 0.1, 0.15, 0.17, 0.18, 0.19]) * S
        N = rng.choice(range(400_000, 6_000_001, 20_000))
        bes = N * 0.05
        kalan = max(0, limit - R0)
        ayr = min(bes, kalan)
        if ayr <= 0 or abs(bes - kalan) < 1 or ayr != round(ayr):
            continue
        sirket = rng.choice(SIRKET)
        s = (f'{sirket}\'nin ödenmiş sermayesi {tl(S)}, mevcut genel kanuni yedek akçesi {tl(R0)}\'dir. Şirketin vergi sonrası dönem net kârı {tl(N)} olup '
             f'geçmiş yıl zararı yoktur. Türk Ticaret Kanunu\'na göre bu dönem kârından ayrılması zorunlu genel kanuni yedek akçe (I. tertip) tutarı kaçtır?')
        cel = [tl(bes), tl(kalan), tl(N * 0.10), tl(S * 0.05), tl(limit), tl(N * 0.20), tl(bes / 2)]
        o = secenek(tl(ayr), cel, rng)
        e = (f'Yıllık kârın %5\'i, ödenmiş sermayenin %20\'sine ulaşıncaya kadar ayrılır. %5 × {tl(N)} = {tl(bes)}; sınır %20 × {tl(S)} = {tl(limit)}, '
             f'eksik kalan {tl(limit)} − {tl(R0)} = {tl(kalan)}. Ayrılacak tutar küçük olan: {tl(ayr)}.')
        return paket('Anonim şirket', s, o, e, 'TTK md. 519', 'h:yedek', ('yedek', S, R0, N))
    return None


def t_kayip(rng, yasak):
    if 'h:kayip' in yasak:
        return None
    S = rng.choice([2, 3, 4, 5, 6, 8, 10]) * 1_000_000
    R = rng.choice([0.05, 0.1, 0.2]) * S
    T = S + R
    hedef = rng.choice(['alt', 'yari', 'yari', 'ucte', 'ucte'])
    oran = {'alt': rng.choice([0.2, 0.3, 0.4, 0.45]), 'yari': rng.choice([0.52, 0.55, 0.58, 0.6, 0.62]), 'ucte': rng.choice([0.7, 0.75, 0.8, 0.85, 0.9])}[hedef]
    Z = round(T * oran / 100_000) * 100_000
    oz = T - Z
    sirket = rng.choice(SIRKET)
    secs = {
        'alt': 'TTK md. 376 kapsamında sermaye kaybına bağlı özel bir yükümlülük doğmaz.',
        'yari': 'Yönetim kurulu genel kurulu hemen toplantıya çağırır ve uygun gördüğü iyileştirici önlemleri sunar.',
        'ucte': 'Derhâl toplantıya çağrılan genel kurul sermayenin üçte biriyle yetinme veya sermayenin tamamlanması kararı almazsa şirket kendiliğinden sona erer.',
    }
    sahte = ['Şirket, genel kurul kararına gerek olmaksızın kendiliğinden sona erer.',
             'Yönetim kurulu, şirketin iflasını istemek üzere derhâl asliye ticaret mahkemesine başvurur.',
             'Sermaye kaybı yalnızca bağımsız denetçinin raporunda belirtilir; başka bir işlem gerekmez.']
    dogru = secs[hedef]
    o = [dogru] + [secs[k] for k in secs if k != hedef] + rng.sample(sahte, 2)
    o = [o[0]] + rng.sample(o[1:], 4)
    s = (f'{sirket}\'nin son yıllık bilançosunda sermaye {tl(S)}, kanuni yedek akçeler {tl(R)} ve birikmiş zarar {tl(Z)}\'dir (başka özkaynak kalemi yoktur). '
         f'Türk Ticaret Kanunu\'nun 376. maddesine göre bu durumda yapılması gereken aşağıdakilerden hangisidir?')
    e = (f'Sermaye + kanuni yedek akçeler = {tl(T)}; zarar {tl(Z)} (oran {yuzde(Z / T * 100)}). Yarısı = {tl(T / 2)}, üçte ikisi = {tl(T * 2 / 3)}. '
         + {'alt': 'Zarar toplamın yarısına ulaşmadığından 376. madde kapsamında bir yükümlülük doğmaz.',
            'yari': 'Zarar yarıyı aştı ama üçte ikiye ulaşmadı: yönetim kurulu genel kurulu hemen toplantıya çağırıp iyileştirici önlemleri sunar.',
            'ucte': 'Zarar üçte ikiyi aştı: genel kurul sermayenin üçte biriyle yetinme veya sermayeyi tamamlama kararı almazsa şirket kendiliğinden sona erer.'}[hedef]
         + f' Özkaynak {tl(oz)} pozitif olduğundan borca batıklık söz konusu değildir.')
    return paket('Anonim şirket', s, o, e, 'TTK md. 376', 'h:kayip', ('kayip', S, R, Z))


def t_sermaye(rng, yasak):
    if 'h:serm' in yasak:
        return None
    tur = rng.choice(['as', 'as', 'ltd'])
    S = rng.choice([1, 1.2, 1.5, 2, 2.4, 3, 4, 5, 6]) * 1_000_000
    if tur == 'as':
        P = rng.choice([0, 0, 0.1, 0.2]) * S
        dogru = S * 0.25 + P
        prim = f' Paylar itibari değerin üzerinde çıkarılmış olup toplam çıkarma primi {tl(P)}\'dir.' if P else ''
        s = (f'Kuruluş aşamasındaki {rng.choice(SIRKET)}\'nin {tl(S)} tutarındaki sermayesinin tamamı nakden taahhüt edilmiştir.{prim} Türk Ticaret Kanunu\'na göre '
             f'şirketin tescilinden önce en az ne kadar ödeme yapılmış olmalıdır?')
        cel = [tl(S * 0.25), tl(S), tl(S * 0.5), tl((S + P) * 0.25), tl(S * 0.20), tl(S * 0.10), tl(S * 0.25 + P / 4)]
        e = (f'Nakden taahhüt edilen payların itibari değerinin en az %25\'i tescilden önce, kalanı tescili izleyen 24 ay içinde ödenir; çıkarma priminin tamamı '
             f'tescilden önce ödenir. %25 × {tl(S)}{" + " + tl(P) if P else ""} = {tl(dogru)}.')
        o = secenek(tl(dogru), cel, rng)
        ref = 'TTK md. 344'
    else:
        dogru = 'Tescilden önce ödeme zorunluluğu yoktur; bedeller tescili izleyen yirmi dört ay içinde ödenebilir.'
        cel = [f'Taahhüt edilen sermayenin %25\'i olan {tl(S * 0.25)} tescilden önce ödenmelidir.',
               f'Sermayenin tamamı olan {tl(S)} tescilden önce ödenmelidir.',
               f'Sermayenin yarısı olan {tl(S / 2)} tescilden önce, kalanı bir yıl içinde ödenmelidir.',
               'Bedellerin tamamı tescili izleyen üç ay içinde ödenmelidir.',
               f'Sermayenin %10\'u olan {tl(S * 0.10)} tescilden önce ödenmelidir.']
        s = (f'{tl(S)} nakdi sermaye ile kurulacak bir limited şirkette ortakların sermaye taahhüdünün ödenmesiyle ilgili olarak aşağıdakilerden hangisi doğrudur?')
        e = ('7099 sayılı Kanun\'la yapılan değişiklikten sonra limited şirkette nakdi sermaye paylarının bir kısmının tescilden önce ödenmesi zorunluluğu kaldırılmıştır; '
             'bedeller tescili izleyen yirmi dört ay içinde ödenir. %25 kuralı anonim şirketler için geçerlidir.')
        o = secenek(dogru, cel, rng)
        ref = 'TTK md. 585'
    return paket('Limited şirket ve kooperatif' if tur == 'ltd' else 'Anonim şirket', s, o, e, ref, 'h:serm', ('serm', tur, S, s[-40:]))


def t_ticari_sure(rng, yasak):
    if 'h:tsure' in yasak:
        return None
    a, b = rng.sample(SIRKET, 2)
    for _ in range(200):
        d = rastgele_gun(rng)
        tur = rng.choice(['acik', 'gizli', 'fatura'])
        n = {'acik': 2, 'gizli': 8, 'fatura': 8}[tur]
        son = gun_ekle(d, n)
        if not is_gunu(son) or not temiz(d, son):
            continue
        if tur == 'acik':
            s = (f'Tacir {a}, ticari işletmesi için tacir {b}\'den satın aldığı makineleri {tarih(d)} tarihinde teslim almıştır. Teslim sırasında makinelerden '
                 f'birinin kasasının kırık olduğu açıkça görülmektedir. {a}\'nin ayıbı satıcıya en geç hangi tarihte ihbar etmesi gerekir?')
            e = f'Ticari satışta ayıp teslim sırasında açıkça belli ise alıcı iki gün içinde ihbar etmelidir: {tarih(d)} + 2 gün = {tarih(son)}.'
        elif tur == 'gizli':
            s = (f'Tacir {a}, ticari işletmesi için tacir {b}\'den aldığı kumaş toplarını {tarih(d)} tarihinde teslim almıştır. Teslim sırasında açıkça belli olmayan '
                 f'ancak olağan bir incelemeyle anlaşılabilecek bir dokuma hatası vardır. {a} malı en geç hangi tarihe kadar inceleyip ayıbı ihbar etmelidir?')
            e = f'Ayıp açıkça belli değilse alıcı malı teslim aldıktan sonra sekiz gün içinde inceler ve ayıbı bu süre içinde ihbar eder: {tarih(son)}.'
        else:
            s = (f'{a}, {b}\'den aldığı hizmete ilişkin faturayı {tarih(d)} tarihinde almış ve içeriğine itiraz etmek istemektedir. Türk Ticaret Kanunu\'na göre '
                 f'itirazın en geç hangi tarihte yapılması gerekir?')
            e = f'Faturayı alan, aldığı tarihten itibaren sekiz gün içinde itiraz etmezse içeriği kabul etmiş sayılır. Son gün: {tarih(son)}.'
        alt = [gun_ekle(d, x) for x in (2, 3, 7, 8, 10, 15, 30) if x != n]
        o = tarih_secenek(son, alt, rng)
        return paket('Ticari işler ve faiz', s, o, e, 'TTK md. 21, 23', 'h:tsure', ('tsure', tur, d))
    return None


def t_azlik(rng, yasak):
    if 'h:azlik' in yasak:
        return None
    S = rng.choice([12, 24, 36, 48, 60, 120]) * 1_000_000
    tur = rng.choice(['cagri', 'cagri_acik', 'nisap', 'esas', 'esas2'])
    sirket = rng.choice(SIRKET)
    if tur in ('cagri', 'cagri_acik'):
        acik = tur == 'cagri_acik'
        dogru = S / (20 if acik else 10)
        s = (f'{"Payları borsada işlem gören, halka açık" if acik else "Halka açık olmayan"} {sirket}\'nin sermayesi {tl(S)}\'dir. Esas sözleşmede farklı bir hüküm '
             f'yoksa, yönetim kurulundan genel kurulu toplantıya çağırmasını isteyebilmek için pay sahiplerinin en az hangi tutarda paya sahip olması gerekir?')
        cel = [tl(S / 10), tl(S / 20), tl(S / 4), tl(S / 2), tl(S / 3), tl(S / 5)]
        e = f'Sermayenin en az onda birini, halka açık şirketlerde yirmide birini oluşturan pay sahipleri çağrı isteminde bulunabilir: {tl(dogru)}.'
        ref = 'TTK md. 411'
    elif tur == 'nisap':
        dogru = S / 4
        s = (f'{sirket}\'nin sermayesi {tl(S)}\'dir. Esas sözleşmede daha ağır bir nisap öngörülmemişse, olağan gündemli genel kurulun ilk toplantıda '
             f'toplanabilmesi için en az hangi tutarda sermayeyi temsil eden payların hazır bulunması gerekir?')
        cel = [tl(S / 2), tl(S / 3), tl(S / 10), tl(S * 3 / 4), tl(S / 5)]
        e = f'Genel kurul sermayenin en az dörtte birini karşılayan payların sahipleri veya temsilcilerinin varlığıyla toplanır: {tl(S)} ÷ 4 = {tl(dogru)}.'
        ref = 'TTK md. 418'
    else:
        ikinci = tur == 'esas2'
        dogru = S / (3 if ikinci else 2)
        s = (f'{sirket}\'nin sermayesi {tl(S)}\'dir. Esas sözleşme değişikliğinin görüşüleceği genel kurulun {"ilk toplantısında nisap sağlanamamış ve ikinci toplantı yapılacaktır" if ikinci else "ilk toplantısı yapılacaktır"}. '
             f'Kanunda özel nisap öngörülmeyen bu değişiklik için {"ikinci" if ikinci else "ilk"} toplantıda en az hangi tutarda sermayenin temsil edilmesi gerekir?')
        cel = [tl(S / 2), tl(S / 3), tl(S / 4), tl(S * 3 / 4), tl(S / 10), tl(S * 2 / 3)]
        e = (f'Esas sözleşmeyi değiştiren kararlar kural olarak sermayenin en az yarısının temsil edildiği genel kurulda alınır; ilk toplantıda bu nisap sağlanamazsa '
             f'ikinci toplantıda en az üçte biri aranır. {"İkinci toplantı: " + tl(S) + " ÷ 3" if ikinci else "İlk toplantı: " + tl(S) + " ÷ 2"} = {tl(dogru)}.')
        ref = 'TTK md. 421'
    o = secenek(tl(dogru), cel, rng)
    return paket('Anonim şirket', s, o, e, ref, 'h:azlik', ('azlik', tur, S))


def t_defter(rng, yasak):
    if 'h:defter' in yasak:
        return None
    y = rng.choice(range(2018, 2027))
    son_yil = y + 10
    s = (f'{rng.choice(SIRKET)}\'nin {y} hesap dönemine ait yevmiye defterine son kayıt {tarih(dt.date(y, 12, 31))} tarihinde yapılmıştır. Türk Ticaret Kanunu\'na göre '
         f'bu defterin saklama süresi hangi tarihte sona erer?')
    alt = [dt.date(y + 5, 12, 31), dt.date(y + 9, 12, 31), dt.date(y + 11, 12, 31), dt.date(y + 10, 1, 1), dt.date(y + 20, 12, 31), dt.date(y + 7, 12, 31)]
    dogru = dt.date(son_yil, 12, 31)
    o = tarih_secenek(dogru, alt, rng)
    e = (f'Ticari defterler on yıl saklanır; süre, deftere son kaydın yapıldığı takvim yılının bitiminden başlar. {y} yılının sonundan itibaren 10 yıl: '
         f'1 Ocak {y + 1} – {tarih(dogru)}.')
    return paket('Ticari defterler', s, o, e, 'TTK md. 82', 'h:defter', ('defter', y))


# ============================================================================= BORÇLAR HUKUKU
def b_zaman(rng, yasak):
    if 'h:zam' in yasak:
        return None
    for _ in range(200):
        tur = rng.choice(['kira', 'satis', 'haksiz', 'haksiz', 'sebepsiz', 'kesilme', 'ayip', 'konak'])
        d = rastgele_gun(rng, (2024, 2025, 2026))
        a, b = rng.sample(KISI, 2)
        if tur == 'kira':
            son = yil_ekle(d, 5)
            s = f'{a}\'nin kiracısı {b}\'den olan ve {tarih(d)} tarihinde muaccel hâle gelen aylık kira bedeli alacağı hangi tarihte zamanaşımına uğrar?'
            alt = [yil_ekle(d, 10), yil_ekle(d, 2), yil_ekle(d, 1), yil_ekle(d, 3), yil_ekle(d, 20)]
            e = f'Kira bedelleri dönemsel edim olarak beş yıllık zamanaşımına tabidir; süre muacceliyetten işler: {tarih(son)}.'
        elif tur == 'konak':
            son = yil_ekle(d, 5)
            s = f'{a} adlı otelin müşterisi {b}\'den olan ve {tarih(d)} tarihinde muaccel olan konaklama bedeli alacağı hangi tarihte zamanaşımına uğrar?'
            alt = [yil_ekle(d, 10), yil_ekle(d, 2), yil_ekle(d, 1), yil_ekle(d, 3), ay_ekle(d, 6)]
            e = f'Otel, motel ve benzeri yerlerde konaklama bedelleri beş yıllık zamanaşımına tabidir: {tarih(son)}.'
        elif tur == 'satis':
            son = yil_ekle(d, 10)
            s = (f'{a}, {b}\'ye ikinci el bir iş makinesini satmış; satış bedelinin ödeme günü {tarih(d)} olarak kararlaştırılmıştır. Taraflar tacir değildir. '
                 f'{a}\'nin satış bedeli alacağı hangi tarihte zamanaşımına uğrar?')
            alt = [yil_ekle(d, 5), yil_ekle(d, 2), yil_ekle(d, 1), yil_ekle(d, 3), yil_ekle(d, 20)]
            e = f'TBK\'da özel bir süre öngörülmeyen satış bedeli alacağı genel zamanaşımı süresi olan on yıla tabidir: {tarih(son)}.'
        elif tur == 'haksiz':
            o_ = gun_ekle(d, rng.randint(40, 3500))
            if o_.day > 28:
                continue
            son = min(yil_ekle(o_, 2), yil_ekle(d, 10))
            s = (f'{a}, {tarih(d)} tarihinde {b}\'nin kusurlu davranışı sonucu zarara uğramış; zararı ve tazminat yükümlüsünü {tarih(o_)} tarihinde öğrenmiştir. '
                 f'Fiil suç oluşturmamaktadır. Tazminat istemi en geç hangi tarihte zamanaşımına uğrar?')
            alt = [yil_ekle(o_, 2), yil_ekle(d, 10), yil_ekle(d, 2), yil_ekle(o_, 5), yil_ekle(o_, 10), yil_ekle(o_, 1), yil_ekle(d, 5)]
            e = (f'Haksız fiilde istem, zararın ve tazminat yükümlüsünün öğrenilmesinden itibaren iki yıl ve her hâlde fiilden itibaren on yılda zamanaşımına uğrar. '
                 f'{tarih(yil_ekle(o_, 2))} ile {tarih(yil_ekle(d, 10))} tarihlerinden önce gelen: {tarih(son)}.')
        elif tur == 'sebepsiz':
            o_ = gun_ekle(d, rng.randint(40, 3500))
            if o_.day > 28:
                continue
            son = min(yil_ekle(o_, 2), yil_ekle(d, 10))
            s = (f'{b}, {tarih(d)} tarihinde {a}\'nin hesabına yanlışlıkla para göndermiş; geri isteme hakkı bulunduğunu {tarih(o_)} tarihinde öğrenmiştir. '
                 f'Sebepsiz zenginleşmeden doğan geri verme istemi en geç hangi tarihte zamanaşımına uğrar?')
            alt = [yil_ekle(o_, 2), yil_ekle(d, 10), yil_ekle(d, 2), yil_ekle(o_, 1), yil_ekle(o_, 10), yil_ekle(o_, 5)]
            e = (f'Sebepsiz zenginleşmede istem, geri isteme hakkının öğrenilmesinden itibaren iki yıl ve her hâlde zenginleşmeden itibaren on yılda zamanaşımına uğrar: '
                 f'{tarih(son)}.')
        elif tur == 'kesilme':
            k = gun_ekle(d, rng.randint(200, 1400))
            if k.day > 28:
                continue
            son = yil_ekle(k, 5)
            s = (f'{a}\'nin {tarih(d)} tarihinde muaccel olan kira bedeli alacağı için kiracı {b}, {tarih(k)} tarihinde kısmi ödeme yaparak borcunu ikrar etmiştir. '
                 f'Kalan kira alacağı hangi tarihte zamanaşımına uğrar?')
            alt = [yil_ekle(d, 5), yil_ekle(k, 10), yil_ekle(d, 10), yil_ekle(k, 2), yil_ekle(k, 1)]
            e = (f'Borçlunun kısmi ödemesi borcun ikrarıdır ve zamanaşımını keser; kesilen zamanaşımı yeniden ve aynı süreyle (kira: beş yıl) işlemeye başlar: '
                 f'{tarih(k)} + 5 yıl = {tarih(son)}.')
        else:
            son = yil_ekle(d, 2)
            s = (f'{a}, {b}\'den satın aldığı buzdolabını {tarih(d)} tarihinde teslim almıştır; satıcı daha uzun süre için sorumluluk üstlenmemiştir ve ağır kusuru '
                 f'yoktur. Satılanın ayıbından doğan dava hakkı hangi tarihte zamanaşımına uğrar?')
            alt = [yil_ekle(d, 5), yil_ekle(d, 1), yil_ekle(d, 10), ay_ekle(d, 6), yil_ekle(d, 3)]
            e = f'Ayıptan doğan davalar, satılanın tesliminden itibaren iki yılda zamanaşımına uğrar: {tarih(son)}.'
        if not is_gunu(son):
            continue
        o = tarih_secenek(son, [x for x in alt if x != son], rng)
        if not o:
            continue
        ref = {'ayip': 'TBK md. 231'}.get(tur, 'TBK md. 72, 82, 146-161')
        return paket('Zamanaşımı', s, o, e, ref, 'h:zam', ('zam', tur, d))
    return None


def b_irade(rng, yasak):
    if 'h:irade' in yasak:
        return None
    for _ in range(200):
        tur = rng.choice(['asiri', 'asiri', 'aldatma', 'korkutma', 'yanilma'])
        k = rastgele_gun(rng, (2024, 2025, 2026))
        a, b = rng.sample(KISI, 2)
        o_ = gun_ekle(k, rng.randint(30, 1700))
        if o_.day > 28:
            continue
        if tur == 'asiri':
            son = min(yil_ekle(o_, 1), yil_ekle(k, 5))
            s = (f'{a}, ağır bir ekonomik sıkıntı içindeyken {tarih(k)} tarihinde evini değerinin çok altında bir bedelle {b}\'ye satmıştır. Edimler arasındaki açık '
                 f'oransızlığın kendi zor durumundan yararlanılarak sağlandığını {tarih(o_)} tarihinde fark etmiştir. {a}, sözleşmeyle bağlı olmadığını en geç hangi tarihe kadar bildirebilir?')
            alt = [yil_ekle(o_, 1), yil_ekle(k, 5), yil_ekle(o_, 2), yil_ekle(k, 10), yil_ekle(k, 1), yil_ekle(o_, 5)]
            e = (f'Aşırı yararlanmada zarar gören, durumu öğrendiği andan itibaren bir yıl ve her hâlde sözleşmenin kurulmasından itibaren beş yıl içinde hakkını kullanır. '
                 f'{tarih(yil_ekle(o_, 1))} ile {tarih(yil_ekle(k, 5))} tarihlerinden önce gelen: {tarih(son)}.')
            ref = 'TBK md. 28'
        else:
            if tur == 'korkutma':
                metin = f'{b}\'nin korkutması sonucu {tarih(k)} tarihinde bir sözleşme imzalamıştır; korkutmanın etkisi {tarih(o_)} tarihinde ortadan kalkmıştır'
            elif tur == 'aldatma':
                metin = f'{b}\'nin aldatması sonucu {tarih(k)} tarihinde bir sözleşme yapmış; aldatıldığını {tarih(o_)} tarihinde öğrenmiştir'
            else:
                metin = f'{tarih(k)} tarihinde esaslı bir yanılma ile {b} ile sözleşme yapmış; yanıldığını {tarih(o_)} tarihinde fark etmiştir'
            son = yil_ekle(o_, 1)
            s = (f'{a}, {metin}. {a} sözleşmeyle bağlı olmadığını karşı tarafa en geç hangi tarihte bildirmezse sözleşmeyi onamış sayılır?')
            alt = [yil_ekle(k, 1), yil_ekle(o_, 2), yil_ekle(o_, 5), yil_ekle(k, 5), ay_ekle(o_, 6), yil_ekle(k, 10)]
            e = (f'Yanılma, aldatma veya korkutma hâlinde bir yıllık süre, yanılma ya da aldatmanın öğrenildiği veya korkutmanın etkisinin ortadan kalktığı andan '
                 f'başlar: {tarih(o_)} + 1 yıl = {tarih(son)}.')
            ref = 'TBK md. 39'
        if not is_gunu(son):
            continue
        o = tarih_secenek(son, [x for x in alt if x != son], rng)
        if not o:
            continue
        return paket('İrade bozuklukları ve temsil' if tur != 'asiri' else 'Sözleşmenin kurulması ve şekil', s, o, e, ref, 'h:irade', ('irade', tur, k, o_))
    return None


def b_faiz(rng, yasak):
    if 'h:faiz' in yasak:
        return None
    r = rng.choice([9, 12, 18, 24, 30, 36])
    tur = rng.choice(['akdi', 'akdi', 'temerrut', 'temerrut', 'ticari'])
    a, b = rng.sample(KISI, 2)
    if tur == 'akdi':
        dogru = yuzde(r * 1.5)
        s = (f'Kanuni faiz oranının yıllık %{r} olduğu varsayılmaktadır. Tacir olmayan {a} ile {b} arasında yapılan adi ödünç sözleşmesinde '
             f'Türk Borçlar Kanunu\'na göre kararlaştırılabilecek en yüksek yıllık (akdi) faiz oranı kaçtır?')
        cel = [yuzde(r * 2), yuzde(r), yuzde(r * 1.25), yuzde(r * 3), yuzde(r * 1.75), 'Sınır yoktur; taraflar serbestçe belirler.']
        e = f'Sözleşmeyle kararlaştırılacak yıllık faiz, kanuni faizin yüzde elli fazlasını aşamaz: %{r} × 1,5 = {dogru}. (Temerrüt faizinde sınır yüzde yüz fazlasıdır.)'
    elif tur == 'temerrut':
        dogru = yuzde(r * 2)
        s = (f'Kanuni faiz oranının yıllık %{r} olduğu varsayılmaktadır. Tacir olmayan {a} ile {b} arasındaki sözleşmede borcun gecikmesi hâlinde uygulanacak '
             f'temerrüt faizi oranı kararlaştırılacaktır. Türk Borçlar Kanunu\'na göre kararlaştırılabilecek en yüksek yıllık temerrüt faizi oranı kaçtır?')
        cel = [yuzde(r * 1.5), yuzde(r), yuzde(r * 3), yuzde(r * 1.25), yuzde(r * 2.5), 'Sınır yoktur; taraflar serbestçe belirler.']
        e = f'Sözleşmeyle kararlaştırılacak yıllık temerrüt faizi, kanuni faizin yüzde yüz fazlasını aşamaz: %{r} × 2 = {dogru}. (Akdi faizde sınır yüzde elli fazlasıdır.)'
    else:
        dogru = 'Sınır yoktur; ticari işlerde faiz oranı serbestçe belirlenir.'
        s = (f'Kanuni faiz oranının yıllık %{r} olduğu varsayılmaktadır. Tacir {a} AŞ ile tacir {b} AŞ arasında, her iki tarafın ticari işletmesiyle ilgili bir ödünç '
             f'sözleşmesi yapılacaktır. Sözleşmede kararlaştırılabilecek en yüksek yıllık faiz oranı için aşağıdakilerden hangisi doğrudur?')
        cel = [yuzde(r * 1.5), yuzde(r * 2), yuzde(r), yuzde(r * 3), yuzde(r * 1.25)]
        e = 'Ticari işlerde faiz oranı serbestçe belirlenir; TBK\'daki yüzde elli (akdi) ve yüzde yüz (temerrüt) sınırları bu işlerde uygulanmaz.'
    o = secenek(dogru, cel, rng)
    return paket('İfa, temerrüt ve faiz', s, o, e, 'TBK md. 88, 120; TTK md. 8', 'h:faiz', ('faiz', tur, r))


def b_kira(rng, yasak):
    if 'h:kira' in yasak:
        return None
    K = rng.choice(range(8_000, 60_001, 1_000))
    tur = rng.choice(['artis', 'artis', 'guvence'])
    a, b = rng.sample(KISI, 2)
    if tur == 'artis':
        X = rng.choice([24, 28, 30, 32, 35, 38, 40, 42, 45])
        Y = rng.choice([y for y in [20, 25, 30, 40, 50, 60] if y != X])
        p = min(X, Y)
        yeni = K * (1 + p / 100)
        s = (f'{a} ile kiracı {b} arasındaki konut kira sözleşmesinde yıllık kira bedeli artışının %{Y} olacağı kararlaştırılmıştır. Aylık kira {tl(K)} olup '
             f'sözleşmenin dördüncü kira yılı başlamaktadır. Bir önceki kira yılında TÜFE\'nin on iki aylık ortalamalara göre değişim oranı %{X} olmuştur. '
             f'Yeni kira yılında istenebilecek en yüksek aylık kira bedeli kaçtır?')
        cel = [tl(K * (1 + max(X, Y) / 100)), tl(K * (1 + (X + Y) / 200)), tl(K * 1.25), tl(K * (1 + X / 100) * (1 + Y / 100)), tl(K), tl(K * (1 + 2 * p / 100))]
        e = (f'Konut ve çatılı işyeri kiralarında artış, bir önceki kira yılının TÜFE on iki aylık ortalama değişimini geçemez; sözleşmedeki oran daha düşükse '
             f'o uygulanır. Geçerli oran = en düşük (%{Y}; %{X}) = %{p}. Yeni kira = {tl(K)} × (1 + %{p}) = {tl(yeni)}.')
        o = secenek(tl(yeni), cel, rng)
        imza = ('kira', K, X, Y)
    else:
        dogru = K * 3
        s = (f'Aylık kira bedeli {tl(K)} olan bir konut kira sözleşmesinde kiraya veren {a}, kiracı {b}\'den güvence (depozito) istemektedir. Türk Borçlar Kanunu\'na '
             f'göre sözleşmeyle kararlaştırılabilecek en yüksek güvence tutarı kaçtır?')
        cel = [tl(K), tl(K * 2), tl(K * 6), tl(K * 12), tl(K * 4)]
        e = f'Konut ve çatılı işyeri kiralarında güvence üç aylık kira bedelini aşamaz: 3 × {tl(K)} = {tl(dogru)}.'
        o = secenek(tl(dogru), cel, rng)
        imza = ('kira', 'g', K)
    return paket('Satış ve kira', s, o, e, 'TBK md. 342, 344', 'h:kira', imza)


def b_mutes(rng, yasak):
    if 'h:mut' in yasak:
        return None
    n = rng.choice([3, 4])
    X = rng.choice(range(120_000, 1_200_001, 120_000))
    ad = rng.sample(KISI, n)
    aciz = rng.random() < 0.5
    pay = X / n
    if aciz:
        dogru = X / (n - 1)
        s = (f'{", ".join(ad[:-1])} ve {ad[-1]}, alacaklıya karşı {tl(X)} tutarındaki borçtan müteselsilen sorumludur; aralarında başka bir anlaşma yoktur. Borcun '
             f'tamamını {ad[0]} ödemiştir. Borçlulardan {ad[-1]} ödeme gücünden yoksundur. {ad[0]}, diğer borçlulardan {ad[1]} adlı borçluya en fazla ne kadar rücu edebilir?')
        cel = [tl(pay), tl(X), tl(X / 2), tl(X - pay), tl(pay / 2), tl(X / (n + 1))]
        e = (f'İç ilişkide borçlular kural olarak eşit paylarla sorumludur ({tl(X)} ÷ {n} = {tl(pay)}). Birinden alınamayan pay diğerleri arasında eşit paylaştırılır; '
             f'bu durumda her ödeme gücü olan borçlunun payı {tl(X)} ÷ {n - 1} = {tl(dogru)} olur.')
    else:
        dogru = pay
        s = (f'{", ".join(ad[:-1])} ve {ad[-1]}, alacaklıya karşı {tl(X)} tutarındaki borçtan müteselsilen sorumludur; aralarında başka bir anlaşma yoktur. '
             f'Borcun tamamını {ad[0]} ödemiştir. {ad[0]}, diğer borçlulardan {ad[1]} adlı borçluya en fazla ne kadar rücu edebilir?')
        cel = [tl(X), tl(X / 2), tl(X - pay), tl(X / (n - 1)), tl(pay / 2)]
        e = f'Aksi kararlaştırılmadıkça müteselsil borçlular iç ilişkide eşit paylarla sorumludur: {tl(X)} ÷ {n} = {tl(dogru)}.'
    o = secenek(tl(dogru), cel, rng)
    return paket('Müteselsil borç ve ceza koşulu', s, o, e, 'TBK md. 162-168', 'h:mut', ('mut', n, X, aciz))


def b_kefalet(rng, yasak):
    if 'h:kef' in yasak:
        return None
    a, b, c = rng.sample(KISI, 3)
    tur = rng.choice(['sure', 'sure', 'gecerlilik', 'es'])
    if tur == 'sure':
        for _ in range(100):
            k = rastgele_gun(rng, (2024, 2025, 2026))
            son = yil_ekle(k, 10)
            if is_gunu(son):
                break
        s = (f'Gerçek kişi {a}, {b}\'nin bankaya olan kredi borcu için {tarih(k)} tarihinde yazılı ve azami miktarı gösteren bir kefalet sözleşmesi imzalamıştır. '
             f'Sözleşmede süre belirtilmemiştir. Kefalet, Türk Borçlar Kanunu\'na göre en geç hangi tarihte kendiliğinden ortadan kalkar?')
        alt = [yil_ekle(k, 5), yil_ekle(k, 2), yil_ekle(k, 20), yil_ekle(k, 3), yil_ekle(k, 1)]
        o = tarih_secenek(son, alt, rng)
        e = f'Gerçek kişilerin verdiği her türlü kefalet, sözleşmenin kurulmasından itibaren on yıl geçmesiyle kendiliğinden ortadan kalkar: {tarih(son)}.'
        imza = ('kef', 'sure', k)
    elif tur == 'gecerlilik':
        dogru = 'Kefilin sorumlu olacağı azami miktar belirtilmediğinden kefalet sözleşmesi geçersizdir.'
        s = (f'{a}, {b}\'nin {c}\'ye olan borcu için yazılı bir kefalet sözleşmesi imzalamış; sözleşmede kefalet tarihi yazılmış, ancak sorumlu olacağı azami miktar '
             f'gösterilmemiştir. Bu kefalet sözleşmesi için aşağıdakilerden hangisi doğrudur?')
        cel = ['Sözleşme geçerlidir; kefil borcun tamamından sınırsız sorumludur.',
               'Sözleşme geçerlidir; azami miktar asıl borç tutarının yarısı kabul edilir.',
               'Sözleşme geçerlidir; ancak kefil yalnızca faizlerden sorumlu olur.',
               'Sözleşme, noterde onaylanmış olmadıkça kendiliğinden müteselsil kefalet sayılır.',
               'Sözleşme geçerlidir; azami miktarı alacaklı daha sonra tek taraflı olarak belirler.']
        e = 'Kefalet sözleşmesi yazılı yapılmadıkça ve kefilin sorumlu olacağı azami miktar ile kefalet tarihi belirtilmedikçe geçerli olmaz.'
        o = secenek(dogru, cel, rng)
        imza = ('kef', 'gec', a, b)
    else:
        dogru = 'Eşinin yazılı rızası sözleşmenin kurulmasından önce veya en geç kurulması anında alınmadığından kefalet geçersizdir.'
        s = (f'Evli olan ve hakkında ayrılık kararı bulunmayan {a}, {b}\'nin borcuna kefil olmuştur. Eşinin yazılı rızası, sözleşmenin kurulmasından iki ay sonra '
             f'alınmıştır. Bu kefalet için aşağıdakilerden hangisi doğrudur?')
        cel = ['Sonradan alınan yazılı rıza sözleşmeyi baştan itibaren geçerli kılar.',
               'Eş rızası yalnızca ispat şartıdır; kefalet geçerlidir.',
               'Eşin rızası sözlü olarak da verilebileceğinden kefalet geçerlidir.',
               'Kefalet geçerlidir; ancak kefilin sorumluluğu borcun yarısıyla sınırlanır.',
               'Eş rızası yalnızca müteselsil kefalette arandığından adi kefalet geçerlidir.']
        e = 'Eşlerden biri, ayrılık kararı yoksa ancak diğerinin yazılı rızasıyla kefil olabilir; rıza sözleşmenin kurulmasından önce veya en geç kurulması anında verilmelidir.'
        o = secenek(dogru, cel, rng)
        imza = ('kef', 'es', a)
    return paket('Ödünç, vekâlet ve kefalet', s, o, e, 'TBK md. 583-584, 598', 'h:kef', imza)


def b_ceza(rng, yasak):
    if 'h:ceza' in yasak:
        return None
    a, b = rng.sample(KISI, 2)
    C = rng.choice(range(100_000, 2_000_001, 50_000))
    tur = rng.choice(['tacir', 'adi', 'secim'])
    if tur == 'tacir':
        dogru = 'Tacir olan borçlu, ceza koşulunun fahiş olduğu iddiasıyla indirilmesini isteyemez.'
        s = (f'Tacir {a}, ticari işletmesiyle ilgili bir tedarik sözleşmesinde teslimi geciktirmesi hâlinde {tl(C)} ceza ödemeyi kabul etmiştir. Teslimi geciktiren '
             f'{a}, cezanın fahiş olduğunu ileri sürerek mahkemeden indirilmesini istemektedir. Bu istem için aşağıdakilerden hangisi doğrudur?')
        cel = ['Hâkim aşırı gördüğü cezayı kendiliğinden indirmek zorundadır.', 'Ceza koşulu, kararlaştırılan tutarın yarısına indirilir.',
               'Ceza koşulu tacirler arasında geçersizdir.', 'Borçlu cezayı ödemekle birlikte asıl borcu da ifa etmekten kurtulur.',
               'İndirim istemi ancak alacaklının onayıyla mümkündür.']
        e = 'TTK md. 22: Tacir sıfatını taşıyan borçlu, fahiş olduğu iddiasıyla ceza koşulunun indirilmesini isteyemez (TBK md. 182/3\'teki indirim kuralının istisnası).'
    elif tur == 'adi':
        dogru = 'Hâkim, aşırı gördüğü ceza koşulunu kendiliğinden indirir.'
        s = (f'Tacir olmayan {a} ile {b} arasındaki tadilat sözleşmesinde, işin geç tesliminde {tl(C)} ceza ödeneceği kararlaştırılmıştır. Ceza, gecikmeden doğan zarara '
             f'göre açıkça aşırıdır. Bu ceza koşulu için aşağıdakilerden hangisi doğrudur?')
        cel = ['Hâkim cezayı hiçbir durumda indiremez.', 'Ceza koşulu tümüyle geçersizdir.',
               'Hâkim ancak borçlunun tacir olması hâlinde indirim yapabilir.', 'Borçlu cezayı ödemeden sözleşmeden dönemez.',
               'Ceza koşulu yalnızca noterde yapılmışsa uygulanır.']
        e = 'Hâkim, aşırı gördüğü ceza koşulunu kendiliğinden indirir (TBK md. 182/3). İndirim yasağı yalnızca tacir borçlular için geçerlidir (TTK md. 22).'
    else:
        dogru = 'Alacaklı, aksine bir hüküm yoksa ya borcun ifasını ya da cezanın ödenmesini isteyebilir.'
        s = (f'{a} ile {b} arasındaki sözleşmede, borcun hiç ifa edilmemesi hâlinde {tl(C)} ceza ödeneceği kararlaştırılmıştır; sözleşmede başka bir hüküm yoktur. '
             f'Borç ifa edilmemiştir. Alacaklının hakları bakımından aşağıdakilerden hangisi doğrudur?')
        cel = ['Alacaklı hem borcun ifasını hem de cezayı birlikte isteyebilir.', 'Alacaklı yalnızca cezayı isteyebilir; ifa talep edemez.',
               'Alacaklı yalnızca ifayı isteyebilir; ceza koşulu kendiliğinden düşer.', 'Alacaklı cezanın iki katını isteyebilir.',
               'Ceza istenebilmesi için alacaklının zararını ispat etmesi gerekir.']
        e = 'Bir sözleşmenin hiç veya gereği gibi ifa edilmemesi için ceza kararlaştırılmışsa, aksine hüküm yoksa alacaklı ya ifayı ya da cezayı isteyebilir (seçimlik hak).'
    o = secenek(dogru, cel, rng)
    return paket('Müteselsil borç ve ceza koşulu', s, o, e, 'TBK md. 179-182; TTK md. 22', 'h:ceza', ('ceza', tur, C))


# ============================================================================= İŞ HUKUKU
def _kidem_metni(ay):
    y, m = divmod(ay, 12)
    if y and m:
        return f'{y} yıl {m} ay'
    return f'{y} yıl' if y else f'{m} ay'


def _ihbar_hafta(ay):
    if ay < 6:
        return 2
    if ay < 18:
        return 4
    if ay < 36:
        return 6
    return 8


def i_ihbar(rng, yasak):
    if 'h:ihbar' in yasak:
        return None
    ay = rng.choice([3, 4, 5, 8, 10, 13, 15, 20, 26, 30, 33, 40, 50, 64, 90, 130])
    w = _ihbar_hafta(ay)
    G = rng.choice(range(800, 3_001, 50))
    tur = rng.choice(['sure', 'tazminat', 'tazminat', 'kotuniyet'])
    kisi = rng.choice(KISI)
    if tur == 'sure':
        dogru = f'{w} hafta'
        s = f'Belirsiz süreli iş sözleşmesiyle {_kidem_metni(ay)} çalışmış olan işçi {kisi}\'nin iş sözleşmesini fesheden işverenin uyması gereken bildirim süresi ne kadardır?'
        o = secenek(dogru, ['2 hafta', '4 hafta', '6 hafta', '8 hafta', '10 hafta', '12 hafta'], rng)
        e = f'Bildirim süreleri: 6 aydan az 2 hafta; 6 ay–1,5 yıl 4 hafta; 1,5–3 yıl 6 hafta; 3 yıldan fazla 8 hafta. {_kidem_metni(ay)} kıdem → {dogru}.'
    elif tur == 'tazminat':
        dogru = G * 7 * w
        s = (f'Belirsiz süreli iş sözleşmesiyle {_kidem_metni(ay)} çalışmış olan işçi {kisi}\'nin günlük brüt ücreti {tl(G)}\'dir. İşveren sözleşmeyi bildirim süresine '
             f'uymadan feshetmiştir. Ödenmesi gereken ihbar tazminatı (brüt) kaçtır?')
        cel = [tl(G * 7 * x) for x in (2, 4, 6, 8, 10) if x != w] + [tl(G * 5 * w), tl(G * 30 * w / 4), tl(G * 7 * w * 3)]
        o = secenek(tl(dogru), cel, rng)
        e = f'{_kidem_metni(ay)} kıdem için bildirim süresi {w} hafta = {7 * w} gün. İhbar tazminatı = {7 * w} gün × {tl(G)} = {tl(dogru)}.'
    else:
        dogru = G * 7 * w * 3
        s = (f'İş güvencesi kapsamında olmayan işçi {kisi}, {_kidem_metni(ay)} kıdemlidir ve günlük brüt ücreti {tl(G)}\'dir. Mahkeme, işverenin bildirim süresine uyarak '
             f'yaptığı feshin hakkın kötüye kullanılması niteliğinde olduğuna karar vermiştir. İşçiye ödenecek kötüniyet tazminatı kaçtır?')
        cel = [tl(G * 7 * w), tl(G * 7 * w * 2), tl(G * 7 * w * 4), tl(G * 7 * 8 * 3), tl(G * 30 * 4), tl(G * 7 * w * 3 / 2)]
        o = secenek(tl(dogru), cel, rng)
        e = f'Kötüniyet tazminatı, bildirim süresine ait ücretin üç katıdır: {w} hafta × 7 gün × {tl(G)} × 3 = {tl(dogru)}.'
    return paket('Fesih ve iş güvencesi', s, o, e, 'İş K. md. 17', 'h:ihbar', ('ihbar', tur, ay, G))


def i_kidem(rng, yasak):
    if 'h:kidem' in yasak:
        return None
    W = rng.choice(range(24_000, 120_001, 1_200))
    ay = rng.choice([7, 10, 11, 14, 19, 27, 38, 45, 52, 63, 77, 89, 101, 125, 150])
    kisi = rng.choice(KISI)
    neden = rng.choice(['işveren tarafından ekonomik nedenle (geçerli nedenle) feshedilmiştir', 'işçi tarafından ücretinin ödenmemesi nedeniyle haklı nedenle feshedilmiştir',
                        'işçinin muvazzaf askerlik görevi nedeniyle sona ermiştir', 'işçinin emeklilik (yaşlılık aylığı) için ayrılmasıyla sona ermiştir'])
    s = (f'İşçi {kisi}\'nin aynı işverene bağlı kıdemi {_kidem_metni(ay)}, kıdem tazminatına esas giydirilmiş brüt aylık ücreti {tl(W)}\'dir. İş sözleşmesi {neden}. '
         f'Tavanın aşılmadığı varsayıldığında ödenecek brüt kıdem tazminatı kaçtır?')
    y, m = divmod(ay, 12)
    if ay < 12:
        dogru = 'Kıdem tazminatına hak kazanmaz.'
        cel = [tl(W * ay / 12), tl(W), tl(W / 2), tl(W * ay / 24), tl(W * ay / 12 * 1.5)]
        e = f'Kıdem tazminatı için aynı işverene bağlı en az bir yıl çalışmış olmak gerekir; {ay} aylık kıdemle hak kazanılmaz.'
    else:
        dg = W * y + W * m / 12
        dogru = tl(dg)
        cel = [tl(W * y), tl(W * (y + 1)), tl(W / 2 * y + W / 2 * m / 12), tl(W * y + W * m / 30), tl(dg * 1.5), tl(W * (y + 1) / 2), 'Kıdem tazminatına hak kazanmaz.']
        e = (f'Her tam yıl için 30 günlük (bir aylık) ücret, artan süre için de aynı oranda ödenir: {y} × {tl(W)}'
             + (f' + {m}/12 × {tl(W)}' if m else '') + f' = {dogru}.')
    o = secenek(dogru, cel, rng)
    return paket('Kıdem tazminatı', s, o, e, '1475 s. İş K. md. 14', 'h:kidem', ('kidem', W, ay))


def i_izin(rng, yasak):
    if 'h:izin' in yasak:
        return None
    yas = rng.choice([17, 18, 22, 28, 35, 41, 47, 49, 50, 52, 58])
    kidem = rng.choice([k for k in [0.5, 1, 2, 4, 5, 6, 9, 12, 14, 15, 18, 22] if k <= yas - 15])
    if kidem < 1:
        dogru = 'Henüz yıllık izne hak kazanmamıştır.'
        gun = 0
    else:
        gun = 14 if kidem <= 5 else 20 if kidem < 15 else 26
        if (yas <= 18 or yas >= 50) and gun < 20:
            gun = 20
        dogru = f'{gun} gün'
    kisi = rng.choice(KISI)
    kt = 'altı ay' if kidem == 0.5 else f'{int(kidem)} yıl'
    s = f'{yas} yaşındaki işçi {kisi}\'nin işyerindeki kıdemi (deneme süresi dahil) {kt}dır. İş Kanunu\'na göre bu işçiye verilmesi gereken en az yıllık ücretli izin süresi ne kadardır?'
    cel = ['14 gün', '18 gün', '20 gün', '24 gün', '26 gün', '30 gün', 'Henüz yıllık izne hak kazanmamıştır.']
    o = secenek(dogru, cel, rng)
    e = ('Yıllık izin hakkı için en az bir yıl çalışmış olmak gerekir. Süreler: 1–5 yıl (5 dahil) 14 gün; 5–15 yıl 20 gün; 15 yıl ve üstü 26 gün; '
         '18 yaş ve altı ile 50 yaş ve üstü işçilere en az 20 gün. ' + (f'{yas} yaş, {kt} kıdem → {dogru}.' if gun else f'{kt} kıdemle izne hak kazanılmaz.'))
    return paket('Yıllık ücretli izin', s, o, e, 'İş K. md. 53', 'h:izin', ('izin', yas, kidem))


def i_fazla(rng, yasak):
    if 'h:fazla' in yasak:
        return None
    U = rng.choice([120, 140, 160, 180, 200, 240, 280, 320, 360, 400])
    tur = rng.choice(['ucret', 'ucret', 'serbest'])
    kisi = rng.choice(KISI)
    S = rng.choice([45, 45, 40, 42])
    H = rng.choice([h for h in range(S + 2, 56) if h != 45])
    fs = max(0, min(H, 45) - S)
    fc = max(0, H - 45)
    if tur == 'ucret':
        dogru = fs * U * 1.25 + fc * U * 1.5
        s = (f'İşçi {kisi}\'nin iş sözleşmesinde haftalık çalışma süresi {S} saat, saat ücreti {tl(U)} olarak belirlenmiştir. İşçi onay vererek bir haftada toplam {H} saat '
             f'çalışmıştır. Normal haftalık ücretine ek olarak bu hafta için ödenmesi gereken fazla çalışma/fazla sürelerle çalışma ücreti toplamı kaçtır?')
        cel = [tl((H - S) * U * 1.5), tl((H - S) * U * 1.25), tl(fc * U * 1.5), tl(fs * U * 0.25 + fc * U * 0.5), tl((H - S) * U), tl(fs * U * 1.5 + fc * U * 1.25),
               tl((H - S) * U * 2)]
        e = (f'{S} saati aşan ve 45 saate kadar olan çalışma fazla sürelerle çalışmadır (%25 zamlı), 45 saati aşan kısım fazla çalışmadır (%50 zamlı). '
             f'Fazla sürelerle: {fs} saat × {tl(U)} × 1,25 = {tl(fs * U * 1.25)}; fazla çalışma: {fc} saat × {tl(U)} × 1,5 = {tl(fc * U * 1.5)}. Toplam {tl(dogru)}.')
        o = secenek(tl(dogru), cel, rng)
        imza = ('fazla', 'u', U, S, H)
    else:
        def sz(x):
            sa, dk = int(x), int(round((x - int(x)) * 60))
            return f'{sa} saat {dk} dakika' if dk else f'{sa} saat'
        dg = fs * 1.25 + fc * 1.5
        s = (f'İş sözleşmesinde haftalık çalışma süresi {S} saat olan işçi {kisi}, bir haftada toplam {H} saat çalışmış ve fazla çalışma ücreti yerine serbest zaman '
             f'kullanmayı istemiştir. İşçiye kullandırılması gereken serbest zaman toplamı ne kadardır?')
        cel = [sz((H - S) * 1.5), sz((H - S) * 1.25), sz(H - S), sz(fs * 1.5 + fc * 1.25), sz((H - S) * 2), sz(fc * 1.5)]
        o = secenek(sz(dg), cel, rng)
        e = (f'Fazla çalışılan her saat için 1 saat 30 dakika, fazla sürelerle çalışılan her saat için 1 saat 15 dakika serbest zaman verilir; altı ay içinde kullandırılır. '
             f'{fs} × 1,25 + {fc} × 1,5 = {sz(dg)}.')
        imza = ('fazla', 's', S, H)
    return paket('Çalışma süreleri', s, o, e, 'İş K. md. 41, 63', 'h:fazla', imza)


def i_sure(rng, yasak):
    if 'h:sure' in yasak:
        return None
    tur = rng.choice(['ara', 'ara', 'telafi', 'gunluk'])
    kisi = rng.choice(KISI)
    if tur == 'ara':
        h = rng.choice([3.5, 4, 5, 6, 7, 7.5, 8, 9, 10, 11])
        dogru = '15 dakika' if h <= 4 else '30 dakika' if h <= 7.5 else '1 saat'
        hs = f'{h:g}'.replace('.', ',')
        s = f'İşçi {kisi}\'nin günlük çalışma süresi {hs} saattir. İş Kanunu\'na göre bu işçiye verilmesi gereken en az ara dinlenme süresi ne kadardır?'
        o = secenek(dogru, ['15 dakika', '20 dakika', '30 dakika', '45 dakika', '1 saat', '1,5 saat'], rng)
        e = f'Ara dinlenme: 4 saat veya daha kısa işlerde 15 dakika; 4 saatten fazla ve 7,5 saate kadar (dahil) 30 dakika; 7,5 saatten fazla işlerde 1 saat. {hs} saat → {dogru}.'
        imza = ('sure', 'ara', h)
    elif tur == 'telafi':
        d = rng.choice([7.5, 8, 8.5, 9, 9.5, 10])
        t = min(3, 11 - d)
        f = lambda x: f'{x:g}'.replace('.', ',') + ' saat'
        dogru = f(t)
        ds = f'{d:g}'.replace('.', ',')
        s = (f'Zorunlu bir nedenle işin durması üzerine işveren telafi çalışması yaptıracaktır. İşçi {kisi}\'nin günlük normal çalışma süresi {ds} saattir. '
             f'Bir iş gününde yaptırılabilecek en fazla telafi çalışması ne kadardır?')
        o = secenek(dogru, [f(x) for x in (0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4)], rng)
        e = f'Telafi çalışması günde 3 saati ve günlük en çok çalışma süresini (11 saat) aşamaz: min(3; 11 − {ds}) = {dogru}.'
        imza = ('sure', 'tel', d)
    else:
        g = rng.choice([5, 6])
        dogru = '9 saat' if g == 5 else '7,5 saat'
        s = (f'Haftanın {g} günü çalışılan bir işyerinde iş sözleşmesinde haftalık çalışma süresinin dağılımı kararlaştırılmamıştır. İş Kanunu\'na göre günlük çalışma '
             f'süresi en fazla ne kadar olabilir?')
        o = secenek(dogru, ['7 saat', '7,5 saat', '8 saat', '9 saat', '10 saat', '11 saat'], rng)
        e = f'Aksi kararlaştırılmamışsa haftalık 45 saat, çalışılan günlere eşit bölünür: 45 ÷ {g} = {dogru}.'
        imza = ('sure', 'gun', g)
    return paket('Çalışma süreleri', s, o, e, 'İş K. md. 63, 64, 68', 'h:sure', imza)


def i_toplu(rng, yasak):
    if 'h:toplu' in yasak:
        return None
    N = rng.choice([25, 40, 60, 85, 100, 120, 150, 180, 210, 250, 290, 300, 350, 480, 700])
    if N <= 100:
        dogru = 10
    elif N <= 300:
        dogru = N // 10
    else:
        dogru = 30
    s = (f'{rng.choice(SIRKET)}\'nin işyerinde {N} işçi çalışmaktadır. İşveren ekonomik nedenlerle işçi çıkarmayı planlamaktadır. Otuz günlük süre içinde en az kaç '
         f'işçinin işine son verilmesi toplu işçi çıkarma sayılır?')
    cel = [f'{x} işçi' for x in {10, 20, 30, max(1, N // 10), max(1, N // 5), 15, 50, 25} if x != dogru]
    o = secenek(f'{dogru} işçi', cel, rng)
    e = f'Toplu çıkarma: 20–100 işçide en az 10; 101–300 işçide en az %10; 301 ve üstünde en az 30 işçi. {N} işçi → {dogru} işçi. İşveren durumu en az 30 gün önceden bildirir.'
    return paket('Fesih ve iş güvencesi', s, o, e, 'İş K. md. 29', 'h:toplu', ('toplu', N))


def i_engelli(rng, yasak):
    if 'h:eng' in yasak:
        return None
    N = rng.choice([40, 50, 60, 75, 90, 110, 130, 150, 170, 210, 250, 280, 320, 350, 420, 515])
    x = N * 3 / 100
    if N < 50:
        dogru = 'Engelli çalıştırma yükümlülüğü yoktur.'
    else:
        tam = int(x)
        dogru = f'{tam + (1 if x - tam >= 0.5 - 1e-9 else 0)} engelli işçi'
    s = (f'Özel sektörde faaliyet gösteren bir işverenin aynı ildeki işyerlerinde toplam {N} işçi çalışmaktadır. İş Kanunu\'na göre işverenin çalıştırmakla yükümlü '
         f'olduğu en az engelli işçi sayısı kaçtır?')
    adaylar = {int(x) - 1, int(x), int(x) + 1, int(x) + 2, round(N * 4 / 100), round(N * 2 / 100)}
    cel = [f'{v} engelli işçi' for v in sorted(adaylar) if v >= 1] + ['Engelli çalıştırma yükümlülüğü yoktur.']
    o = secenek(dogru, cel, rng)
    e = (f'Elli veya daha fazla işçi çalıştıran özel sektör işvereni %3 engelli çalıştırır; yarıma kadar kesirler dikkate alınmaz, yarım ve üzeri tama çevrilir. '
         + (f'{N} × %3 = {x:g}'.replace('.', ',') + f' → {dogru}.' if N >= 50 else f'{N} işçi elliden az olduğundan yükümlülük yoktur.'))
    return paket('Özel koruma ve yükümlülükler', s, o, e, 'İş K. md. 30', 'h:eng', ('eng', N))


def i_saglik(rng, yasak):
    if 'h:saglik' in yasak:
        return None
    ay = rng.choice([4, 5, 9, 12, 16, 20, 28, 34, 40, 60, 100])
    w = _ihbar_hafta(ay)
    dogru = f'{w + 6} hafta'
    s = (f'{_kidem_metni(ay)} kıdemli işçi {rng.choice(KISI)}, kendi kusurundan kaynaklanmayan bir hastalık nedeniyle işine devam edememektedir. İşverenin bu nedenle iş '
         f'sözleşmesini haklı nedenle (bildirimsiz) feshedebilmesi için işçinin devamsızlığının hangi süreyi aşması gerekir?')
    cel = [f'{v} hafta' for v in (w, w + 2, w + 4, w + 8, 6, 12, 16) if v != w + 6]
    o = secenek(dogru, cel, rng)
    e = f'Hastalık veya kaza hâlinde işveren, devamsızlık bildirim süresini altı hafta aşınca fesih hakkı kazanır. {_kidem_metni(ay)} → bildirim {w} hafta + 6 hafta = {dogru}.'
    return paket('Haklı nedenle fesih', s, o, e, 'İş K. md. 17, 25', 'h:saglik', ('saglik', ay))


def i_isarama(rng, yasak):
    if 'h:arama' in yasak:
        return None
    ay = rng.choice([4, 9, 14, 20, 30, 40, 70])
    w = _ihbar_hafta(ay)
    g = rng.choice([5, 6])
    U = rng.choice([100, 120, 150, 180, 200])
    tur = rng.choice(['saat', 'ucret'])
    top = w * g * 2
    kisi = rng.choice(KISI)
    if tur == 'saat':
        dogru = f'{top} saat'
        s = (f'Haftada {g} gün çalışan ve {_kidem_metni(ay)} kıdemi bulunan işçi {kisi}\'nin iş sözleşmesi işverence bildirim süresi verilerek feshedilmiştir. '
             f'İşçi iş arama izni saatlerini birleştirerek toplu kullanmak istemektedir. Kanuni en az süreye göre kullanabileceği toplam iş arama izni kaç saattir?')
        cel = [f'{v} saat' for v in (w * 7 * 2, w * g, w * 5 * 2, w * 6 * 2, w * g * 3, (w + 2) * g * 2) if v != top]
        o = secenek(dogru, cel, rng)
        e = f'Bildirim süresi {w} hafta; iş arama izni her iş günü için en az 2 saattir: {w} hafta × {g} iş günü × 2 saat = {dogru}.'
    else:
        dg = top * U * 2
        s = (f'Haftada {g} gün çalışan, {_kidem_metni(ay)} kıdemli işçi {kisi}\'nin saat ücreti {tl(U)}\'dir. İşveren bildirim süresi boyunca işçiye iş arama izni '
             f'kullandırmamış ve işçiyi bu saatlerde de çalıştırmıştır. Normal ücrete ek olarak işçiye ödenmesi gereken tutar kaçtır? (İzin günde 2 saat esas alınacaktır.)')
        cel = [tl(top * U), tl(top * U * 1.5), tl(top * U * 3), tl(w * 7 * 2 * U * 2), tl(top * U * 1.25)]
        o = secenek(tl(dg), cel, rng)
        e = (f'İşveren iş arama izni süresinde işçiyi çalıştırırsa, işçinin bu çalışmadan elde ettiği ücrete ilaveten çalıştırdığı süreye ait ücreti yüzde yüz zamlı öder. '
             f'Süre: {w} hafta × {g} gün × 2 saat = {top} saat; ek ödeme {top} × {tl(U)} × 2 = {tl(dg)}.')
    return paket('Fesih ve iş güvencesi', s, o, e, 'İş K. md. 27', 'h:arama', ('arama', tur, ay, g, U))


def i_iade(rng, yasak):
    if 'h:iade' in yasak:
        return None
    W = rng.choice(range(25_000, 90_001, 1_000))
    tur = rng.choice(['min', 'max', 'toplam', 'basvuru'])
    kisi = rng.choice(KISI)
    if tur == 'basvuru':
        for _ in range(200):
            d = rastgele_gun(rng)
            if not is_gunu(d):
                continue
            son = is_gunu_ekle(d, 10)
            if temiz(d, son):
                break
        s = (f'İşe iade davasını kazanan işçi {kisi}\'ye kesinleşen mahkeme kararı {tarih_g(d)} günü tebliğ edilmiştir. İşçinin işe başlamak için işverene en geç hangi '
             f'tarihte başvurması gerekir?')
        alt = [gun_ekle(d, 10), is_gunu_ekle(d, 6), ay_ekle(d, 1), is_gunu_ekle(d, 15), gun_ekle(d, 15), is_gunu_ekle(d, 5)]
        o = tarih_secenek(son, [x for x in alt if x != son], rng)
        e = f'İşçi kesinleşen kararın tebliğinden itibaren on iş günü içinde işverene başvurur. {tarih(d)} sonrası 10. iş günü: {tarih_g(son)}. İşveren işçiyi bir ay içinde işe başlatır.'
        imza = ('iade', 'b', d)
    else:
        dg = {'min': 4 * W, 'max': 8 * W, 'toplam': 12 * W}[tur]
        soru = {'min': 'mahkemenin belirleyebileceği en düşük işe başlatmama tazminatı',
                'max': 'mahkemenin belirleyebileceği en yüksek işe başlatmama tazminatı',
                'toplam': 'işverenin ödemekle yükümlü olabileceği en yüksek toplam tutar (işe başlatmama tazminatı ile boşta geçen süre ücreti)'}[tur]
        s = (f'Aylık brüt ücreti {tl(W)} olan işçi {kisi}, işe iade davasını kazanmış ve süresinde işverene başvurmuş; işveren işçiyi işe başlatmamıştır. '
             f'Bu durumda {soru} kaçtır?')
        cel = [tl(W * x) for x in (1, 2, 3, 4, 6, 8, 10, 12) if W * x != dg]
        o = secenek(tl(dg), cel, rng)
        e = ('İşe başlatmama tazminatı en az 4, en çok 8 aylık ücret; boşta geçen süre için en çok 4 aylık ücret ve diğer haklar ödenir. '
             + {'min': f'En düşük: 4 × {tl(W)} = {tl(dg)}.', 'max': f'En yüksek: 8 × {tl(W)} = {tl(dg)}.',
                'toplam': f'En yüksek toplam: (8 + 4) × {tl(W)} = {tl(dg)}.'}[tur])
        imza = ('iade', tur, W)
    return paket('Fesih ve iş güvencesi', s, o, e, 'İş K. md. 21', 'h:iade', imza)


def i_ucret(rng, yasak):
    if 'h:ucret' in yasak:
        return None
    W = rng.choice(range(24_000, 96_001, 1_200))
    G = W / 30
    tur = rng.choice(['haciz', 'ceza', 'yarim'])
    kisi = rng.choice(KISI)
    if tur == 'haciz':
        dg = W / 4
        s = f'Aylık ücreti {tl(W)} olan işçi {kisi}\'nin ücretine, nafaka dışındaki bir borç nedeniyle haciz konulmuştur. Ücretin en fazla ne kadarı haczedilebilir?'
        cel = [tl(W / 2), tl(W / 3), tl(W / 5), tl(W / 10), tl(W)]
        e = f'İşçilerin aylık ücretlerinin dörtte birinden fazlası haczedilemez: {tl(W)} ÷ 4 = {tl(dg)}.'
    elif tur == 'ceza':
        dg = 2 * G
        s = (f'Aylık ücreti {tl(W)} olan işçi {kisi}\'ye, iş sözleşmesinde gösterilen bir sebeple ücret kesme cezası verilecektir. Bir ayda kesilebilecek en yüksek '
             f'ceza tutarı kaçtır? (Bir aylık ücret 30 gün esas alınacaktır.)')
        cel = [tl(G), tl(3 * G), tl(5 * G), tl(10 * G), tl(W / 4), tl(7 * G)]
        e = f'Ücret kesme cezası bir ayda iki gündelikten fazla olamaz: gündelik {tl(G)} × 2 = {tl(dg)}.'
    else:
        n = rng.choice([4, 5, 6, 7, 9, 10, 12])
        k = min(n, 7)
        dg = k * G / 2
        s = (f'Sel nedeniyle işyeri {n} gün kapalı kalmış ve aylık ücreti {tl(W)} olan işçi {kisi} çalışamamıştır. Zorlayıcı sebebe dayanan bu bekleme süresi için '
             f'işçiye ödenmesi gereken toplam ücret kaçtır? (Bir aylık ücret 30 gün esas alınacaktır.)')
        cel = [tl(n * G / 2), tl(n * G), tl(k * G), tl(0), tl(3 * G / 2), tl(14 * G / 2)]
        e = f'Zorlayıcı sebeple çalışılamayan bekleme süresinde bir haftaya kadar her gün için yarım ücret ödenir: {k} gün × {tl(G)} ÷ 2 = {tl(dg)}.'
    o = secenek(tl(dg), cel, rng)
    return paket('Ücret', s, o, e, 'İş K. md. 35, 38, 40', 'h:ucret', ('ucret', tur, W))


def i_arabulucu(rng, yasak):
    if 'h:arab' in yasak:
        return None
    for _ in range(300):
        d = rastgele_gun(rng)
        tur = rng.choice(['arab', 'dava'])
        son = ay_ekle(d, 1) if tur == 'arab' else gun_ekle(d, 14)
        if not is_gunu(son) or not temiz(d, son, adli_kontrol=True):
            continue
        kisi = rng.choice(KISI)
        if tur == 'arab':
            s = (f'İş güvencesi kapsamındaki işçi {kisi}\'ye, iş sözleşmesinin geçerli neden gösterilmeden feshedildiğine ilişkin bildirim {tarih(d)} tarihinde '
                 f'tebliğ edilmiştir. İşe iade talebiyle arabulucuya en geç hangi tarihte başvurulmalıdır?')
            alt = [gun_ekle(d, 14), gun_ekle(d, 30), ay_ekle(d, 2), gun_ekle(d, 10), is_gunu_ekle(d, 6)]
            e = f'İşe iade talebiyle arabulucuya başvuru, fesih bildiriminin tebliğinden itibaren bir ay içinde yapılır: {tarih(son)}.'
        else:
            s = (f'İşçi {kisi}\'nin işe iade talebiyle yürütülen arabuluculuk görüşmeleri anlaşmazlıkla sonuçlanmış ve son tutanak {tarih(d)} tarihinde düzenlenmiştir. '
                 f'İş mahkemesinde dava en geç hangi tarihte açılmalıdır?')
            alt = [gun_ekle(d, 7), ay_ekle(d, 1), gun_ekle(d, 10), gun_ekle(d, 30), ay_ekle(d, 2)]
            e = f'Arabuluculukta anlaşma sağlanamazsa son tutanağın düzenlendiği tarihten itibaren iki hafta içinde dava açılır: {tarih(d)} + 14 gün = {tarih(son)}.'
        o = tarih_secenek(son, [x for x in alt if x != son], rng)
        if not o:
            continue
        return paket('Fesih ve iş güvencesi', s, o, e, 'İş K. md. 20', 'h:arab', ('arab', tur, d))
    return None


# ============================================================================= SOSYAL GÜVENLİK
def s_gig(rng, yasak):
    if 'h:gig' in yasak:
        return None
    G = rng.choice(range(1_200, 4_801, 300))
    neden = rng.choice(['hastalik', 'hastalik', 'kaza', 'prim'])
    tedavi = rng.choice(['ayakta', 'yatarak'])
    n = rng.choice([5, 6, 8, 10, 12, 15, 20])
    kisi = rng.choice(KISI)
    oran = 2 / 3 if tedavi == 'ayakta' else 0.5
    ot = '2/3' if tedavi == 'ayakta' else '1/2'
    if neden == 'prim':
        dogru = 'Geçici iş göremezlik ödeneği verilmez.'
        p = rng.choice([45, 60, 75, 85])
        s = (f'4/1-(a) kapsamındaki sigortalı {kisi}, hastalık nedeniyle {n} gün {tedavi} tedavi görmüş ve istirahat raporu almıştır. Raporun başladığı tarihten önceki '
             f'bir yıl içinde {p} gün kısa vadeli sigorta primi bildirilmiştir; günlük kazancı {tl(G)}\'dir. Sigortalıya ödenecek geçici iş göremezlik ödeneği kaçtır?')
        cel = [tl((n - 2) * G * oran), tl(n * G * oran), tl((n - 2) * G), tl(n * G * 0.5), tl((n - 2) * G * 0.5)]
        e = 'Hastalık hâlinde ödenek için iş göremezlikten önceki bir yıl içinde en az 90 gün kısa vadeli sigorta primi bildirilmiş olmalıdır; şart sağlanmadığından ödenek verilmez.'
        o = secenek(dogru, cel, rng)
    else:
        gun = n if neden == 'kaza' else n - 2
        dg = gun * G * oran
        neden_m = 'iş kazası' if neden == 'kaza' else 'hastalık'
        s = (f'4/1-(a) kapsamındaki sigortalı {kisi}, {neden_m} nedeniyle {n} gün {tedavi} tedavi görmüş ve bu süre için istirahat raporu almıştır. Günlük kazancı {tl(G)}\'dir'
             + ('; hastalık için gerekli 90 günlük prim şartı sağlanmıştır.' if neden == 'hastalik' else '.') + ' Ödenecek geçici iş göremezlik ödeneği kaçtır?')
        diger = 0.5 if tedavi == 'ayakta' else 2 / 3
        cel = [tl(n * G * oran), tl((n - 2) * G * oran), tl(gun * G * diger), tl(gun * G), tl(n * G), tl((n - 3) * G * oran)]
        e = (f'Ödenek yatarak tedavide günlük kazancın yarısı, ayakta tedavide üçte ikisidir. '
             + ('İş kazasında iş göremezliğin her günü için ödenir' if neden == 'kaza' else 'Hastalıkta iş göremezliğin üçüncü gününden itibaren ödenir')
             + f': {gun} gün × {tl(G)} × {ot} = {tl(dg)}.')
        o = secenek(tl(dg), cel, rng)
    return paket('Kısa vadeli sigorta hakları', s, o, e, '5510 s. K. md. 18', 'h:gig', ('gig', neden, tedavi, n, G))


def s_surekli(rng, yasak):
    if 'h:sig' in yasak:
        return None
    A = rng.choice(range(30_000, 120_001, 1_000))
    K = rng.choice([8, 12, 15, 20, 25, 30, 35, 40, 45, 55, 60, 70, 100])
    kisi = rng.choice(KISI)
    s = (f'Sigortalı {kisi}, geçirdiği iş kazası sonucu meslekte kazanma gücünün {yuzde_ini(K)} kaybetmiştir. Gelire esas aylık kazancı {tl(A)}\'dir. Sigortalıya bağlanacak '
         f'aylık sürekli iş göremezlik geliri kaçtır? (Başkasının bakımına muhtaç değildir.)')
    tam = A * 0.70
    if K < 10:
        dogru = 'Sürekli iş göremezlik geliri bağlanmaz.'
        cel = [tl(tam * K / 100), tl(A * K / 100), tl(tam), tl(A * 0.5 * K / 100)]
        e = 'Sürekli iş göremezlik geliri için meslekte kazanma gücünün en az %10 azalmış olması gerekir; %' + str(K) + ' kayıpla gelir bağlanmaz.'
    else:
        dogru = tl(tam * K / 100)
        cel = [tl(A * K / 100), tl(tam), tl(A * 0.5 * K / 100), tl(A * 0.6 * K / 100), tl(tam * (100 - K) / 100), 'Sürekli iş göremezlik geliri bağlanmaz.']
        e = f'Tam iş göremezlikte gelir aylık kazancın %70\'idir: {tl(A)} × %70 = {tl(tam)}. Kısmi iş göremezlikte bu tutar kayıp oranıyla çarpılır: {tl(tam)} × %{K} = {dogru}.'
    o = secenek(dogru, cel, rng)
    return paket('İş kazası ve meslek hastalığı', s, o, e, '5510 s. K. md. 19', 'h:sig', ('sig', A, K))


def s_bildirim(rng, yasak):
    if 'h:bild' in yasak:
        return None
    tur = rng.choice(['eslestir', 'eslestir', 'ayrilis', 'kaza'])
    kurallar = {
        'giris': ('işyerinde 4/1-(a) kapsamında çalışacak yeni bir sigortalının işe giriş bildirimi', 'Sigortalı çalışmaya başlamadan önce'),
        'insaat': ('inşaat işyerinde başlangıçtan önce bildirilemeyen sigortalının işe giriş bildirimi', 'En geç sigortalının çalışmaya başladığı gün'),
        'ilk': ('ilk defa işyeri bildirgesi verecek işyerinde çalışmaya başlayan sigortalının bildirimi', 'Sigortalı çalıştırmaya başlanılan tarihten itibaren bir ay içinde'),
        'ayrilis': ('işten ayrılan 4/1-(a) sigortalısının işten ayrılış bildirimi', 'Ayrılış tarihini izleyen on gün içinde'),
        'kaza': ('işyerinde meydana gelen iş kazasının işverence bildirimi', 'Olaydan sonraki üç iş günü içinde'),
    }
    if tur == 'eslestir':
        k = rng.choice(list(kurallar))
        konu_m, dogru = kurallar[k]
        s = f'5510 sayılı Kanun\'a göre {konu_m} için öngörülen süre aşağıdakilerden hangisidir?'
        cel = [v for kk, (_, v) in kurallar.items() if kk != k] + ['Olayı izleyen ayın sonuna kadar', 'Altı ay içinde']
        o = secenek(dogru, cel, rng)
        e = ('Bildirim süreleri: işe giriş sigortalılık başlangıcından önce; inşaat, balıkçılık ve tarımda en geç çalışmaya başlanan gün; ilk işyeri bildirgesinde '
             'bir ay içinde; işten ayrılış on gün içinde; iş kazası olaydan sonraki üç iş günü içinde.')
        return paket('Bildirimler', s, o, e, '5510 s. K. md. 8, 9, 13', 'h:bild', ('bild', 'e', k))
    for _ in range(300):
        d = rastgele_gun(rng)
        if not is_gunu(d):
            continue
        son = gun_ekle(d, 10) if tur == 'ayrilis' else is_gunu_ekle(d, 3)
        if not is_gunu(son) or not temiz(d, son):
            continue
        kisi = rng.choice(KISI)
        if tur == 'ayrilis':
            s = f'Sigortalı {kisi}\'nin iş sözleşmesi {tarih_g(d)} günü sona ermiştir. İşverenin sigortalı işten ayrılış bildirgesini Kuruma en geç hangi tarihte vermesi gerekir?'
            alt = [is_gunu_ekle(d, 3), gun_ekle(d, 15), ay_ekle(d, 1), gun_ekle(d, 7), is_gunu_ekle(d, 10)]
            e = f'İşten ayrılış, hizmet akdinin sona erdiği tarihi izleyen on gün içinde bildirilir: {tarih(d)} + 10 gün = {tarih_g(son)}.'
        else:
            s = f'{tarih_g(d)} günü işyerinde bir iş kazası meydana gelmiştir. İşveren kazayı Sosyal Güvenlik Kurumuna en geç hangi tarihte bildirmelidir?'
            alt = [gun_ekle(d, 3), gun_ekle(d, 10), ay_ekle(d, 1), is_gunu_ekle(d, 2), is_gunu_ekle(d, 5)]
            e = f'İş kazası işverence olaydan sonraki üç iş günü içinde bildirilir. {tarih(d)} sonrası 3. iş günü: {tarih_g(son)}.'
        alt = [x for x in alt if x != son]
        o = tarih_secenek(son, alt, rng)
        if not o:
            continue
        return paket('Bildirimler' if tur == 'ayrilis' else 'İş kazası ve meslek hastalığı', s, o, e, '5510 s. K. md. 9, 13', 'h:bild', ('bild', tur, d))
    return None


def s_aylik(rng, yasak):
    if 'h:aylik' in yasak:
        return None
    tur = rng.choice(['malul', 'malul', 'olum', 'olum'])
    kisi = rng.choice(KISI)
    if tur == 'malul':
        sen = rng.choice(['ok', 'ok_bakim', 'oran', 'gun', 'yil'])
        oran = rng.choice([45, 50, 55]) if sen == 'oran' else rng.choice([62, 65, 70, 80, 90])
        yil = rng.choice([5, 6, 8, 9]) if sen in ('yil', 'ok_bakim') else rng.choice([11, 14, 18, 22])
        gun = rng.choice([1200, 1500, 1750]) if sen == 'gun' else rng.choice([1850, 2400, 3200, 4100])
        bakim = sen == 'ok_bakim'
        dogru = {'ok': 'Malullük aylığı bağlanır.', 'ok_bakim': 'Malullük aylığı bağlanır.',
                 'oran': 'Bağlanmaz; çalışma gücü kaybı %60\'ın altında olduğundan malul sayılmaz.',
                 'gun': 'Bağlanmaz; 1800 günlük prim şartı sağlanmamıştır.',
                 'yil': 'Bağlanmaz; on yıllık sigortalılık süresi şartı sağlanmamıştır.'}[sen]
        s = (f'Sigortalı {kisi}\'nin çalışma gücünü %{oran} oranında kaybettiği Kurum Sağlık Kurulunca tespit edilmiştir. {yil} yıldır sigortalıdır ve {gun} gün malullük, '
             f'yaşlılık ve ölüm sigortası primi bildirilmiştir.' + (' Başkasının sürekli bakımına muhtaç derecede maluldür.' if bakim else '') +
             ' Sigortalıya malullük aylığı bağlanıp bağlanamayacağı konusunda aşağıdakilerden hangisi doğrudur?')
        cel = ['Malullük aylığı bağlanır.', 'Bağlanmaz; çalışma gücü kaybı %60\'ın altında olduğundan malul sayılmaz.', 'Bağlanmaz; 1800 günlük prim şartı sağlanmamıştır.',
               'Bağlanmaz; on yıllık sigortalılık süresi şartı sağlanmamıştır.', 'Malullük aylığı yerine yaşlılık aylığı bağlanır.',
               'Malullük aylığı ancak sigortalı 65 yaşını doldurduğunda bağlanır.']
        e = ('Malul sayılmak için çalışma gücünün en az %60\'ı kaybedilmiş olmalı; aylık için en az 10 yıllık sigortalılık ve 1800 gün prim gerekir. Başkasının sürekli '
             'bakımına muhtaç malullerde sigortalılık süresi aranmaz, 1800 gün yeterlidir. ' + f'Sonuç: {dogru}')
        imza = ('aylik', 'm', oran, yil, gun, bakim)
    else:
        sen = rng.choice(['A', 'B', 'C', 'D'])
        statu = '4/1-(b)' if sen == 'C' else ('4/1-(a)' if sen in ('B', 'D') else rng.choice(['4/1-(a)', '4/1-(b)']))
        if sen == 'A':
            yil, gun = rng.choice([3, 6, 9, 12]), rng.choice([1850, 2300, 3100])
        elif sen in ('B', 'C'):
            yil, gun = rng.choice([5, 6, 7, 9]), rng.choice([950, 1100, 1500, 1750])
        else:
            yil, gun = rng.choice([(3, 1100), (4, 1400), (6, 700), (7, 850), (2, 600)])
        dogru = {'A': 'Hak sahiplerine ölüm aylığı bağlanır.', 'B': 'Hak sahiplerine ölüm aylığı bağlanır.',
                 'C': 'Bağlanmaz; beş yıl ve 900 gün yolu yalnızca 4/1-(a) sigortalıları içindir, 1800 gün şartı sağlanmamıştır.',
                 'D': 'Bağlanmaz; 1800 gün veya beş yıllık sigortalılıkla birlikte 900 gün şartı sağlanmamıştır.'}[sen]
        s = (f'{statu} kapsamındaki sigortalı {kisi}, iş kazası dışındaki bir nedenle ölmüştür. Borçlanma süreleri hariç {yil} yıldır sigortalıdır ve {gun} gün malullük, '
             f'yaşlılık ve ölüm sigortası primi bildirilmiştir. Hak sahiplerine ölüm aylığı bağlanması konusunda aşağıdakilerden hangisi doğrudur?')
        cel = ['Hak sahiplerine ölüm aylığı bağlanır.', 'Bağlanmaz; beş yıl ve 900 gün yolu yalnızca 4/1-(a) sigortalıları içindir, 1800 gün şartı sağlanmamıştır.',
               'Bağlanmaz; 1800 gün veya beş yıllık sigortalılıkla birlikte 900 gün şartı sağlanmamıştır.', 'Bağlanmaz; on yıllık sigortalılık şartı aranır.',
               'Hak sahiplerine yalnızca evlenme ödeneği verilir.']
        e = ('Ölüm aylığı için en az 1800 gün prim veya (yalnızca 4/1-(a) sigortalıları için) borçlanma hariç en az beş yıllık sigortalılık ile 900 gün prim gerekir. '
             + f'Sonuç: {dogru}')
        imza = ('aylik', 'o', statu, yil, gun)
    o = secenek(dogru, cel, rng)
    return paket('Uzun vadeli sigorta hakları', s, o, e, '5510 s. K. md. 25-26, 32', 'h:aylik', imza)


def s_statu(rng, yasak):
    if 'h:statu' in yasak:
        return None
    kisiler = [
        ('şirkette müdür olarak çalışmayan limited şirket ortağının', '4/1-(b) kapsamında sigortalıdır.'),
        ('anonim şirketin yönetim kurulu üyesi olan ortağının', '4/1-(b) kapsamında sigortalıdır.'),
        ('köy muhtarının', '4/1-(b) kapsamında sigortalıdır.'),
        ('serbest meslek kazancı nedeniyle gelir vergisi mükellefi olan mali müşavirin', '4/1-(b) kapsamında sigortalıdır.'),
        ('belediyede kadrolu olarak çalışan memurun', '4/1-(c) kapsamında sigortalıdır.'),
        ('anonim şirkette hizmet akdiyle çalışan ve pay sahibi olmayan genel müdürün', '4/1-(a) kapsamında sigortalıdır.'),
        ('bir fabrikada belirsiz süreli iş sözleşmesiyle çalışan işçinin', '4/1-(a) kapsamında sigortalıdır.'),
        ('işverenin işyerinde ücretsiz çalışan eşinin', 'Sigortalı sayılmaz.'),
        ('askerlik hizmetini er olarak yapmakta olan kişinin', 'Sigortalı sayılmaz.'),
        ('işletmede mesleki eğitim gören çırağın', 'Hakkında iş kazası ve meslek hastalığı ile hastalık sigortası uygulanır.'),
    ]
    tanim, dogru = rng.choice(kisiler)
    s = f'5510 sayılı Kanun\'a göre {tanim} sigortalılık durumu aşağıdakilerden hangisidir?'
    cel = ['4/1-(a) kapsamında sigortalıdır.', '4/1-(b) kapsamında sigortalıdır.', '4/1-(c) kapsamında sigortalıdır.', 'Sigortalı sayılmaz.',
           'Hakkında iş kazası ve meslek hastalığı ile hastalık sigortası uygulanır.', 'İsteğe bağlı sigortalı olmak zorundadır.']
    if 'çırağın' in tanim:
        cel.remove('4/1-(a) kapsamında sigortalıdır.')  # çıraklar bu kollar bakımından 4/1-(a) sayılır; belirsizlik yaratmasın
    o = secenek(dogru, cel, rng)
    e = ('4/1-(a): hizmet akdiyle çalışanlar; 4/1-(b): kendi adına bağımsız çalışanlar (ticari kazanç/serbest meslek mükellefleri, esnaf, limited şirket ortakları, '
         'AŞ yönetim kurulu üyesi ortaklar, muhtarlar); 4/1-(c): kamu idarelerinde kadrolu çalışanlar. İşverenin ücretsiz çalışan eşi ve er/erbaşlar sigortalı sayılmaz; '
         'çırak ve işletmelerde mesleki eğitim görenlere iş kazası-meslek hastalığı ile hastalık sigortası uygulanır.')
    return paket('Sigortalılık statüleri', s, o, e, '5510 s. K. md. 4-6', 'h:statu', ('statu', tanim))


# ============================================================================= İDARİ YARGILAMA
def _iyuk_son(t, n):
    """t (tebliğ) + n gün. İYUK md. 8: son gün tatile rastlarsa ilk iş günü bitimine uzar. Yalnızca hafta sonu kaymasına izin verilir;
    son gün resmî/dini tatile, arifeye veya adli tatil penceresine (uzama kuralı) denk gelen kurgular reddedilir."""
    ham = gun_ekle(t, n)
    son = ham
    while son.weekday() >= 5:
        son += dt.timedelta(days=1)
    for x in (ham, son):
        if (x.month, x.day) in SABIT or x in DINI or adli(x):
            return None, None
    return ham, son


def y_sure(rng, yasak):
    if 'h:ysure' in yasak:
        return None
    turler = [('idare', 60, 'idare mahkemesinde iptal davası açmak istemektedir', 'Danıştay ve idare mahkemelerinde dava açma süresi altmış gündür'),
              ('vergi', 30, 'vergi mahkemesinde dava açmak istemektedir', 'Vergi mahkemelerinde dava açma süresi otuz gündür'),
              ('ihale', 30, 'ihale işlemine karşı idare mahkemesinde dava açmak istemektedir', 'İhale işlemleri ivedi yargılama usulüne tabidir; dava açma süresi otuz gündür'),
              ('sinav', 10, 'ÖSYM tarafından yapılan merkezi sınavın sonucuna karşı dava açmak istemektedir', 'MEB ve ÖSYM\'nin merkezi ve ortak sınavlarına karşı dava açma süresi on gündür')]
    for _ in range(300):
        kod, n, metin, kural = rng.choice(turler)
        t = rastgele_gun(rng)
        ham, son = _iyuk_son(t, n)
        if not son:
            continue
        kisi = rng.choice(KISI)
        konu_m = {'idare': 'kendisi hakkında tesis edilen disiplin cezası işlemi', 'vergi': 'adına yapılan vergi tarhiyatına ilişkin ihbarname',
                  'ihale': 'ihaleye ilişkin işlem', 'sinav': 'sınav sonucu'}[kod]
        s = f'{kisi}\'ye {konu_m} {tarih_g(t)} günü tebliğ edilmiştir. {kisi} {metin}. Dava en geç hangi tarihte açılmalıdır?'
        alt = [gun_ekle(t, x) for x in (10, 30, 60, 90, 15, 45) if x != n] + ([ham] if ham != son else []) + [gun_ekle(son, 1)]
        alt = [x for x in alt if x != son]
        o = tarih_secenek(son, alt, rng)
        if not o:
            continue
        uz = f' Bu gün {GUN[ham.weekday()]} olduğundan süre izleyen ilk iş günü olan {tarih_g(son)} bitimine kadar uzar.' if ham != son else ''
        e = f'{kural}; süre tebliği izleyen günden işler: {tarih(t)} + {n} gün = {tarih_g(ham)}.{uz}'
        return paket('Dava açma süreleri', s, o, e, 'İYUK md. 7, 8, 20/A, 20/B', 'h:ysure', ('ysure', kod, t))
    return None


def y_zimni(rng, yasak):
    if 'h:zimni' in yasak:
        return None
    for _ in range(300):
        b = rastgele_gun(rng)
        vergi = rng.random() < 0.3
        n = 30 if vergi else 60
        ham, son = _iyuk_son(gun_ekle(b, 30), n)
        if not son:
            continue
        kisi = rng.choice(KISI)
        mah = 'vergi mahkemesinde' if vergi else 'idare mahkemesinde'
        s = (f'{kisi}, {tarih(b)} tarihinde ilgili idareye başvurarak hakkında bir işlem yapılmasını istemiş; idare başvuruya cevap vermemiştir. {kisi} isteğin '
             f'reddedilmiş sayılması üzerine {mah} dava açacaktır. Dava en geç hangi tarihte açılmalıdır?')
        alt = [gun_ekle(b, x) for x in (60, 30, 120, 90, 75, 150) if gun_ekle(b, x) != son] + ([ham] if ham != son else [])
        alt = [x for x in alt if x != son]
        o = tarih_secenek(son, alt, rng)
        if not o:
            continue
        uz = f' Son gün {GUN[ham.weekday()]} günü olduğundan süre {tarih_g(son)} bitimine kadar uzar.' if ham != son else ''
        e = (f'Başvuruya otuz gün içinde cevap verilmezse istek reddedilmiş sayılır ({tarih(gun_ekle(b, 30))}); dava, otuz günün bittiği tarihten itibaren dava açma '
             f'süresi ({n} gün) içinde açılır: {tarih(gun_ekle(b, 30))} + {n} gün = {tarih_g(ham)}.{uz}')
        return paket('Dava açma süreleri', s, o, e, 'İYUK md. 7, 10', 'h:zimni', ('zimni', b, vergi))
    return None


def y_ust(rng, yasak):
    if 'h:ust' in yasak:
        return None
    for _ in range(400):
        t = rastgele_gun(rng)
        gecen = rng.randint(8, 50)
        b = gun_ekle(t, gecen)
        r = gun_ekle(b, rng.randint(10, 30))
        kalan = 60 - gecen
        ham, son = _iyuk_son(r, kalan)
        if not son:
            continue
        kisi = rng.choice(KISI)
        s = (f'{kisi}\'ye, hakkındaki bir idari işlem {tarih(t)} tarihinde tebliğ edilmiştir. {kisi} dava açmadan önce {tarih(b)} tarihinde üst makama başvurarak işlemin '
             f'kaldırılmasını istemiş; üst makamın ret cevabı {tarih(r)} tarihinde kendisine tebliğ edilmiştir. İdare mahkemesinde dava en geç hangi tarihte açılmalıdır?')
        alt = [gun_ekle(r, 60), gun_ekle(t, 60), gun_ekle(r, 30), gun_ekle(r, gecen), gun_ekle(b, 60), gun_ekle(r, kalan + 1)] + ([ham] if ham != son else [])
        alt = [x for x in alt if x != son]
        o = tarih_secenek(son, alt, rng)
        if not o:
            continue
        uz = f' Son gün {GUN[ham.weekday()]} olduğundan süre {tarih_g(son)} bitimine kadar uzar.' if ham != son else ''
        e = (f'Üst makama başvuru işleyen dava açma süresini durdurur; ret üzerine süre kaldığı yerden işler. Başvuruya kadar geçen süre: {tarih(t)}–{tarih(b)} = '
             f'{gecen} gün; kalan {kalan} gün. {tarih(r)} + {kalan} gün = {tarih_g(ham)}.{uz}')
        return paket('Dava açma süreleri', s, o, e, 'İYUK md. 7, 11', 'h:ust', ('ust', t, gecen))
    return None


def y_kararlar(rng, yasak):
    if 'h:ykar' in yasak:
        return None
    turler = [('yd', 7, 'yürütmenin durdurulması isteminin reddine ilişkin karar', 'bu karara itiraz etmek istemektedir',
               'Yürütmenin durdurulması istemi hakkındaki kararlara tebliğden itibaren yedi gün içinde bir defaya mahsus itiraz edilebilir'),
              ('istinaf', 30, 'idare mahkemesinin davanın reddine ilişkin kararı', 'kararın bölge idare mahkemesinde incelenmesi için istinaf yoluna başvuracaktır',
               'İstinaf başvurusu kararın tebliğinden itibaren otuz gün içinde yapılır')]
    for _ in range(300):
        kod, n, karar, ist, kural = rng.choice(turler)
        t = rastgele_gun(rng)
        ham, son = _iyuk_son(t, n)
        if not son:
            continue
        kisi = rng.choice(KISI)
        s = f'Davacı {kisi}\'ye {karar} {tarih_g(t)} günü tebliğ edilmiştir. {kisi} {ist}. Başvuru en geç hangi tarihte yapılmalıdır?'
        alt = [gun_ekle(t, x) for x in (7, 10, 15, 30, 60) if x != n] + ([ham] if ham != son else [])
        alt = [x for x in alt if x != son]
        o = tarih_secenek(son, alt, rng)
        if not o:
            continue
        uz = f' Son gün {GUN[ham.weekday()]} olduğundan süre {tarih_g(son)} bitimine kadar uzar.' if ham != son else ''
        e = f'{kural}: {tarih(t)} + {n} gün = {tarih_g(ham)}.{uz}'
        konu = 'Yürütmenin durdurulması ve kararların uygulanması' if kod == 'yd' else 'Kanun yolları'
        return paket(konu, s, o, e, 'İYUK md. 27, 45', 'h:ykar', ('ykar', kod, t))
    return None


def y_eylem(rng, yasak):
    if 'h:eylem' in yasak:
        return None
    for _ in range(200):
        e_ = rastgele_gun(rng, (2022, 2023, 2024, 2025, 2026))
        if not is_gunu(e_):
            continue
        o_ = gun_ekle(e_, rng.randint(30, 1790))
        if o_.day > 28 or o_ >= yil_ekle(e_, 5):
            continue
        son = min(yil_ekle(o_, 1), yil_ekle(e_, 5))
        if not is_gunu(son):
            continue
        kisi = rng.choice(KISI)
        s = (f'Belediyenin {tarih(e_)} tarihinde yürüttüğü altyapı çalışması sırasında {kisi}\'nin işyeri zarar görmüş; {kisi} zararı ve eylemin belediyeye ait olduğunu '
             f'{tarih(o_)} tarihinde öğrenmiştir. Tam yargı davası açabilmek için {kisi}\'nin idareye en geç hangi tarihte başvurması gerekir?')
        alt = [yil_ekle(o_, 1), yil_ekle(e_, 5), yil_ekle(o_, 2), yil_ekle(e_, 1), gun_ekle(o_, 60), yil_ekle(e_, 10)]
        alt = [x for x in alt if x != son]
        o = tarih_secenek(son, alt, rng)
        if not o:
            continue
        e = (f'İdari eylemlerden hakları ihlal edilenler, eylemi öğrendikleri tarihten itibaren bir yıl ve her hâlde eylem tarihinden itibaren beş yıl içinde idareye '
             f'başvurur. {tarih(yil_ekle(o_, 1))} ile {tarih(yil_ekle(e_, 5))} tarihlerinden önce gelen: {tarih(son)}.')
        return paket('İdari dava türleri', s, o, e, 'İYUK md. 13', 'h:eylem', ('eylem', e_, o_))
    return None


def y_ilk(rng, yasak):
    if 'h:ilk' in yasak:
        return None
    durumlar = [
        ('dava, işlemin tebliğinden 75 gün sonra idare mahkemesinde açılmıştır', 'Davanın süre aşımı yönünden reddine karar verilir.'),
        ('davacıya verilen otuz günlük süreye rağmen eksik posta ücreti tamamlanmamıştır', 'Davanın açılmamış sayılmasına karar verilir.'),
        ('dava, işlemi tesis eden idare yerine yanlış bir idare hasım gösterilerek açılmıştır', 'Dava dilekçesinin gerçek hasım idareye tebliğine karar verilir.'),
        ('dava dilekçesinde dava konusu işlemin tebliğ tarihi gösterilmemiştir', 'Dilekçenin reddine karar verilir; otuz gün içinde yeniden dava açılabilir.'),
        ('dava, idari yargının görevli olduğu bir konuda ancak yetkisiz idare mahkemesinde açılmıştır', 'Dava dilekçesinin yetkili idare mahkemesine gönderilmesine karar verilir.'),
    ]
    durum, dogru = rng.choice(durumlar)
    s = f'İdare mahkemesinde yapılan ilk incelemede {durum}. Bu durumda mahkemenin vereceği karar aşağıdakilerden hangisidir?'
    cel = [v for _, v in durumlar if v != dogru] + ['Davanın esastan reddine karar verilir.', 'Yürütmenin durdurulmasına karar verilir.']
    o = secenek(dogru, cel, rng)
    e = ('İlk inceleme kararları: süre aşımında davanın reddi; harç/posta ücreti süresinde tamamlanmazsa davanın açılmamış sayılması; yanlış hasımda dilekçenin gerçek '
         'hasma tebliği; dilekçe şartlarına aykırılıkta dilekçe reddi (30 gün içinde yeniden dava); görev veya yetki dışında açılan davada dilekçenin görevli/yetkili '
         'mercie gönderilmesi.')
    return paket('İlk inceleme ve yargılama', s, o, e, 'İYUK md. 6, 14, 15', 'h:ilk', ('ilk', durum))


TICARET = {'t_cek': t_cek, 't_bono': t_bono, 't_gk': t_genel_kurul, 't_yedek': t_yedek, 't_kayip': t_kayip, 't_serm': t_sermaye,
           't_tsure': t_ticari_sure, 't_azlik': t_azlik, 't_defter': t_defter}
BORCLAR = {'b_zaman': b_zaman, 'b_irade': b_irade, 'b_faiz': b_faiz, 'b_kira': b_kira, 'b_mutes': b_mutes, 'b_kefalet': b_kefalet, 'b_ceza': b_ceza}
IS = {'i_ihbar': i_ihbar, 'i_kidem': i_kidem, 'i_izin': i_izin, 'i_fazla': i_fazla, 'i_sure': i_sure, 'i_toplu': i_toplu, 'i_engelli': i_engelli,
      'i_saglik': i_saglik, 'i_arama': i_isarama, 'i_iade': i_iade, 'i_ucret': i_ucret, 'i_arab': i_arabulucu}
SG = {'s_gig': s_gig, 's_surekli': s_surekli, 's_bildirim': s_bildirim, 's_aylik': s_aylik, 's_statu': s_statu}
IYUK = {'y_sure': y_sure, 'y_zimni': y_zimni, 'y_ust': y_ust, 'y_kararlar': y_kararlar, 'y_eylem': y_eylem, 'y_ilk': y_ilk}
OZEL = {**TICARET, **BORCLAR, **IS, **SG, **IYUK}
