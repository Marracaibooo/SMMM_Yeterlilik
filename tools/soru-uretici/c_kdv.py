from core import *
from c_kvk import tarih_options, madde
import datetime as dt

K = "KDV"
HARF = list("ABCDEFGHKLMNPRSTYZ")


def firma(rng):
    return f"({rng.choice(HARF)}) Ltd. Şti."


def ilgi(f):
    return f + "'nin"


# ------------------------------------------------------------------ ödenecek / devreden KDV
def g_odenecek(rng, pos):
    f = firma(rng)
    S1 = r(rng, 1_000_000, 5_000_000, 500_000)
    S2 = r(rng, 200_000, 1_000_000, 100_000) if rng.random() < 0.6 else 0
    A = r(rng, 500_000, 3_000_000, 500_000)
    hes = S1 // 5 + S2 // 10
    ind = A // 5
    lines = [f"Yurt içi teslimler (KDV hariç, %20 oranlı): {tl(S1)}"]
    if S2:
        lines.append(f"Yurt içi teslimler (KDV hariç, %10 oranlı): {tl(S2)}")
    lines.append(f"Ticari mal ve hizmet alışlarına ait yüklenilen KDV (belgeli): {tl(ind)}")
    tuzak = rng.sample(["binek", "imha", "sorumlu", "kur", "ceza", "devreden"], rng.choice([2, 3]))
    wr_d = []
    ex = [f"Hesaplanan KDV: {fmt(S1)} × %20" + (f" + {fmt(S2)} × %10" if S2 else "") + f" = {fmt(hes)} TL."]
    for t in tuzak:
        if t == "binek":
            b = r(rng, 100_000, 400_000, 50_000)
            lines.append(f"Şirket müdürü için satın alınan binek otomobile ait KDV: {tl(b)}")
            ex.append("Faaliyeti otomobil kiralama olmayan işletmenin binek otomobil alımına ait KDV indirilemez.")
            wr_d.append(-b)
        elif t == "imha":
            b = r(rng, 20_000, 100_000, 10_000)
            lines.append(f"Son kullanma tarihi geçtiği için imha edilen mallara ait KDV: {tl(b)}")
            ex.append("Doğal afet dışındaki nedenlerle zayi/imha edilen mallara ait KDV indirilemez.")
            wr_d.append(-b)
        elif t == "sorumlu":
            b = r(rng, 20_000, 120_000, 10_000)
            ind += b
            lines.append(f"Yurt dışından alınan hizmet için bu dönem 2 No.lu beyannameyle beyan edilip ödenen KDV: {tl(b)}")
            ex.append("Sorumlu sıfatıyla beyan edilip ödenen KDV, ödendiği dönemde indirilir.")
            wr_d.append(b)
        elif t == "kur":
            b = r(rng, 100_000, 500_000, 50_000)
            lines.append(f"Döviz cinsinden alacakların dönem sonu değerlemesinden doğan kur farkı geliri: {tl(b)}")
            ex.append("Dönem sonu değerlemesinden doğan kur farkı KDV'nin konusuna girmez.")
            wr_d.append(-(b // 5))
        elif t == "ceza":
            b = r(rng, 10_000, 60_000, 10_000)
            lines.append(f"Gider yazılan ve KKEG niteliğinde olan bir harcamaya ait KDV: {tl(b)}")
            ex.append("Kanunen kabul edilmeyen giderlere ait KDV indirilemez.")
            wr_d.append(-b)
        else:
            b = r(rng, 20_000, 150_000, 10_000)
            ind += b
            lines.append(f"Önceki dönemden devreden KDV: {tl(b)}")
            ex.append("Önceki dönemden devreden KDV indirilir.")
            wr_d.append(b)
    fark = hes - ind
    if fark == 0:
        return None
    soru_devr = fark < 0
    ans = -fark if soru_devr else fark
    stem = (f"{ilgi(f)} Ekim 2026 dönemine ilişkin bilgiler aşağıdadır:\n\n{madde(lines)}\n\nBuna göre " +
            ("sonraki döneme devreden KDV kaç TL'dir?" if soru_devr else "Ekim 2026 dönemi için ödenecek KDV kaç TL'dir?"))
    sgn = -1 if soru_devr else 1
    wr = [ans + sgn * d for d in wr_d] + [ans + sgn * (wr_d[0] + wr_d[-1])]
    ex.append(f"İndirilecek KDV toplamı {fmt(ind)} TL; {'devreden' if soru_devr else 'ödenecek'} KDV {fmt(ans)} TL.")
    return soru(K, "İndirim ve iade", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), " ".join(ex),
                "2026/1, 2026/2: dönem KDV hesabı")


# ------------------------------------------------------------------ tevkifat
TEV = [("yapım işi", 4), ("ticari reklam hizmeti", 3), ("yük taşımacılığı hizmeti", 2),
       ("işgücü temin hizmeti", 9), ("temizlik hizmeti", 9), ("güvenlik hizmeti", 9),
       ("makine bakım-onarım hizmeti", 7), ("fason tekstil işi", 7), ("yemek servis hizmeti", 5),
       ("servis taşımacılığı hizmeti", 5), ("etüt, plan-proje ve danışmanlık hizmeti", 9)]


def g_tevkifat(rng, pos):
    f = firma(rng)
    ad, pay = rng.choice(TEV)
    B = r(rng, 100_000, 2_000_000, 100_000)
    kdv = B // 5
    tev = kdv * pay // 10
    v = rng.choice(["alici", "satici", "odeme", "sinir"])
    if v == "sinir":
        B = rng.choice([5_000, 6_000, 7_500, 8_000, 9_000])
        kdv = B // 5
        ans = 0
        stem = (f"KDV tevkifatı uygulamakla yükümlü {f}, KDV hariç bedeli {tl(B)} olan bir {ad} satın almıştır "
                f"(KDV oranı %20). 2026 yılında bu işlem için {f} tarafından sorumlu sıfatıyla beyan edilecek KDV kaç TL'dir?")
        wr = [kdv * pay // 10, kdv, kdv - kdv * pay // 10]
        ex = (f"KDV dahil bedel {fmt(B + kdv)} TL olup 2026 yılı sınırı olan 12.000 TL'yi aşmadığından kısmi tevkifat "
              f"uygulanmaz; sorumlu sıfatıyla beyan edilecek KDV yoktur.")
    elif v == "alici":
        ans = tev
        stem = (f"KDV tevkifatı uygulamakla yükümlü {f}, KDV hariç bedeli {tl(B)} olan bir {ad} satın almıştır "
                f"(KDV oranı %20). {f} tarafından sorumlu sıfatıyla beyan edilecek KDV kaç TL'dir?")
        wr = [kdv, kdv - tev, kdv * (10 - pay) // 10 if pay != 5 else kdv // 4, B * pay // 100]
        ex = f"Hesaplanan KDV {fmt(kdv)} TL; tevkifat oranı {pay}/10: {fmt(tev)} TL alıcı tarafından 2 No.lu beyannameyle beyan edilir."
    elif v == "satici":
        ans = kdv - tev
        stem = (f"KDV mükellefi bir firma, KDV tevkifatı uygulamakla yükümlü {f}'ye KDV hariç {tl(B)} bedelli {ad} "
                f"vermiştir (KDV oranı %20). Satıcının alıcıdan tahsil edeceği KDV kaç TL'dir?")
        wr = [kdv, tev, kdv * pay // 100 + kdv // 2, 0]
        ex = f"Hesaplanan {fmt(kdv)} TL KDV'nin {pay}/10'u ({fmt(tev)} TL) tevkif edilir; satıcı {fmt(ans)} TL tahsil eder."
    else:
        ans = B + kdv - tev
        stem = (f"KDV tevkifatı uygulamakla yükümlü {f}, KDV hariç bedeli {tl(B)} olan bir {ad} satın almıştır "
                f"(KDV oranı %20). {ilgi(f)} satıcıya ödeyeceği toplam tutar kaç TL'dir?")
        wr = [B + kdv, B, B + tev, B + kdv * pay // 100]
        ex = f"{fmt(B)} + ({fmt(kdv)} − {fmt(tev)}) = {fmt(ans)} TL. Tevkif edilen {fmt(tev)} TL'yi alıcı vergi dairesine öder."
    return soru(K, "Sorumluluk ve tevkifat", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "KDV tevkifatı (2026 sınırı 12.000 TL)")


# ------------------------------------------------------------------ matrah
def g_matrah(rng, pos):
    f = firma(rng)
    X = r(rng, 500_000, 3_000_000, 100_000)
    amb = r(rng, 10_000, 60_000, 5_000)
    nav = r(rng, 10_000, 80_000, 5_000)
    isk = r(rng, 20_000, 150_000, 10_000)
    vade = r(rng, 10_000, 100_000, 10_000) if rng.random() < 0.6 else 0
    otv = X * rng.choice([10, 20, 25]) // 100 if rng.random() < 0.4 else 0
    m = X + amb + nav - isk + vade + otv
    lines = [f"Malın satış bedeli: {tl(X)}", f"Satıcı tarafından yapılan ve bedele eklenen ambalaj gideri: {tl(amb)}",
             f"Satıcı tarafından yapılan ve bedele eklenen navlun gideri: {tl(nav)}",
             f"Faturada gösterilen ve ticari teamüllere uygun iskonto: {tl(isk)}"]
    if vade:
        lines.append(f"Ödemenin gecikmesi nedeniyle aynı dönemde tahsil edilen vade farkı: {tl(vade)}")
    if otv:
        lines.append(f"Teslim üzerinden hesaplanan özel tüketim vergisi: {tl(otv)}")
    stem = f"{ilgi(f)} bir mal teslimine ilişkin bilgiler aşağıdadır:\n\n{madde(lines)}\n\nBuna göre KDV matrahı kaç TL'dir?"
    wr = [m + 2 * isk, m - amb - nav, m - otv if otv else m + otv + X // 10, m - vade if vade else m + 50_000, X - isk]
    ex = ("Satıcının yaptığı ambalaj ve navlun giderleri, vade farkı ve ÖTV matraha dahildir; faturada gösterilen "
          f"iskonto matraha dahil değildir. Matrah {fmt(m)} TL.")
    return soru(K, "Matrah ve oran", "Hesaplama", stem, numeric_options(rng, m, wr, pos), ex,
                "2023/2, 2024/3: KDV matrahına dahil olan/olmayan unsurlar")


# ------------------------------------------------------------------ ihraç kaydıyla teslim
def g_ihrac(rng, pos):
    f = firma(rng)
    d = dt.date(2026, rng.randint(1, 8), rng.randint(2, 27))
    bas = ay_ekle(dt.date(d.year, d.month, 1), 1)
    son = ay_ekle(bas, 3) - dt.timedelta(days=1)
    wr = [ay_ekle(d, 3), son + dt.timedelta(days=1) + dt.timedelta(days=30), ay_ekle(d, 6), ay_ekle(son, -1),
          ay_ekle(bas, 6) - dt.timedelta(days=1), d + dt.timedelta(days=30)]
    stem = (f"İmalatçı {f}, {uzun_tarih(d)} tarihinde ihraç kaydıyla teslimde bulunmuştur. Malın en geç hangi tarihe "
            f"kadar ihraç edilmesi gerekir?")
    ex = ("İhraç kaydıyla teslim edilen mal, ihracatçıya teslim tarihini izleyen ay başından itibaren 3 ay içinde ihraç "
          f"edilmelidir: {uzun_tarih(bas)} + 3 ay → {uzun_tarih(son)}.")
    return soru(K, "İstisnalar", "Süre-oran", stem, tarih_options(rng, son, wr, pos), ex,
                "2026/1, 2026/2: ihraç kaydıyla teslim ve tecil-terkin")


# ------------------------------------------------------------------ ihracatta iade
def g_iade(rng, pos):
    f = firma(rng)
    X = r(rng, 1_000_000, 4_000_000, 500_000)
    Y = yuvarla(X * rng.uniform(0.08, 0.3), 10_000)
    Hc = r(rng, 0, 150_000, 10_000) if rng.random() < 0.5 else 0
    D = r(rng, 20_000, 100_000, 10_000)
    sinir = X // 5
    iade_ed = min(Y, sinir)
    gid = Y + D - Hc
    ans = min(iade_ed, gid)
    if ans <= 0:
        return None
    ic = (f"Aynı dönemde yurt içi teslimlerden {tl(Hc)} KDV hesaplanmış, yurt içi teslimler için {tl(D)} KDV "
          f"yüklenilmiştir." if Hc else f"Yurt içi teslimi bulunmayan şirket, genel giderleri için {tl(D)} KDV yüklenmiştir.")
    stem = (f"{f} Ekim 2026'da {tl(X)} tutarında mal ihracatı yapmış, ihraç edilen mallar için {tl(Y)} KDV yüklenmiştir. "
            f"{ic} Bu dönemde iade edilebilecek KDV kaç TL'dir? (Önceki dönemden devreden KDV yoktur.)")
    wr = [Y, sinir, Y + D, gid + Hc, Y - Hc]
    ex = (f"İade edilebilecek KDV, ihracat nedeniyle yüklenilen KDV ({fmt(Y)} TL) ile ihracat bedelinin %20'si "
          f"({fmt(sinir)} TL) karşılaştırılarak bulunur: {fmt(iade_ed)} TL. İndirimle giderilemeyen KDV "
          f"{fmt(Y + D)} − {fmt(Hc)} = {fmt(gid)} TL'dir; iade edilecek tutar bu ikisinin küçüğü: {fmt(ans)} TL.")
    return soru(K, "İndirim ve iade", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2025/1: ihracat istisnası ve iade")


# ------------------------------------------------------------------ vade farkı
def g_vade(rng, pos):
    f = firma(rng)
    oran = rng.choice([1, 10, 20])
    mal = {1: "ekmek ve un", 10: "tekstil ürünü", 20: "elektronik eşya"}[oran]
    V = r(rng, 20_000, 200_000, 10_000)
    ans = V * oran // 100
    stem = (f"{f}, %{oran} KDV oranına tabi {mal} teslimine ilişkin olarak sonradan {tl(V)} vade farkı tahsil etmiştir. "
            f"Vade farkı için hesaplanacak KDV kaç TL'dir?")
    wr = [V // 5, V // 10, V // 100, 0, V * 8 // 100]
    ex = f"Vade farkı, asıl işlemin tabi olduğu oran (%{oran}) üzerinden vergilendirilir: {fmt(ans)} TL."
    return soru(K, "Matrah ve oran", "Hesaplama", stem, numeric_options(rng, ans, [w for w in wr if w != ans], pos), ex,
                "Vade farkı ve oran")


# ------------------------------------------------------------------ ithalat
def g_ithalat(rng, pos):
    f = firma(rng)
    C = r(rng, 1_000_000, 4_000_000, 500_000)
    G = C * rng.choice([5, 10, 20]) // 100
    Dh = r(rng, 10_000, 100_000, 10_000)
    m = C + G + Dh
    v = rng.random() < 0.5
    ans = m // 5 if v else m
    stem = (f"{f}, gümrük vergisi matrahı (CIF değeri) {tl(C)} olan bir makineyi ithal etmiştir. İthalat sırasında "
            f"{tl(G)} gümrük vergisi ve {tl(Dh)} diğer vergi ve harçlar ödenmiştir. " +
            ("KDV oranı %20 olduğuna göre ithalde ödenecek KDV kaç TL'dir?" if v else "Buna göre ithalde KDV matrahı kaç TL'dir?"))
    wr = [C, C + G, C + Dh, m + C // 10] if not v else [C // 5, (C + G) // 5, (C + Dh) // 5, m // 10]
    ex = (f"İthalde KDV matrahı: gümrük vergisi matrahı + gümrük vergisi + ithalde ödenen diğer vergi ve harçlar = "
          f"{fmt(m)} TL." + (f" KDV %20: {fmt(m // 5)} TL." if v else ""))
    return soru(K, "Matrah ve oran", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex, "İthalde KDV matrahı")


# ------------------------------------------------------------------ beyan tarihi
def g_beyan(rng, pos):
    f = firma(rng)
    ay = rng.randint(1, 11)
    d = dt.date(2026, ay + 1, 28) if ay < 12 else None
    if not d or not is_gunu(d):
        return None
    from core import AYLAR
    stem = f"{ilgi(f)} {AYLAR[ay - 1]} 2026 dönemine ait 1 No.lu KDV beyannamesini vermesi gereken son gün hangisidir?"
    wr = [dt.date(2026, ay + 1, 26), dt.date(2026, ay + 1, 24), dt.date(2026, ay + 1, 15), dt.date(2026, ay + 1, 20),
          ay_ekle(dt.date(2026, ay + 1, 1), 1) - dt.timedelta(days=1), dt.date(2026, ay + 1, 17)]
    ex = "1 No.lu KDV beyannamesi vergilendirme dönemini izleyen ayın 28'i akşamına kadar verilir; vergi aynı sürede ödenir."
    return soru(K, "Mükellefiyet, beyan ve ödeme", "Süre-oran", stem, tarih_options(rng, d, wr, pos), ex,
                "KDV beyan ve ödeme süresi")


GENS = [(g_odenecek, 12), (g_tevkifat, 8), (g_matrah, 8), (g_ihrac, 5), (g_iade, 4), (g_vade, 4),
        (g_ithalat, 5), (g_beyan, 4)]
