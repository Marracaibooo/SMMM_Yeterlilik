"""Finansal Tablolar ve Analizi — oran, dikey/yatay/trend ve nakit akış hesaplama şablonları (2026/1–2026/2 tarzında).
Yıl 360 gün; çeyrek dönem 90 gün kabul edilir. Formüller soruda veya açıklamada açıkça belirtilir."""
from motor import bas_buyuk
from muhasebe import S, tl, sayi, yuzde
from fm_sablon import r, sir

YIL = ['2023', '2024', '2025']


def oran_s(x):
    return sayi(round(x, 2))


def pct(x):
    return '%' + sayi(round(x, 2))


def _c(dogru, xs, nd=2):
    out = []
    for v in xs:
        v = round(v, nd)
        if v > 0 and abs(v - dogru) > 0.004 and v not in out:
            out.append(v)
    return out


def _cx(dogru, xs, nd=2):
    """Negatif değerlere izin veren çeldirici listesi (yatay analiz)."""
    out = []
    for v in xs:
        v = round(v, nd)
        if abs(v - dogru) > 0.004 and v not in out:
            out.append(v)
    return out


# ============================================================== LİKİDİTE
def _dv(rng):
    for _ in range(80):
        K = r(rng, 200_000, 2_000_000, 20_000)
        c = rng.choice([0.75, 0.8, 0.9, 1.2, 1.25, 1.4, 1.5, 1.6, 1.75, 1.8, 2, 2.2, 2.5])
        a = round(c - rng.choice([0.3, 0.4, 0.5, 0.6, 0.75]), 2)
        n = round(a - rng.choice([0.2, 0.25, 0.3, 0.4]), 2)
        if a <= 0.1 or n <= 0.05:
            continue
        DV, ST = c * K, (c - a) * K
        HM = n * K
        TA = (a - n) * K
        H = round(HM * rng.choice([0.4, 0.5, 0.6, 0.75]), -2)
        MK = HM - H
        if min(H, MK, TA, ST) > 0 and all(abs(x - round(x)) < 1e-6 for x in (DV, ST, HM, TA, MK)):
            return K, c, a, n, H, MK, TA, ST, DV
    return None


def likidite(rng):
    v = _dv(rng)
    if not v:
        return None
    K, c, a, n, H, MK, TA, ST, DV = v
    U = r(rng, 100_000, 1_500_000, 10_000)
    m = (f'{sir(rng)}\'nin 31.12.2025 tarihli bilançosundan bilgiler: hazır değerler {tl(H)}, menkul kıymetler {tl(MK)}, ticari alacaklar {tl(TA)}, stoklar {tl(ST)} '
         f'(dönen varlıklar toplamı {tl(DV)}); kısa vadeli yabancı kaynaklar {tl(K)}, uzun vadeli yabancı kaynaklar {tl(U)}.')
    e = (f'Cari oran = dönen varlıklar ÷ KVYK = {tl(DV)} ÷ {tl(K)} = {oran_s(c)}. Likidite (asit-test) oranı = (dönen varlıklar − stoklar) ÷ KVYK = {tl(DV - ST)} ÷ {tl(K)} = {oran_s(a)}. '
         f'Nakit oranı = (hazır değerler + menkul kıymetler) ÷ KVYK = {tl(H + MK)} ÷ {tl(K)} = {oran_s(n)}. Net işletme sermayesi = {tl(DV)} − {tl(K)} = {tl(DV - K)}.')
    nis = DV - K
    sor = rng.choice(['cari', 'asit', 'nakit', 'nis'])
    if sor == 'cari':
        h, konu = [('Cari oran kaçtır?', c, _c(c, [K / DV, a, n, DV / (K + U), c + 0.5, (DV - H) / K]), e, '')], 'Cari oran'
    elif sor == 'asit':
        h, konu = [('Likidite (asit-test) oranı kaçtır?', a, _c(a, [c, n, (DV - ST - H) / K, ST / K, a + 0.25, (DV - TA) / K]), e, '')], 'Likidite (asit-test) oranı'
    elif sor == 'nakit':
        h, konu = [('Nakit oranı kaçtır?', n, _c(n, [a, c, H / K, (H + TA) / K, n + 0.1]), e, '')], 'Nakit oranı'
    else:
        h, konu = [], 'İşletme sermayesi'
    s = S('likidite_' + sor, konu, m, acik=e, ref='Finansal analiz — likidite oranları', c='2026/1', hesap=h, imza=(K, c, a, n, sor))
    if sor == 'nis':
        if nis > 0:
            s.hesap = [('Net işletme sermayesi kaç TL\'dir?', nis, [DV, DV - ST - K if DV - ST > K else K, DV + K, nis + ST, K], e)]
        else:
            s.secim = [('Net işletme sermayesi kaç TL\'dir?', tl(nis).replace('-', '−'), [tl(-nis), tl(DV), tl(nis - ST).replace('-', '−'), tl(K),
                        tl(nis + ST) if nis + ST > 0 else tl(-nis + ST)], e, 'Hesaplama')]
    return s


def hedef_stok(rng):
    v = _dv(rng)
    if not v:
        return None
    K, c, a, n, H, MK, TA, ST, DV = v
    hedef = round(a - rng.choice([0.05, 0.1, 0.15]), 2)
    if hedef <= 0.1:
        return None
    S_ = DV - hedef * K
    if S_ <= 0 or abs(S_ - round(S_)) > 1e-6:
        return None
    m = (f'{sir(rng)}, dönen varlıklarının {tl(DV)}, kısa vadeli yabancı kaynaklarının {tl(K)} olmasını planlamaktadır (cari oran {oran_s(c)}). '
         f'Yönetim, dönem sonunda likidite (asit-test) oranının {oran_s(hedef)} olmasını istemektedir.')
    e = f'(Dönen varlıklar − stoklar) ÷ KVYK = {oran_s(hedef)} → ({tl(DV)} − S) ÷ {tl(K)} = {oran_s(hedef)} → S = {tl(DV)} − {oran_s(hedef)} × {tl(K)} = {tl(S_)}.'
    return S('hedef_stok', 'Hedef oran ve tutarlar', m, acik=e, ref='Finansal analiz — likidite oranları', c='2026/1',
             hesap=[('Bu hedefe göre dönem sonu stok tutarı kaç TL olmalıdır?', S_, _c(S_, [hedef * K, DV - (hedef + 0.1) * K, DV - (hedef - 0.1) * K, S_ + 0.2 * K, K - S_ if K > S_ else S_ + 0.3 * K, DV / hedef - K if DV / hedef > K else S_ * 1.5], 0), e)],
             imza=(K, DV, hedef))


# ============================================================== FAALİYET ORANLARI
HIZ_YIL = [4, 5, 6, 8, 9, 10, 12, 15, 18, 20]
HIZ_CEYREK = [1.25, 2, 2.5, 3, 4.5, 5, 6, 7.5, 9]


def stok_devir(rng):
    tur = rng.choice([('ticari mal', 'satılan ticari mallar maliyeti'), ('mamul', 'satılan mamuller maliyeti'), ('yarı mamul', 'üretim maliyeti (üretilen mamul maliyeti)'),
                      ('ilk madde ve malzeme', 'kullanılan direkt ilk madde ve malzeme')])
    ceyrek = rng.random() < 0.45
    gun = 90 if ceyrek else 360
    for _ in range(60):
        hiz = rng.choice(HIZ_CEYREK if ceyrek else HIZ_YIL)
        ort = r(rng, 20_000, 600_000, 1_000)
        P = ort * hiz
        d = rng.choice([0.2, 0.3, 0.4, 0.5]) * ort
        s0, s1 = ort + d * rng.choice([-1, 1]), None
        s1 = 2 * ort - s0
        sure = gun / hiz
        if s1 > 0 and P == int(P) and abs(sure - round(sure, 2)) < 1e-9 and s0 == int(s0):
            break
    else:
        return None
    donem = '1 Ocak – 31 Mart 2026 (üç aylık) dönemi' if ceyrek else '2025 yılı'
    m = (f'{sir(rng)}\'nin {donem} verileri: dönem başı {tur[0]} stoku {tl(s0)}, dönem sonu {tur[0]} stoku {tl(s1)}, {tur[1]} {tl(P)}. '
         f'Ortalama stok esas alınacak; {"üç aylık dönem 90 gün" if ceyrek else "yıl 360 gün"} kabul edilecektir.')
    e = (f'Ortalama stok = ({tl(s0)} + {tl(s1)}) ÷ 2 = {tl(ort)}. Devir hızı = {tur[1]} ÷ ortalama stok = {tl(P)} ÷ {tl(ort)} = {sayi(hiz)}. '
         f'Devir süresi = {gun} ÷ {sayi(hiz)} = {sayi(sure)} gün.')
    h = [(f'{bas_buyuk(tur[0])} stok devir süresi kaç gündür?', sure, _c(sure, [360 / hiz if ceyrek else 90 / hiz, gun * s1 / P, gun * s0 / P, gun / (P / s1), hiz, sure * 2]), e, 'gün'),
         (f'{bas_buyuk(tur[0])} stok devir hızı kaçtır?', hiz, _c(hiz, [P / s1, P / s0, sure, hiz * 2, hiz / 2, P / (s0 + s1)]), e, '')]
    return S('stok_devir', 'Stok devir hızı ve süresi', m, acik=e, ref='Finansal analiz — faaliyet (devir) oranları', c='2026/2', hesap=h, imza=(tur[0], ceyrek, hiz, ort, s0))


def alacak_borc(rng):
    tur = rng.choice(['alacak', 'borc'])
    ceyrek = rng.random() < 0.35
    gun = 90 if ceyrek else 360
    for _ in range(60):
        hiz = rng.choice(HIZ_CEYREK if ceyrek else HIZ_YIL)
        ort = r(rng, 20_000, 800_000, 1_000)
        P = ort * hiz
        s0 = ort + rng.choice([-1, 1]) * rng.choice([0.05, 0.1, 0.2, 0.25]) * ort
        s1 = 2 * ort - s0
        sure = gun / hiz
        if s1 > 0 and P == int(P) and s0 == int(s0):
            break
    else:
        return None
    donem = '1 Ocak – 31 Mart 2026 (üç aylık) dönemine' if ceyrek else '2025 yılına'
    if tur == 'alacak':
        m = (f'{sir(rng)}\'nin {donem} ait veriler: dönem başı ticari alacaklar {tl(s0)}, dönem sonu ticari alacaklar {tl(s1)}, net satışlar {tl(P)}. '
             f'Satışların tamamı kredilidir; ortalama alacak esas alınacak, {"üç aylık dönem 90 gün" if ceyrek else "yıl 360 gün"} kabul edilecektir.')
        e = (f'Ortalama ticari alacak = ({tl(s0)} + {tl(s1)}) ÷ 2 = {tl(ort)}. Alacak devir hızı = net satışlar ÷ ortalama alacak = {sayi(hiz)}; '
             f'ortalama tahsil süresi = {gun} ÷ {sayi(hiz)} = {sayi(sure)} gün.')
        ad = 'ortalama tahsil süresi'
        konu = 'Alacak tahsil süresi'
    else:
        m = (f'{sir(rng)}\'nin {donem} ait veriler: dönem başı ticari borçlar {tl(s0)}, dönem sonu ticari borçlar {tl(s1)}, satışların maliyeti {tl(P)}. '
             f'Borç devir hızında satışların maliyeti ve ortalama borç esas alınacak; {"üç aylık dönem 90 gün" if ceyrek else "yıl 360 gün"} kabul edilecektir.')
        e = (f'Ortalama ticari borç = ({tl(s0)} + {tl(s1)}) ÷ 2 = {tl(ort)}. Borç devir hızı = satışların maliyeti ÷ ortalama borç = {sayi(hiz)}; '
             f'ortalama ödeme süresi = {gun} ÷ {sayi(hiz)} = {sayi(sure)} gün.')
        ad = 'ortalama borç ödeme süresi'
        konu = 'Borç ödeme süresi'
    return S('alacak_borc', konu, m, acik=e, ref='Finansal analiz — faaliyet (devir) oranları', c='2026/1',
             hesap=[(f'{bas_buyuk(ad)} kaç gündür?', sure, _c(sure, [gun * s1 / P, gun * s0 / P, 365 / hiz, hiz, sure * 1.25, 360 / hiz if ceyrek else 90 / hiz]), e, 'gün')],
             imza=(tur, ceyrek, hiz, ort, s0))


def hedef_alacak(rng):
    tur = rng.choice(['alacak', 'borc'])
    for _ in range(60):
        sure = rng.choice([30, 36, 40, 45, 60, 72, 90])
        P = r(rng, 300_000, 3_000_000, 60_000)
        ort = P * sure / 360
        s0 = round(ort * rng.choice([0.8, 1.2, 1.25, 0.75, 1.1]), -3)
        X = 2 * ort - s0
        if X > 0 and ort == int(ort):
            break
    else:
        return None
    if tur == 'alacak':
        m = (f'{sir(rng)} 2026 yılında {tl(P)} kredili net satış yapmayı ve ortalama tahsil süresini {sure} gün olarak gerçekleştirmeyi planlamaktadır. '
             f'2026 başında ticari alacaklar {tl(s0)}\'dir (ortalama alacak esas alınacak; yıl 360 gün).')
        e = f'Ortalama alacak = {tl(P)} × {sure} ÷ 360 = {tl(ort)}. ({tl(s0)} + X) ÷ 2 = {tl(ort)} → X = {tl(X)}.'
        soru = '2026 sonunda ticari alacaklar kaç TL olmalıdır?'
    else:
        m = (f'{sir(rng)} 2026 yılında satışların maliyetinin {tl(P)} olmasını ve ortalama borç ödeme süresinin {sure} gün olmasını planlamaktadır. '
             f'2026 başında ticari borçlar {tl(s0)}\'dir (satışların maliyeti ve ortalama borç esas alınacak; yıl 360 gün).')
        e = f'Ortalama borç = {tl(P)} × {sure} ÷ 360 = {tl(ort)}. ({tl(s0)} + X) ÷ 2 = {tl(ort)} → X = {tl(X)}.'
        soru = '2026 sonunda ticari borçlar kaç TL olmalıdır?'
    return S('hedef_alacak', 'Hedef oran ve tutarlar', m, acik=e, ref='Finansal analiz — faaliyet (devir) oranları', c='2026/1' if tur == 'alacak' else '2026/2',
             hesap=[(soru, X, [ort, ort - s0 if ort > s0 else X * 2, P * sure / 365 * 2 - s0, s0, X + s0 / 2], e)], imza=(tur, sure, P, s0))


def nakit_donusum(rng):
    hs, ha, hb = rng.choice([4, 5, 6, 8, 9, 10, 12]), rng.choice([4, 5, 6, 8, 9, 10, 12]), rng.choice([4, 5, 6, 8, 9, 10, 12])
    ss, sa, sb = 360 / hs, 360 / ha, 360 / hb
    fd = ss + sa
    nd = fd - sb
    if nd <= 0:
        return None
    m = (f'{sir(rng)}\'nin 2025 yılı için hesaplanan stok devir hızı {hs}, alacak devir hızı {ha}, borç devir hızı {hb}\'dir (yıl 360 gün).')
    e = (f'Stok devir süresi = 360 ÷ {hs} = {sayi(ss)} gün; alacak tahsil süresi = 360 ÷ {ha} = {sayi(sa)} gün; borç ödeme süresi = 360 ÷ {hb} = {sayi(sb)} gün. '
         f'Faaliyet (işletme) dönemi = {sayi(ss)} + {sayi(sa)} = {sayi(fd)} gün; nakit dönüşüm (finansman) süresi = {sayi(fd)} − {sayi(sb)} = {sayi(nd)} gün.')
    return S('nakit_donusum', 'Nakit dönüşüm süresi', m, acik=e, ref='Finansal analiz — faaliyet (devir) oranları',
             hesap=[('Nakit dönüşüm (finansman ihtiyacı) süresi kaç gündür?', nd, _c(nd, [fd, fd + sb, ss + sb - sa if ss + sb > sa else fd * 2, sa + sb - ss if sa + sb > ss else nd + 10, nd + 15]), e, 'gün'),
                    ('İşletmenin faaliyet dönemi (stokta kalma + tahsil süresi) kaç gündür?', fd, _c(fd, [nd, fd + sb, ss, sa, fd - 5]), e, 'gün')],
             imza=(hs, ha, hb))


def aktif_devir(rng):
    hiz = rng.choice([0.8, 1.2, 1.25, 1.5, 1.6, 2, 2.4, 2.5, 3])
    for _ in range(40):
        A0 = r(rng, 500_000, 5_000_000, 50_000)
        A1 = round(A0 * rng.choice([0.8, 0.9, 1.1, 1.2, 1.3, 1.4]), -4)
        ort = (A0 + A1) / 2
        NS = ort * hiz
        if NS == int(NS):
            break
    m = f'{sir(rng)}\'nin toplam aktifi 2024 sonunda {tl(A0)}, 2025 sonunda {tl(A1)}; 2025 yılı net satışları {tl(NS)}\'dir. Ortalama aktif esas alınacaktır.'
    e = f'Ortalama aktif = ({tl(A0)} + {tl(A1)}) ÷ 2 = {tl(ort)}; aktif devir hızı = net satışlar ÷ ortalama aktif = {tl(NS)} ÷ {tl(ort)} = {sayi(hiz)}.'
    return S('aktif_devir', 'Aktif devir hızı', m, acik=e, ref='Finansal analiz — faaliyet (devir) oranları',
             hesap=[('Aktif devir hızı kaçtır?', hiz, _c(hiz, [NS / A1, NS / A0, ort / NS, hiz + 0.5, hiz * 2]), e, '')], imza=(A0, A1, hiz))


# ============================================================== FİNANSAL YAPI
def finansal_yapi(rng):
    for _ in range(80):
        P = r(rng, 1_000_000, 10_000_000, 100_000)
        k = rng.choice([20, 25, 30, 35, 40])
        u = rng.choice([10, 15, 20, 25])
        o = 100 - k - u
        if o > 10:
            break
    K, U, O = P * k / 100, P * u / 100, P * o / 100
    m = f'{sir(rng)}\'nin 31.12.2025 tarihli bilançosunda kısa vadeli yabancı kaynaklar {tl(K)}, uzun vadeli yabancı kaynaklar {tl(U)}, özkaynaklar {tl(O)}\'dir.'
    e = (f'Pasif toplamı = {tl(P)}. Kaldıraç oranı = (KVYK + UVYK) ÷ pasif = %{k + u}; özkaynak oranı = %{o}; devamlı sermaye oranı = (UVYK + özkaynak) ÷ pasif = %{u + o}; '
         f'yabancı kaynakların özkaynağa oranı = {tl(K + U)} ÷ {tl(O)} = {oran_s((K + U) / O)}.')
    sor = rng.choice(['kal', 'oz', 'dev', 'yo'])
    if sor == 'kal':
        h = ('Kaldıraç oranı yüzde kaçtır?', k + u, _c(k + u, [o, k, u + o, (k + u) / o * 100, 100 - k]), e, '%')
    elif sor == 'oz':
        h = ('Özkaynakların pasif toplamı içindeki oranı (özkaynak oranı) yüzde kaçtır?', o, _c(o, [k + u, u + o, o / (k + u) * 100, k, 100 - u]), e, '%')
    elif sor == 'dev':
        h = ('Devamlı sermaye oranı yüzde kaçtır?', u + o, _c(u + o, [k + u, o, k + o, 100 - u, u]), e, '%')
    else:
        h = ('Toplam yabancı kaynakların özkaynaklara oranı kaçtır?', round((K + U) / O, 2), _c(round((K + U) / O, 2), [O / (K + U), (k + u) / 100, K / O, U / O, (K + U) / P]), e, '')
    konu = {'kal': 'Kaldıraç oranı', 'oz': 'Özkaynak oranı', 'dev': 'Devamlı sermaye oranı', 'yo': 'Yabancı kaynakların özkaynağa oranı'}[sor]
    return S('finansal_yapi_' + sor, konu, m, acik=e, ref='Finansal analiz — finansal yapı oranları', hesap=[h], imza=(P, k, u, sor))


def kaldirac_ters(rng):
    d = rng.choice([50, 55, 60, 65, 70, 75, 80])
    u = rng.choice([5, 10, 15, 20])
    o = d - u
    if o <= 5:
        return None
    m = f'{sir(rng)}\'nin pasif toplamına göre devamlı sermaye oranı %{d} olarak hesaplanmıştır; uzun vadeli yabancı kaynakların pasif toplamı içindeki payı ise %{u}.'
    e = f'Devamlı sermaye = UVYK + özkaynak → özkaynak payı = %{d} − %{u} = %{o}. Kaldıraç oranı = toplam yabancı kaynak ÷ pasif = %100 − %{o} = %{100 - o}.'
    return S('kaldirac_ters', 'Kaldıraç oranı', m, acik=e, ref='Finansal analiz — finansal yapı oranları', c='2026/2',
             hesap=[('Kaldıraç oranı yüzde kaçtır?', 100 - o, _c(100 - o, [d, o, 100 - d, d + u, 100 - u]), e, '%')], imza=(d, u))


def faiz_karsilama(rng):
    F = r(rng, 20_000, 500_000, 5_000)
    kat = rng.choice([1.5, 2, 2.5, 3, 4, 5, 6, 8])
    VFOK = F * kat
    V = round((VFOK - F) * 0.25)
    m = (f'{sir(rng)}\'nin 2025 gelir tablosunda vergi öncesi kâr {tl(VFOK - F)}, finansman giderleri (faiz) {tl(F)}, hesaplanan vergi {tl(V)}\'dir.')
    e = f'Faiz karşılama oranı = (vergi öncesi kâr + faiz giderleri) ÷ faiz giderleri = ({tl(VFOK - F)} + {tl(F)}) ÷ {tl(F)} = {sayi(kat)}.'
    return S('faiz_karsilama', 'Faiz karşılama oranı', m, acik=e, ref='Finansal analiz — finansal yapı oranları',
             hesap=[('Faiz karşılama oranı kaçtır?', kat, _c(kat, [kat - 1, (VFOK - F - V) / F, F / VFOK, kat + 1, (VFOK - V) / F]), e, '')], imza=(F, kat))


# ============================================================== KÂRLILIK
def karlilik(rng):
    for _ in range(80):
        NS = r(rng, 1_000_000, 9_000_000, 100_000)
        si = r(rng, 10_000, 200_000, 10_000)
        BS = NS + si
        bkm = rng.choice([15, 20, 25, 30, 35, 40])
        fkm = bkm - rng.choice([5, 8, 10, 12])
        nkm = rng.choice([2, 3, 4, 5, 6])
        if fkm <= nkm:
            continue
        BK, FK, NK = NS * bkm / 100, NS * fkm / 100, NS * nkm / 100
        A = r(rng, 1_000_000, 8_000_000, 100_000)
        OK = r(rng, 400_000, A - 100_000, 100_000)
        roa, roe = NK / A * 100, NK / OK * 100
        if all(abs(x * 100 - round(x * 100)) < 1e-6 for x in (roa, roe)) and BK == int(BK):
            break
    else:
        return None
    m = (f'{sir(rng)}\'nin 2025 verileri: brüt satışlar {tl(BS)}, satış indirimleri {tl(si)}, net satışlar {tl(NS)}, brüt satış kârı {tl(BK)}, faaliyet kârı {tl(FK)}, '
         f'dönem net kârı {tl(NK)}; dönem sonu toplam aktif {tl(A)}, özkaynaklar {tl(OK)}.')
    e = (f'Brüt kâr marjı = {tl(BK)} ÷ {tl(NS)} = %{bkm}; faaliyet kârı marjı = {tl(FK)} ÷ {tl(NS)} = %{fkm}; net kâr marjı = {tl(NK)} ÷ {tl(NS)} = %{nkm}; '
         f'aktif kârlılığı = dönem net kârı ÷ toplam aktif = {pct(roa)}; özkaynak kârlılığı = dönem net kârı ÷ özkaynak = {pct(roe)}.')
    sor = rng.choice(['bk', 'fk', 'nk', 'roa', 'roe'])
    d = {'bk': (f'Brüt satış kârının net satışlara oranı (brüt kâr marjı) yüzde kaçtır?', bkm, [BK / BS * 100, fkm, nkm, BK / A * 100, bkm + 5]),
         'fk': ('Faaliyet kârının net satışlara oranı yüzde kaçtır?', fkm, [bkm, FK / BS * 100, nkm, FK / A * 100, fkm + 2]),
         'nk': ('Dönem net kârının net satışlara oranı yüzde kaçtır?', nkm, [NK / BS * 100, fkm, NK / A * 100, NK / OK * 100, nkm + 1]),
         'roa': ('Aktif (varlık) kârlılığı yüzde kaçtır? (Dönem net kârı esas alınacaktır.)', roa, [roe, nkm, NK / NS * 100, FK / A * 100, BK / A * 100]),
         'roe': ('Özkaynak kârlılığı yüzde kaçtır? (Dönem net kârı esas alınacaktır.)', roe, [roa, NK / (A - OK) * 100, nkm, FK / OK * 100, roe + 5])}[sor]
    h = (d[0], round(d[1], 2), _c(round(d[1], 2), d[2]), e, '%')
    konu = {'bk': 'Brüt kâr marjı', 'fk': 'Faaliyet kârı marjı', 'nk': 'Net kâr marjı', 'roa': 'Aktif kârlılığı', 'roe': 'Özkaynak kârlılığı'}[sor]
    return S('karlilik_' + sor, konu, m, acik=e, ref='Finansal analiz — kârlılık oranları', c='2026/1', hesap=[h], imza=(NS, si, bkm, fkm, nkm, A, OK, sor))


def dupont(rng):
    nkm = rng.choice([2, 2.5, 4, 5, 6, 8, 10])
    ad = rng.choice([0.8, 1.2, 1.25, 1.5, 2, 2.5])
    roa = nkm * ad
    m = f'{sir(rng)}\'nin net kâr marjı %{sayi(nkm)}, aktif devir hızı {sayi(ad)}\'dir.'
    e = f'Du Pont: aktif kârlılığı = net kâr marjı × aktif devir hızı = %{sayi(nkm)} × {sayi(ad)} = {pct(roa)}.'
    return S('dupont', 'Du Pont analizi', m, acik=e, ref='Finansal analiz — Du Pont analizi',
             hesap=[('Du Pont analizine göre aktif kârlılığı yüzde kaçtır?', roa, _c(roa, [nkm / ad, nkm + ad, roa * 2, nkm, roa / 2]), e, '%')], imza=(nkm, ad))


# ============================================================== DİKEY ANALİZ
def dikey_gt(rng):
    for _ in range(80):
        NS = rng.choice([400_000, 500_000, 600_000, 800_000, 1_000_000, 1_200_000, 2_500_000, 4_000_000])
        si_p = rng.choice([1.5, 2, 2.5, 4, 5])
        smm_p = rng.choice([60, 62.5, 65, 70, 75])
        fg_p = rng.choice([10, 12, 12.5, 15])
        dk_p = rng.choice([3.95, 4.5, 5, 6, 7.5])
        si, smm, fg, dk = NS * si_p / 100, NS * smm_p / 100, NS * fg_p / 100, NS * dk_p / 100
        if all(abs(x - round(x)) < 1e-6 for x in (si, smm, fg, dk)):
            break
    else:
        return None
    BS = NS + si
    bk = NS - smm
    fk = bk - fg
    if fk <= dk:
        return None
    m = (f'{sir(rng)}\'nin 2025 gelir tablosu: brüt satışlar {tl(BS)}, satış indirimleri ({tl(si)}), net satışlar {tl(NS)}, satışların maliyeti ({tl(smm)}), '
         f'brüt satış kârı {tl(bk)}, faaliyet giderleri ({tl(fg)}), faaliyet kârı {tl(fk)}, dönem kârı (vergi öncesi) {tl(dk)}. Dikey yüzdelerde net satışlar 100 kabul edilecektir.')
    e = 'Gelir tablosunun dikey analizinde her kalem net satışlara bölünür: ' + \
        f'brüt satışlar {pct(BS / NS * 100)}, satış indirimleri {pct(si_p)}, SMM {pct(smm_p)}, brüt kâr {pct(100 - smm_p)}, faaliyet kârı {pct(fk / NS * 100)}, dönem kârı {pct(dk_p)}.'
    sor = rng.choice(['bs', 'si', 'dk', 'fk', 'smm'])
    d = {'bs': ('Brüt satışların dikey yüzdesi kaçtır?', BS / NS * 100, [NS / BS * 100, 100 - si_p, 100, si_p]),
         'si': ('Satış indirimlerinin dikey yüzdesi kaçtır?', si_p, [si / BS * 100, si_p * 2, 100 - si_p, si / bk * 100]),
         'dk': ('Vergi öncesi dönem kârının dikey yüzdesi kaçtır?', dk_p, [dk / BS * 100, fk / NS * 100, dk / bk * 100, dk_p * 2]),
         'fk': ('Faaliyet kârının dikey yüzdesi kaçtır?', fk / NS * 100, [fk / BS * 100, (100 - smm_p), dk_p, fg_p]),
         'smm': ('Satışların maliyetinin dikey yüzdesi kaçtır?', smm_p, [smm / BS * 100, 100 - smm_p, smm / bk * 100, smm_p + si_p])}[sor]
    h = (d[0], round(d[1], 2), _c(round(d[1], 2), d[2]), e, '%')
    return S('dikey_gt', 'Gelir tablosunun dikey analizi', m, acik=e, ref='Finansal analiz — dikey (yüzde) analiz', c='2026/2', hesap=[h], imza=(NS, si_p, smm_p, fg_p, dk_p, sor))


def dikey_bilanco(rng):
    for _ in range(80):
        A = rng.choice([60_000, 100_000, 200_000, 400_000, 500_000, 1_000_000, 1_542_000, 2_000_000])
        p1, p2 = rng.choice([10, 15, 20, 25, 28.5]), rng.choice([10, 15, 20.5, 25])
        k1, k2 = A * p1 / 100, A * p2 / 100
        if abs(k1 - round(k1)) < 1e-6 and abs(k2 - round(k2)) < 1e-6:
            break
    else:
        return None
    m = (f'{sir(rng)}\'nin 31.12.2025 tarihli bilançosunda aktif toplamı {tl(A)}; kısa vadeli mali borçlar {tl(k1)}, uzun vadeli mali borçlar {tl(k2)}\'dir.')
    e = f'Bilançonun dikey analizinde kalemler aktif (pasif) toplamına bölünür: KV mali borçlar {pct(p1)}, UV mali borçlar {pct(p2)}; toplam mali borçlar {pct(p1 + p2)}.'
    sor = rng.choice(['top', 'kv', 'uv'])
    d = {'top': ('Toplam mali borçların aktif toplamı içindeki payı yüzde kaçtır?', p1 + p2, [p1, p2, abs(p1 - p2) or p1 * 2, (k1 + k2) / (A - k1 - k2) * 100]),
         'kv': ('Kısa vadeli mali borçların kaynak toplamı içindeki payı yüzde kaçtır?', p1, [p2, p1 + p2, k1 / (k1 + k2) * 100, k1 / (A - k1) * 100]),
         'uv': ('Uzun vadeli mali borçların kaynak toplamı içindeki payı yüzde kaçtır?', p2, [p1, p1 + p2, k2 / (k1 + k2) * 100, k2 / (A - k2) * 100])}[sor]
    return S('dikey_bilanco', 'Bilançonun dikey analizi', m, acik=e, ref='Finansal analiz — dikey (yüzde) analiz', c='2026/2',
             hesap=[(d[0], round(d[1], 2), _c(round(d[1], 2), d[2]), e, '%')], imza=(A, p1, p2, sor))


def dikey_ters(rng):
    fk_p = rng.choice([8, 10, 12, 15, 18, 20])
    bs_p = rng.choice([101, 102, 102.5, 103, 105])
    NS = rng.choice([200_000, 400_000, 500_000, 800_000, 1_000_000])
    BS = NS * bs_p / 100
    if BS != int(BS):
        return None
    FK = NS * fk_p / 100
    m = f'{sir(rng)}\'nin gelir tablosunun dikey analizinde (net satışlar = 100) faaliyet kârı %{fk_p}, brüt satışlar %{sayi(bs_p)} olarak hesaplanmıştır. Brüt satışlar {tl(BS)}\'dir.'
    e = f'Net satışlar = {tl(BS)} ÷ %{sayi(bs_p)} = {tl(NS)}; faaliyet kârı = {tl(NS)} × %{fk_p} = {tl(FK)}.'
    return S('dikey_ters', 'Dikey yüzdeden tutar bulma', m, acik=e, ref='Finansal analiz — dikey (yüzde) analiz', c='2026/2',
             hesap=[('Faaliyet kârı kaç TL\'dir?', FK, [BS * fk_p / 100, NS * (fk_p + bs_p - 100) / 100, BS * fk_p / bs_p * 1.05, FK * 1.4, NS - FK], e)], imza=(fk_p, bs_p, NS))


# ============================================================== YATAY VE TREND
KALEMLER = ['hazır değerler', 'ticari alacaklar', 'stoklar', 'dönen varlıklar', 'ticari borçlar', 'kısa vadeli mali borçlar', 'net satışlar', 'satışların maliyeti', 'özkaynaklar']


def yatay(rng):
    kalem = rng.choice(KALEMLER)
    for _ in range(60):
        p = r(rng, 2_000, 900_000, 1_000)
        d = rng.choice([-30, -25, -20, -12.5, -10, 10, 12.5, 20, 21, 25, 40, 50, 60, 75, 100, 150])
        c = p * (1 + d / 100)
        if c == int(c) and c > 0:
            break
    m = f'{sir(rng)}\'nin karşılaştırmalı tablolarında {kalem} 2024 yılında {tl(p)}, 2025 yılında {tl(c)}\'dir.'
    e = f'Değişim yüzdesi = (2025 − 2024) ÷ 2024 × 100 = ({tl(c)} − {tl(p)}) ÷ {tl(p)} × 100 = {pct(d)}.'
    cel = _cx(d, [-d, c / p * 100, (c - p) / c * 100, d / 2, d * 1.5 if abs(d) < 100 else d - 25])
    dogru = pct(d).replace('%-', '−%')
    return S('yatay', 'Yatay analiz', m, acik=e, ref='Finansal analiz — yatay (karşılaştırmalı) analiz', c='2026/2',
             secim=[(f'{bas_buyuk(kalem)} kaleminin 2024–2025 değişim yüzdesi aşağıdakilerden hangisidir?', dogru, [pct(x).replace('%-', '−%') for x in cel], e, 'Hesaplama')],
             imza=(kalem, p, d))


def trend(rng):
    kalem = rng.choice(KALEMLER)
    for _ in range(60):
        b = r(rng, 10_000, 900_000, 1_000)
        t2 = rng.choice([81, 90, 110, 120, 123, 125, 140, 150, 180, 200])
        t1 = rng.choice([95, 105, 110, 115, 130])
        v2, v1 = b * t2 / 100, b * t1 / 100
        if v2 == int(v2) and v1 == int(v1):
            break
    m = f'{sir(rng)}\'nin {kalem} tutarları: 2023 yılında {tl(b)}, 2024 yılında {tl(v1)}, 2025 yılında {tl(v2)}. Trend analizinde 2023 yılı baz (100) alınmaktadır.'
    e = f'Trend yüzdesi = cari yıl ÷ baz yıl × 100 = {tl(v2)} ÷ {tl(b)} × 100 = %{sayi(t2)}.'
    cel = _c(t2, [t2 - 100 if t2 > 100 else 100 - t2, v2 / v1 * 100, b / v2 * 100, t1, (v2 - v1) / b * 100 + 100])
    return S('trend', 'Trend analizi', m, acik=e, ref='Finansal analiz — trend analizi', c='2026/2',
             hesap=[(f'{bas_buyuk(kalem)} kaleminin 2025 yılı trend yüzdesi kaçtır?', t2, cel, e, '%')], imza=(kalem, b, t1, t2))


def trend_ters(rng):
    kalem = rng.choice(KALEMLER)
    b = r(rng, 10_000, 900_000, 1_000)
    t = rng.choice([80, 90, 120, 125, 150, 175, 220])
    v = b * t / 100
    if v != int(v):
        return None
    m = f'{sir(rng)}\'nin trend analizinde (2023 = 100) {kalem} kalemi 2023 yılında {tl(b)}, 2025 yılında %{t} trend yüzdesine sahiptir.'
    e = f'2025 tutarı = baz yıl × trend yüzdesi = {tl(b)} × %{t} = {tl(v)}.'
    return S('trend_ters', 'Trend yüzdesinden tutar bulma', m, acik=e, ref='Finansal analiz — trend analizi',
             hesap=[(f'{bas_buyuk(kalem)} kaleminin 2025 yılındaki tutarı kaç TL\'dir?', v, [b * (t - 100) / 100 if t > 100 else b * (100 - t) / 100, b / t * 100, b + v, v * 1.1], e)], imza=(kalem, b, t))


# ============================================================== NAKİT AKIŞ VE FON AKIM
def nakit_satis(rng):
    NS = r(rng, 500_000, 6_000_000, 10_000)
    a0 = r(rng, 50_000, 600_000, 5_000)
    a1 = r(rng, 50_000, 600_000, 5_000)
    if a0 == a1:
        return None
    giris = NS + a0 - a1
    m = f'{sir(rng)}\'nin 2025 yılı net satışları {tl(NS)}; ticari alacakları 2024 sonunda {tl(a0)}, 2025 sonunda {tl(a1)}\'dir.'
    e = f'Satışlardan nakit girişi = net satışlar + dönem başı alacak − dönem sonu alacak = {tl(NS)} + {tl(a0)} − {tl(a1)} = {tl(giris)}.'
    return S('nakit_satis', 'Nakit akış tablosu (TMS 7)', m, acik=e, ref='TMS 7; finansal analiz', c='2026/1',
             hesap=[('2025 yılında satışlardan sağlanan nakit girişi kaç TL\'dir?', giris, [NS, NS - a0 + a1, NS + a1, NS - a1, NS + abs(a0 - a1) * 2], e)], imza=(NS, a0, a1))


def nakit_alim(rng):
    smm = r(rng, 400_000, 5_000_000, 10_000)
    s0, s1 = r(rng, 50_000, 500_000, 5_000), r(rng, 50_000, 500_000, 5_000)
    b0, b1 = r(rng, 40_000, 400_000, 5_000), r(rng, 40_000, 400_000, 5_000)
    alis = smm + s1 - s0
    cikis = alis + b0 - b1
    if cikis <= 0:
        return None
    m = (f'{sir(rng)}\'nin 2025 yılı satışların maliyeti {tl(smm)}; stokları 2024 sonunda {tl(s0)}, 2025 sonunda {tl(s1)}; ticari borçları 2024 sonunda {tl(b0)}, '
         f'2025 sonunda {tl(b1)}\'dir.')
    e = (f'Mal alışları = SMM + DS stok − DB stok = {tl(smm)} + {tl(s1)} − {tl(s0)} = {tl(alis)}. Mal alımları için nakit çıkışı = alışlar + DB borç − DS borç = '
         f'{tl(alis)} + {tl(b0)} − {tl(b1)} = {tl(cikis)}.')
    return S('nakit_alim', 'Nakit akış tablosu (TMS 7)', m, acik=e, ref='TMS 7; finansal analiz',
             hesap=[('2025 yılında mal alımları için yapılan nakit ödemeler kaç TL\'dir?', cikis, [alis, smm, smm + b0 - b1, alis - b0 + b1, smm + s0 - s1 + b0 - b1], e)],
             imza=(smm, s0, s1, b0, b1))


def isletme_nakit(rng):
    NK = r(rng, 50_000, 1_000_000, 5_000)
    am = r(rng, 20_000, 300_000, 5_000)
    da = rng.choice([-1, 1]) * r(rng, 5_000, 150_000, 5_000)
    ds = rng.choice([-1, 1]) * r(rng, 5_000, 150_000, 5_000)
    db = rng.choice([-1, 1]) * r(rng, 5_000, 150_000, 5_000)
    ina = NK + am - da - ds + db
    if ina <= 0:
        return None
    f = lambda x: ('artış ' if x > 0 else 'azalış ') + tl(abs(x))
    m = (f'{sir(rng)}\'nin 2025 yılı dönem net kârı {tl(NK)}, amortisman giderleri {tl(am)}\'dir. Yıl içinde ticari alacaklarda {f(da)}, stoklarda {f(ds)}, '
         f'ticari borçlarda {f(db)} olmuştur. İşletme faaliyetlerinden nakit akışı dolaylı yöntemle hesaplanacaktır.')
    e = (f'Dolaylı yöntem: net kâr + amortisman − alacak artışı (+ azalışı) − stok artışı (+ azalışı) + borç artışı (− azalışı) = {tl(NK)} + {tl(am)} '
         f'{"−" if da > 0 else "+"} {tl(abs(da))} {"−" if ds > 0 else "+"} {tl(abs(ds))} {"+" if db > 0 else "−"} {tl(abs(db))} = {tl(ina)}.')
    return S('isletme_nakit', 'İşletme faaliyetlerinden nakit akışı', m, acik=e, ref='TMS 7',
             hesap=[('İşletme faaliyetlerinden sağlanan net nakit kaç TL\'dir?', ina, [NK + am, NK - am - da - ds + db, NK + am + da + ds - db, NK + am - da - ds - db, NK], e)],
             imza=(NK, am, da, ds, db))


def nis_degisim(rng):
    dv0, dv1 = r(rng, 300_000, 3_000_000, 10_000), r(rng, 300_000, 3_000_000, 10_000)
    k0, k1 = r(rng, 200_000, 2_500_000, 10_000), r(rng, 200_000, 2_500_000, 10_000)
    d = (dv1 - k1) - (dv0 - k0)
    if d == 0:
        return None
    m = f'{sir(rng)}\'nin dönen varlıkları 2024 sonunda {tl(dv0)}, 2025 sonunda {tl(dv1)}; kısa vadeli yabancı kaynakları 2024 sonunda {tl(k0)}, 2025 sonunda {tl(k1)}\'dir.'
    e = (f'NİS(2024) = {tl(dv0 - k0)}; NİS(2025) = {tl(dv1 - k1)}. Fon akım tablosunda net işletme sermayesindeki değişim = {tl(dv1 - k1)} − ({tl(dv0 - k0)}) = '
         f'{"artış" if d > 0 else "azalış"} {tl(abs(d))}.')
    yon = lambda x: ('artış ' if x > 0 else 'azalış ') + tl(abs(x))
    dogru = 'Net işletme sermayesinde ' + yon(d)
    cel = ['Net işletme sermayesinde ' + yon(-d), 'Net işletme sermayesinde ' + yon((dv1 - dv0) + (k1 - k0) if (dv1 - dv0) + (k1 - k0) != d else d * 2),
           'Net işletme sermayesinde ' + yon(dv1 - dv0 if dv1 != dv0 else d * 3), 'Net işletme sermayesinde ' + yon(k1 - k0 if k1 != k0 else -d * 2),
           'Net işletme sermayesinde ' + yon(d + 10_000 if d > 0 else d - 10_000)]
    return S('nis_degisim', 'Fon akım tablosu', m, acik=e, ref='MSUGT — fon akım tablosu',
             secim=[('Net işletme sermayesindeki değişim aşağıdakilerden hangisidir?', dogru, cel, e, 'Hesaplama')], imza=(dv0, dv1, k0, k1))


def kopya(fn, ek):
    """Aynı şablonun ikinci bir kopyası: aynı denemede farklı verilerle bir kez daha kullanılabilir."""
    def f(rng):
        s = fn(rng)
        if s is not None:
            s.sablon = s.sablon + '_' + ek
        return s
    return f


LIKIDITE = [('likidite', likidite, 3.0), ('hedef_stok', hedef_stok, 1.2)]
FAALIYET = [('stok_devir', stok_devir, 1.6), ('stok_devir_2', kopya(stok_devir, '2'), 1.0), ('alacak_borc', alacak_borc, 1.4), ('alacak_borc_2', kopya(alacak_borc, '2'), 0.9), ('hedef_alacak', hedef_alacak, 1.2), ('nakit_donusum', nakit_donusum, 0.9), ('aktif_devir', aktif_devir, 0.8)]
YAPI = [('finansal_yapi', finansal_yapi, 2.0), ('kaldirac_ters', kaldirac_ters, 1.0), ('faiz_karsilama', faiz_karsilama, 0.8)]
KARLILIK = [('karlilik', karlilik, 3.0), ('dupont', dupont, 0.8)]
DIKEY = [('dikey_gt', dikey_gt, 1.6), ('dikey_gt_2', kopya(dikey_gt, '2'), 0.9), ('dikey_bilanco', dikey_bilanco, 1.5), ('dikey_ters', dikey_ters, 1.0)]
YATAY = [('yatay', yatay, 1.4), ('yatay_2', kopya(yatay, '2'), 0.9), ('trend', trend, 1.4), ('trend_2', kopya(trend, '2'), 0.9), ('trend_ters', trend_ters, 0.8)]
NAKIT = [('nakit_satis', nakit_satis, 1.2), ('nakit_alim', nakit_alim, 1.0), ('isletme_nakit', isletme_nakit, 1.0), ('nis_degisim', nis_degisim, 0.8)]
