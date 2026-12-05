"""Çok adımlı, klasik sınav yapısındaki zor hesap soruları (test formatına uyarlanmış)."""
from core import *
from c_gvk import kisi, ilgi, madde, H25
from c_kvk import tarih_options, sirket
import datetime as dt

TARIFE25 = ("2025 tarifesi (ücret dışı gelirler): 800.000 TL'den fazlasının 800.000 TL'si için 185.000 TL, fazlası %35; "
            "4.300.000 TL'den fazlasının 4.300.000 TL'si için 1.410.000 TL, fazlası %40.")
HADLER25 = ("2025 hadleri: ikinci işveren sınırı ve 86/1-c sınırı 330.000 TL, 86/1-d sınırı 18.000 TL, konut kira "
            "istisnası 47.000 TL, değer artışı istisnası 120.000 TL.")


def u(rng, a, b):
    return rng.uniform(a, b)


# =================================================================== GVK: ödenecek gelir vergisi zinciri
def _gv_hesap(P, err=frozenset()):
    """P: parametre sözlüğü. err: uygulanacak hata modelleri. Sonuç: (ödenecek, ara değerler)."""
    K, R, Hk, M, E, A, D = P["K"], P["R"], P["H"], P["M"], P["E"], P["A"], P["D"]
    gel = 0
    if "havuz_ayri" in err:
        d1k, d1r = K // 2 > 330_000, R > 330_000
    else:
        d1k = d1r = (K // 2 + R) > 330_000
    kp = (K if "kp_tam" in err else K // 2) if (K and d1k) else 0
    gel += kp
    gm_oran = 100 if "gotursuz" in err else 85
    rk = R * gm_oran // 100 if (R and d1r) else 0
    gel += rk
    if Hk:
        hh = Hk - 47_000 if "konut_ist" in err else Hk
        gel += hh * gm_oran // 100
    if "mevduat" in err:
        gel += M
    if E + A > 18_000:
        gel += (E + A - 18_000) if "euro_ist" in err else (E + A)
    if D:
        gel += D if "deger_ist_yok" in err else D - 120_000
    T = P["T"]
    if P["tip"] == "ticari":
        T_kaz = P["T_ver"] + (0 if "bes_gider" in err else P["bes"])
    else:
        bk = P["N"] if "brut_yok" in err else P["Bk"]
        T_kaz = P["X1"] + bk - (P["G"] - (0 if "ceza_gider" in err else P["C"]))
    BEG = gel + T_kaz
    sc = P["sc"]
    if sc == "S1":
        ind = (P["B1"] if "limitsiz" in err else min(P["B1"], BEG * 5 // 100)) + P["B2"]
    elif sc == "S2":
        ind = (P["E1"] + P["E2"]) if "limitsiz" in err else min(P["E1"], BEG // 10)
    elif sc == "S3":
        ind = P["B1"] + P["E1"] + (P["E2"] if "limitsiz" in err else 0)
    else:
        ind = P["B2"]
    m = BEG - ind
    vergi = tarife(m, 2025)
    mah = 0
    if K and d1k:
        mah += K * (75 if "kp_yarim" in err else 150) // 1000
    if R and d1r:
        mah += R // 5
    if P["tip"] == "serbest" and "brut_yok" not in err:
        mah += P["Bk"] // 5
    if "gecici_yok" not in err:
        mah += P["Gv"]
    return vergi - mah, dict(BEG=BEG, ind=ind, m=m, vergi=vergi, mah=mah, kp=kp, rk=rk, T=T_kaz)


def g_gv_odenecek(rng, pos):
    p = kisi(rng)
    P = dict(tip=rng.choice(["ticari", "ticari", "serbest"]))
    P["K"] = rng.choice([0, 0, 400_000, 600_000, 800_000, 1_000_000, 1_200_000])
    P["R"] = rng.choice([0, 0, 200_000, 400_000, 600_000])
    P["H"] = rng.choice([0, 120_000, 180_000, 240_000, 300_000])
    P["M"] = rng.choice([0, 100_000, 150_000, 250_000])
    P["E"] = rng.choice([0, 0, 12_000, 24_000, 30_000, 40_000])
    P["A"] = rng.choice([8_000, 10_000]) if P["E"] == 12_000 else (rng.choice([0, 8_000]) if P["E"] else 0)
    P["D"] = rng.choice([0, 0, 0, 320_000, 420_000])
    if not (P["K"] or P["R"] or P["H"]):
        return None
    if (P["K"] or P["R"]) and abs(P["K"] // 2 + P["R"] - 330_000) < 40_000:
        return None
    if P["E"] and P["E"] + P["A"] == 18_000:
        return None
    base, info = _gv_hesap({**P, "T": 0, "T_ver": 0, "bes": 0, "X1": 0, "Bk": 0, "N": 0, "G": 0, "C": 0,
                            "sc": "S4", "B2": 0, "Gv": 0})
    diger = info["BEG"]
    sc = rng.choice(["S1", "S2", "S3", "S4"])
    adim = 2_000_000 if sc == "S1" else 1_000_000
    alt = ((diger + 400_000) // adim + 1) * adim
    if alt > 8_000_000:
        return None
    BEG = rng.choice([x for x in range(alt, 8_000_001, adim)][:3])
    T = BEG - diger
    P["sc"] = sc
    if sc == "S1":
        P["B1"] = BEG // 20 + rng.choice([50_000, 100_000, 150_000])
        P["B2"] = rng.choice([100_000, 200_000])
    elif sc == "S2":
        P["E1"] = BEG // 10 + rng.choice([50_000, 100_000])
        P["E2"] = rng.choice([60_000, 80_000, 120_000])
    elif sc == "S3":
        P["B1"] = rng.choice([x for x in (100_000, 200_000) if x < BEG // 20] or [0])
        P["E1"] = rng.choice([100_000, 200_000])
        P["E2"] = rng.choice([50_000, 90_000])
        if not P["B1"] or P["E1"] >= BEG // 10:
            return None
    else:
        P["B2"] = rng.choice([100_000, 200_000, 300_000])
    P["T"] = T
    if P["tip"] == "ticari":
        P["bes"] = rng.choice([0, 0, 60_000, 100_000])
        P["T_ver"] = T - P["bes"]
        if P["T_ver"] < 300_000:
            return None
    else:
        P["Bk"] = r(rng, 500_000, 1_500_000, 500_000)
        P["N"] = P["Bk"] * 4 // 5
        P["G"] = r(rng, 400_000, 900_000, 100_000)
        P["C"] = rng.choice([20_000, 30_000, 50_000])
        P["X1"] = T - P["Bk"] + (P["G"] - P["C"])
        if P["X1"] < 200_000:
            return None
    P["Gv"] = 0
    ode0, info = _gv_hesap(P)
    P["Gv"] = yuvarla(info["vergi"] * u(rng, 0.15, 0.4), 10_000)
    ode, info = _gv_hesap(P)
    if ode == 0 or info["m"] != BEG - info["ind"]:
        return None
    iade = ode < 0
    ans = abs(ode)
    errs = ["kp_yarim", "kp_tam", "havuz_ayri", "mevduat", "konut_ist", "gotursuz", "euro_ist", "deger_ist_yok",
            "limitsiz", "gecici_yok", "bes_gider", "brut_yok", "ceza_gider"]
    wr = []
    for e in errs:
        w, _ = _gv_hesap(P, frozenset([e]))
        if w != ode:
            wr.append(abs(w))
    wr.append(info["vergi"])
    # ---- metin
    L = []
    if P["tip"] == "ticari":
        L.append(f"İşletme hesabı esasına göre tespit edilen ticari kazanç: {tl(P['T_ver'])}" +
                 (f" (gider olarak kaydedilen {tl(P['bes'])} bireysel emeklilik katkı payı düşülmüş tutardır)"
                  if P["bes"] else ""))
    else:
        L.append(f"Gerçek kişi müvekkillerinden tahsil edilen ücretler: {tl(P['X1'])}")
        L.append(f"Kurum müvekkillerinden %20 stopaj kesildikten sonra eline geçen net ücretler: {tl(P['N'])}")
        L.append(f"Mesleki giderler: {tl(P['G'])} (içinde {tl(P['C'])} vergi ziyaı cezası vardır)")
    if P["K"]:
        L.append(f"Tam mükellef anonim şirketten alınan kâr payı (brüt, %15 stopajlı): {tl(P['K'])}")
    if P["R"]:
        L.append(f"Kiracısı şirket olan işyerinden alınan brüt kira (%20 stopajlı): {tl(P['R'])}")
    if P["H"]:
        L.append(f"Konut olarak kiraya verilen daireden tahsil edilen kira: {tl(P['H'])}")
    if P["M"]:
        L.append(f"Mevduat faizi (stopajlı): {tl(P['M'])}")
    if P["E"]:
        L.append(f"Tevkifata tabi olmayan Eurobond faizi: {tl(P['E'])}")
    if P["A"]:
        L.append(f"Bir arkadaşına verdiği borç için tahsil ettiği faiz: {tl(P['A'])}")
    if P["D"]:
        L.append(f"3 yıl önce aldığı konutun satışından doğan, maliyeti endekslenerek hesaplanmış kazanç: {tl(P['D'])}")
    sc_t = {"S1": f"bir belediyeye {tl(P.get('B1', 0))} nakdi bağış ve AFAD aracılığıyla {tl(P.get('B2', 0))} bağış yapmıştır.",
            "S2": f"Türkiye'de {tl(P.get('E1', 0))} belgeli eğitim-sağlık harcaması, yurt dışında {tl(P.get('E2', 0))} tedavi harcaması yapmıştır.",
            "S3": f"bir belediyeye {tl(P.get('B1', 0))} bağış yapmış, Türkiye'de {tl(P.get('E1', 0))} ve yurt dışında {tl(P.get('E2', 0))} belgeli eğitim-sağlık harcaması yapmıştır.",
            "S4": f"AFAD aracılığıyla {tl(P.get('B2', 0))} nakdi bağış yapmıştır."}[sc]
    unvan = "Serbest meslek erbabı avukat " if P["tip"] == "serbest" else "Ticari kazanç sahibi "
    stem = (f"{unvan}{ilgi(p)} 2025 yılına ilişkin bilgiler aşağıdadır:\n\n{madde(L)}\n\n{p} ayrıca {sc_t} "
            f"Yıl içinde {tl(P['Gv'])} geçici vergi ödemiştir. " +
            ("Gayrimenkul sermaye iradında götürü gider usulü seçilmiştir. " if (P["R"] or P["H"]) else "") +
            f"İndirim sınırları, indirimlerden önceki beyan edilen gelir üzerinden hesaplanır.\n\n"
            f"Buna göre {ilgi(p)} 2025 yılı için " + ("iade alacağı" if iade else "ödemesi gereken") +
            f" gelir vergisi kaç TL'dir?\n\n({TARIFE25}" + (f" {HADLER25})" if rng.random() < 0.4 else ")"))
    ex = []
    if P["tip"] == "ticari":
        ex.append(f"Ticari kazanç {fmt(info['T'])} TL" + (" (BES katkı payı gider yazılamaz, eklenir)" if P["bes"] else "") + ".")
    else:
        ex.append(f"Kurumlardan alınan net {fmt(P['N'])} TL brüte çevrilir: {fmt(P['Bk'])} TL; vergi cezası gider "
                  f"yazılamaz. Serbest meslek kazancı {fmt(info['T'])} TL.")
    if P["K"] or P["R"]:
        hv = P["K"] // 2 + P["R"]
        neler = ("Kâr payının istisna sonrası yarısı ile stopajlı işyeri kirasının toplamı" if (P["K"] and P["R"]) else
                 "Kâr payının istisna sonrası yarısı" if P["K"] else "Stopajlı işyeri kirası")
        ex.append(f"{neler} {fmt(hv)} TL; " + ("330.000 TL'yi aştığı için beyan edilir" if hv > 330_000 else
                                                 "330.000 TL'yi aşmadığı için beyan edilmez ve stopajı mahsup edilmez") + ".")
    if P["H"]:
        ex.append("Ticari/mesleki kazanç beyan edildiğinden konut kira istisnası uygulanmaz.")
    if P["M"]:
        ex.append("Mevduat faizi beyan edilmez.")
    if P["E"]:
        ex.append(f"Tevkifatsız faizler toplamı {fmt(P['E'] + P['A'])} TL; " +
                  ("18.000 TL'yi aştığından tamamı beyan edilir." if P["E"] + P["A"] > 18_000 else "18.000 TL'yi aşmadığından beyan edilmez."))
    if P["D"]:
        ex.append(f"Değer artışı kazancından 120.000 TL istisna düşülür.")
    ex.append(f"Beyan edilen gelir {fmt(info['BEG'])} TL; indirimler {fmt(info['ind'])} TL; matrah {fmt(info['m'])} TL; "
              f"hesaplanan vergi {fmt(info['vergi'])} TL. Mahsuplar (kâr payı stopajının tamamı, işyeri kira ve serbest "
              f"meslek stopajları, geçici vergi) {fmt(info['mah'])} TL. Sonuç: {fmt(ans)} TL " + ("iade." if iade else "ödenecek."))
    return soru("GVK", "Yıllık beyan (karma)", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), " ".join(ex),
                "2023/2–2025/3 klasik: beyan, matrah, vergi ve mahsup zinciri")


# =================================================================== GVK: değer artışı (birden çok satış)
def g_deger_zor(rng, pos):
    p = kisi(rng)
    A1 = r(rng, 1_000_000, 3_000_000, 1_000_000)
    o1 = rng.choice([50, 60, 80, 100])
    S1 = A1 * (100 + o1) // 100 + r(rng, 300_000, 900_000, 100_000)
    A2 = r(rng, 1_000_000, 2_000_000, 500_000)
    o2 = rng.choice([4, 6, 8])
    S2 = A2 + r(rng, 200_000, 600_000, 100_000)
    MA = r(rng, 1_000_000, 3_000_000, 500_000)
    Y5 = r(rng, 1_000_000, 2_000_000, 500_000)
    k1 = S1 - A1 * (100 + o1) // 100
    k2 = S2 - A2
    ans = k1 + k2 - 120_000
    L = [f"2023'te {tl(A1)}'ye aldığı konutu 2025'te {tl(S1)}'ye satmıştır (iktisap–satış arası Yİ-ÜFE artışı %{o1}).",
         f"2024'te {tl(A2)}'ye aldığı ikinci konutu 2025'te {tl(S2)}'ye satmıştır (Yİ-ÜFE artışı %{o2}).",
         f"2021'de babasından miras kalan arsayı 2025'te {tl(MA * 2)}'ye satmıştır (intikal değeri {tl(MA)}).",
         f"2018'de {tl(Y5)}'ye aldığı daireyi 2025'te {tl(Y5 * 3)}'ye satmıştır."]
    rng.shuffle(L)
    stem = (f"{ilgi(p)} 2025 yılındaki satışları aşağıdadır:\n\n{madde(L)}\n\nDeğer artışı kazancı istisnası 2025 için "
            f"120.000 TL'dir. Buna göre beyan edilmesi gereken değer artışı kazancı toplamı kaç TL'dir?")
    wr = [k1 + k2, (S1 - A1) + k2 - 120_000, k1 + (S2 - A2 * (100 + o2) // 100) - 120_000, k1 + k2 + MA - 120_000,
          k1 + k2 + 2 * Y5 - 120_000, k1 + k2 - 240_000, k1 - 120_000]
    ex = (f"Birinci konut: Yİ-ÜFE artışı %10'u aştığından maliyet endekslenir; kazanç {fmt(S1)} − {fmt(A1 * (100 + o1) // 100)} "
          f"= {fmt(k1)} TL. İkinci konut: artış %10'un altında, endeksleme yok; kazanç {fmt(k2)} TL. Miras yoluyla edinilen "
          f"arsa ve 5 yıldan uzun süre elde tutulan daire değer artışı kapsamında değildir. İstisna yıllık toplama bir kez "
          f"uygulanır: {fmt(k1 + k2)} − 120.000 = {fmt(ans)} TL.")
    return soru("GVK", "Değer artışı kazancı", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2025/2–2025/3: değer artışı, miras satışları, endeksleme")


# =================================================================== KVK: ödenecek kurumlar vergisi zinciri
def _kv_hesap(P, err=frozenset()):
    kk = P["kkeg_ver"]
    if "kkeg_unut" in err:
        kk -= P["kv_gider"]
    kk += P["binek"] * (70 if "binek70" in err else 30) // 100
    if P["os"]:
        E = P["E2"] if "os_son" in err else P["E"]
        kk += P["F"] * max(0, P["B"] - 3 * E) // P["B"]
    if P["fgk"]:
        kk += P["F2"] * (P["Y"] - P["O"]) // P["Y"] // (1 if "fgk_tam" in err else 10)
    ist = P["I"] + P["em"]
    if "em_yok" in err:
        ist -= P["em"]
    ist += P["S"] if "s_tam" in err else (0 if "s_yok" in err else P["S"] * 3 // 4)
    if "mev_ist" in err:
        ist += P["mev"]
    kaz = P["P"] + kk - ist
    zar = P["z21"] + (P["z20"] if "z20" in err else 0) + (P["zg"] if "zg" in err else 0)
    kkz = kaz - zar
    ind = (P["B1"] if "limitsiz" in err else min(P["B1"], kkz // 20)) if P["B1"] else 0
    m = kkz - ind
    kv = m // 4
    mah = (0 if "gecici_yok" in err else P["gec"]) + (0 if "stopaj_yok" in err else P["mev_st"])
    if P["yd"]:
        mah += P["yd_v"] if "yd_sinirsiz" in err else min(P["yd_v"], P["yd"] // 4)
    return kv - mah, dict(kkeg=kk, ist=ist, kaz=kaz, kkz=kkz, ind=ind, m=m, kv=kv, mah=mah)


def g_kv_odenecek(rng, pos):
    s = sirket(rng)
    P = {}
    P["kv_gider"] = rng.choice([0, 200_000, 300_000, 500_000])
    vzc = rng.choice([0, 40_000, 60_000, 100_000])
    mtv = rng.choice([0, 20_000, 30_000])
    P["kkeg_ver"] = P["kv_gider"] + vzc + mtv
    P["binek"] = rng.choice([0, 100_000, 200_000])
    hes = rng.choice(["os", "fgk", "yok"])
    P["os"] = hes == "os"
    P["fgk"] = hes == "fgk"
    if P["os"]:
        P["E"] = rng.choice([1_000_000, 2_000_000])
        P["E2"] = P["E"] * 2
        P["B"] = P["E"] * rng.choice([4, 5, 6])
        P["F"] = P["B"] * rng.choice([30, 40, 50]) // 100
    if P["fgk"]:
        P["Y"] = rng.choice([10_000_000, 20_000_000])
        P["O"] = P["Y"] * rng.choice([40, 50, 60]) // 100
        P["F2"] = r(rng, 1_000_000, 3_000_000, 500_000)
    P["I"] = rng.choice([0, 300_000, 500_000, 800_000])
    P["S"] = rng.choice([0, 0, 400_000, 800_000, 1_200_000])
    P["em"] = rng.choice([0, 0, 500_000, 1_000_000])
    P["mev"] = rng.choice([0, 0, 200_000, 400_000])
    P["mev_st"] = P["mev"] * 15 // 100
    P["z21"] = rng.choice([0, 300_000, 500_000])
    P["z20"] = rng.choice([0, 0, 400_000])
    P["zg"] = rng.choice([0, 0, 200_000])
    P["yd"] = rng.choice([0, 0, 400_000, 800_000])
    P["yd_v"] = (P["yd"] // 4 + rng.choice([-40_000, 40_000, 60_000])) if P["yd"] else 0
    bag = rng.random() < 0.45
    # kurum kazancını (zarar sonrası) yuvarlak seçip ticari kârı buna göre kur
    tmp = {**P, "P": 0, "B1": 0, "gec": 0}
    _, i0 = _kv_hesap(tmp)
    kkz = r(rng, 4_000_000, 12_000_000, 1_000_000 if bag else 500_000)
    P["P"] = kkz - i0["kkz"]
    if P["P"] < 2_000_000:
        return None
    P["B1"] = (kkz // 20 + rng.choice([50_000, 100_000])) if bag else 0
    P["gec"] = 0
    _, i1 = _kv_hesap(P)
    P["gec"] = yuvarla(i1["kv"] * u(rng, 0.3, 0.6), 10_000)
    ode, info = _kv_hesap(P)
    akv = (P["P"] + info["kkeg"]) // 10
    if info["kv"] < akv * 1.1 or ode <= 0:
        return None
    errs = ["kkeg_unut", "binek70", "os_son", "fgk_tam", "em_yok", "s_tam", "s_yok", "mev_ist", "z20", "zg",
            "limitsiz", "gecici_yok", "stopaj_yok", "yd_sinirsiz"]
    wr = []
    for e in errs:
        w, _ = _kv_hesap(P, frozenset([e]))
        if w != ode and w > 0:
            wr.append(w)
    wr.append(info["kv"])
    L = [f"Ticari bilanço kârı: {tl(P['P'])}"]
    gid = []
    if P["kv_gider"]:
        gid.append(f"kurumlar vergisi {tl(P['kv_gider'])}")
    if vzc:
        gid.append(f"vergi ziyaı cezası {tl(vzc)}")
    if mtv:
        gid.append(f"binek otomobillerin MTV'si {tl(mtv)}")
    if P["binek"]:
        gid.append(f"binek otomobillerin akaryakıt ve bakım giderleri {tl(P['binek'])}")
    if gid:
        L.append("Gider yazılan kalemler arasında: " + ", ".join(gid))
    if P["os"]:
        L.append(f"Dönem başı öz sermaye {tl(P['E'])}, dönem sonu öz sermaye {tl(P['E2'])}; %70 ortaktan (banka değildir) "
                 f"yıl boyunca kullanılan borç {tl(P['B'])}, bu borç için gider yazılan faiz {tl(P['F'])}")
    if P["fgk"]:
        L.append(f"Yıl sonu yabancı kaynaklar {tl(P['Y'])}, öz kaynaklar {tl(P['O'])}; gider yazılan finansman giderleri "
                 f"(yatırım maliyetine eklenen yoktur) {tl(P['F2'])}")
    if P["I"]:
        L.append(f"Kâr içinde tam mükellef kurumdan alınan kâr payı: {tl(P['I'])}")
    if P["S"]:
        L.append(f"Kâr içinde 3 yıldır elde tutulan iştirak hissesinin satış kazancı (istisna şartları sağlanmıştır): {tl(P['S'])}")
    if P["em"]:
        L.append(f"Kâr içinde emisyon primi kazancı: {tl(P['em'])}")
    if P["mev"]:
        L.append(f"Kâr içinde mevduat faizi {tl(P['mev'])}; kesilen stopaj {tl(P['mev_st'])}")
    if P["yd"]:
        L.append(f"Kâr içinde yurt dışı şubeden elde edilen ve istisna şartlarını taşımayan kazanç {tl(P['yd'])}; bu kazanç "
                 f"için yurt dışında ödenen vergi {tl(P['yd_v'])}")
    zl = []
    if P["z21"]:
        zl.append(f"2021 yılı {tl(P['z21'])}")
    if P["z20"]:
        zl.append(f"2020 yılı {tl(P['z20'])}")
    if P["zg"]:
        zl.append(f"2023 yılı beyannamesinde gösterilmemiş {tl(P['zg'])}")
    if zl:
        L.append("Devreden geçmiş yıl zararları: " + ", ".join(zl))
    if P["B1"]:
        L.append(f"Belediyeye yapılan nakdi bağış: {tl(P['B1'])}")
    L.append(f"Yıl içinde ödenen geçici vergi: {tl(P['gec'])}")
    stem = (f"{s}'nin 2026 hesap dönemine ilişkin bilgiler aşağıdadır:\n\n{madde(L)}\n\nBuna göre şirketin 2026 yılı için "
            f"ödemesi gereken kurumlar vergisi kaç TL'dir? (Kurumlar vergisi oranı %25'tir.)")
    ek = []
    if P["binek"]:
        ek.append("binek giderlerinin %30'u")
    if P["os"]:
        ek.append(f"örtülü sermaye faizi: {fmt(P['F'])} × ({fmt(P['B'])} − 3 × {fmt(P['E'])}) / {fmt(P['B'])}, dönem başı "
                  f"öz sermaye esas alınır")
    if P["fgk"]:
        ek.append("FGK: finansman giderinin, yabancı kaynağın öz kaynağı aşan kısmına isabet eden payının %10'u")
    ex = [f"KKEG toplamı {fmt(info['kkeg'])} TL" + (f" ({'; '.join(ek)})" if ek else "") + "."]
    ex.append(f"İstisnalar {fmt(info['ist'])} TL (iştirak kazancı, hisse satış kazancının %75'i, emisyon primi; mevduat "
              f"faizi ve yurt dışı şube kazancı istisna değildir).")
    zt = []
    if P["z21"]:
        zt.append("2021 zararı indirilir (2026 son yılıdır)")
    if P["z20"]:
        zt.append("2020 zararının 5 yıllık süresi dolmuştur")
    if P["zg"]:
        zt.append("beyannamede gösterilmeyen zarar indirilemez")
    if zt:
        ex.append("; ".join(zt).capitalize() + ".")
    if P["B1"]:
        ex.append(f"Bağış, kurum kazancının %5'i ({fmt(info['kkz'] // 20)} TL) ile sınırlıdır.")
    ex.append(f"Matrah {fmt(info['m'])} TL, kurumlar vergisi {fmt(info['kv'])} TL (AKV {fmt(akv)} TL'den yüksek). Mahsuplar "
              f"(geçici vergi, stopaj" + (", yurt dışı vergi en çok o kazancın %25'i" if P["yd"] else "") +
              f") {fmt(info['mah'])} TL. Ödenecek {fmt(ode)} TL.")
    return soru("KVK", "Kurum kazancı ve KKEG", "Hesaplama", stem, numeric_options(rng, ode, wr, pos), " ".join(ex),
                "2025/1, 2026/1–2: KV matrahı, KKEG, istisna, zarar ve mahsup zinciri")


# =================================================================== KDV: aylık beyan
def _kdv_hesap(P, err=frozenset()):
    o = 18 if "eski_oran" in err else 20
    hes = P["S1"] * o // 100 + P["S2"] // 10 + P["S3"] // 100
    tk = P["T1"] * o // 100
    hes += tk if "tevkif_dahil" in err else tk * (10 - P["tp"]) // 10
    if "ihracat_kdv" in err:
        hes += P["Ex"] * o // 100
    ind = (P["A1"] - (0 if "binek_ind" in err else P["Bn"])) * o // 100
    ind += 0 if "sorumlu_yok" in err else P["Y"] * o // 100
    ind += P["C"] * o // 100 // (10 if "tem_onda" in err else 1)
    ind += 0 if "devr_yok" in err else P["Dv"]
    return hes - ind, dict(hes=hes, ind=ind)


def g_kdv_ay(rng, pos):
    f = f"({rng.choice(list('ABCDEFGHKLMNPRST'))}) AŞ"
    P = dict(S1=r(rng, 2_000_000, 6_000_000, 500_000), S2=rng.choice([0, 500_000, 1_000_000]),
             S3=rng.choice([0, 0, 1_000_000, 2_000_000]), T1=rng.choice([0, 1_000_000, 1_500_000, 2_000_000]),
             Ex=rng.choice([0, 1_000_000, 3_000_000]), A1=r(rng, 1_500_000, 4_000_000, 500_000),
             Bn=rng.choice([0, 500_000, 1_000_000]), Y=rng.choice([0, 200_000, 300_000, 500_000]),
             C=rng.choice([0, 100_000, 200_000, 300_000]), Dv=rng.choice([0, 50_000, 120_000, 200_000]))
    P["tp"] = rng.choice([4, 9]) if P["T1"] else 0
    if P["Bn"] >= P["A1"]:
        return None
    ode, info = _kdv_hesap(P)
    if ode == 0:
        return None
    errs = ["eski_oran", "tevkif_dahil", "ihracat_kdv", "binek_ind", "sorumlu_yok", "tem_onda", "devr_yok"]
    wr = []
    for e in errs:
        w, _ = _kdv_hesap(P, frozenset([e]))
        if w != ode:
            wr.append(abs(w))
    ad = {4: "yapım işi", 9: "işgücü temin hizmeti"}.get(P["tp"], "")
    L = [f"KDV hariç yurt içi teslimler: %20 oranlı {tl(P['S1'])}" + (f", %10 oranlı {tl(P['S2'])}" if P["S2"] else "") +
         (f", %1 oranlı {tl(P['S3'])}" if P["S3"] else "")]
    if P["T1"]:
        L.append(f"Tevkifata tabi bir kamu kurumuna verilen {ad} bedeli (KDV hariç): {tl(P['T1'])} (tevkifat oranı {P['tp']}/10)")
    if P["Ex"]:
        L.append(f"Gümrük beyannamesi Ekim ayında kapanan mal ihracatı: {tl(P['Ex'])}")
    L.append(f"KDV hariç mal ve hizmet alışları: {tl(P['A1'])}" +
             (f" (bunun {tl(P['Bn'])}'si genel müdürün kullanımı için alınan binek otomobildir)" if P["Bn"] else ""))
    if P["Y"]:
        L.append(f"Yurt dışındaki bir firmadan alınan danışmanlık hizmeti bedeli: {tl(P['Y'])} (KDV 2 No.lu beyannameyle "
                 f"beyan edilip 1 No.lu beyannameden önce ödenmiştir)")
    if P["C"]:
        L.append(f"Temizlik firmasından alınan hizmet bedeli (KDV hariç): {tl(P['C'])} (9/10 tevkifat uygulanmıştır)")
    if P["Dv"]:
        L.append(f"Eylül döneminden devreden KDV: {tl(P['Dv'])}")
    iade = ode < 0
    stem = (f"{f}'nin Ekim 2026 dönemine ilişkin bilgileri aşağıdadır (genel oran %20):\n\n{madde(L)}\n\nBuna göre şirketin "
            f"Ekim 2026 dönemi 1 No.lu KDV beyannamesine göre " +
            ("sonraki döneme devreden KDV" if iade else "ödenecek KDV") + " kaç TL'dir?")
    ans = abs(ode)
    ex = (f"Hesaplanan KDV {fmt(info['hes'])} TL (tevkifatlı satışta satıcı yalnızca tevkif edilmeyen kısmı beyan eder; "
          f"ihracat istisnadır). İndirilecek KDV {fmt(info['ind'])} TL: binek otomobil KDV'si indirilemez; sorumlu "
          f"sıfatıyla ödenen KDV ile tevkifatlı alımda satıcıya ödenen ve sorumlu sıfatıyla beyan edilen KDV'nin tamamı "
          f"indirilir; devreden KDV eklenir. Sonuç: {fmt(ans)} TL " + ("devreder." if iade else "ödenir."))
    return soru("KDV", "İndirim ve iade", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2026/1–2026/2: dönem KDV hesabı (sorumluluk, tevkifat, indirim)")


def g_kdv_iade_dag(rng, pos):
    f = f"({rng.choice(list('ABCDEFGHKLMNPRST'))}) AŞ"
    oran = rng.choice([(3, 1), (1, 1), (4, 1), (3, 2)])
    birim = rng.choice([500_000, 1_000_000])
    Ex, Dm = oran[0] * birim, oran[1] * birim
    pay = (Ex, Ex + Dm)
    Y1 = r(rng, 100_000, 400_000, 50_000)
    G = (Ex + Dm) * rng.choice([4, 6, 8]) // 100
    if G * pay[0] % pay[1]:
        return None
    Gi = G * pay[0] // pay[1]
    Yic = r(rng, 50_000, 200_000, 50_000)
    H = Dm // 5
    ihr_yuk = Y1 + Gi
    sinir = Ex // 5
    iade_ed = min(ihr_yuk, sinir)
    gid = Y1 + G + Yic - H
    ans = min(iade_ed, gid)
    if ans <= 0:
        return None
    stem = (f"{f}'nin Ekim 2026 dönemine ilişkin bilgileri şöyledir: mal ihracatı {tl(Ex)}, KDV hariç yurt içi teslimler "
            f"{tl(Dm)} (%20). İhraç edilen mallar için doğrudan yüklenilen KDV {tl(Y1)}, yurt içi teslimler için doğrudan "
            f"yüklenilen KDV {tl(Yic)}, ortak genel giderler için yüklenilen KDV {tl(G)}'dir. Genel giderler hasılat oranında "
            f"dağıtılır; önceki dönemden devreden KDV yoktur. Bu dönem iade edilebilecek KDV kaç TL'dir?")
    wr = [Y1 + G, Y1, min(Y1 + G, sinir), gid, sinir, Y1 + G * Dm // (Ex + Dm)]
    ex = (f"Genel giderlerin ihracata düşen payı {fmt(G)} × {fmt(Ex)}/{fmt(Ex + Dm)} = {fmt(Gi)} TL; ihracat için yüklenilen "
          f"KDV {fmt(ihr_yuk)} TL, sınır ihracat bedelinin %20'si {fmt(sinir)} TL → {fmt(iade_ed)} TL. İndirimle "
          f"giderilemeyen KDV ({fmt(Y1 + G + Yic)} − {fmt(H)}) {fmt(gid)} TL. İade edilecek tutar küçük olan: {fmt(ans)} TL.")
    return soru("KDV", "İndirim ve iade", "Hesaplama", stem, numeric_options(rng, ans, [w for w in wr if w != ans], pos), ex,
                "2025/1: ihracatta iade hesabı")


# =================================================================== VUK: ceza + indirim zinciri
def g_vuk_ceza_zor(rng, pos):
    V = r(rng, 200_000, 1_000_000, 100_000)
    v = rng.choice(["376", "376", "kac"])
    if v == "kac":
        ans = V * 9 // 2
        stem = (f"Sahte fatura kullanarak vergi ziyaına sebebiyet veren bir mükellef adına {tl(V)} vergi tarh edilmiştir. "
                f"Mükellef hakkında 3 yıl önce kesinleşmiş bir vergi ziyaı cezası bulunmaktadır. Kesilecek vergi ziyaı "
                f"cezası kaç TL'dir?")
        wr = [V * 3, V * 3 // 2, V * 4, V * 5, V * 6, V * 15 // 4]
        ex = f"VUK 359 fiilleriyle ziya: üç kat ({fmt(V * 3)} TL); tekerrür nedeniyle %50 artırılır: {fmt(ans)} TL."
        return soru("VUK", "Vergi cezaları", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                    "Vergi ziyaı cezası ve tekerrür")
    U = rng.choice([10_000, 20_000, 30_000, 36_000, 60_000, 80_000, 100_000])
    tek = rng.random() < 0.5
    vzc = V * (3 if tek else 2) // 2
    u_ind = U // 4 if U <= 40_000 else U // 2
    ans = V + vzc // 2 + u_ind
    stem = (f"2024 yılına ilişkin incelemede bir mükellef adına ikmalen {tl(V)} vergi tarh edilmiş, bir kat vergi ziyaı "
            f"cezası kesilmiştir. Ayrıca belge düzenlememe nedeniyle {tl(U)} özel usulsüzlük cezası kesilmiştir." +
            (" Mükellef hakkında son 5 yıl içinde kesinleşmiş vergi ziyaı cezası bulunmaktadır." if tek else "") +
            " Mükellef 2026 yılında VUK 376'dan yararlanarak ödeme yaparsa ödeyeceği toplam tutar (vergi ve cezalar) kaç TL'dir?")
    wr = [V + vzc + U, V + V // 2 + u_ind, (V + vzc) // 2 + u_ind, V + vzc // 2 + U // 2, V + vzc // 2 + U // 4 * 3,
          V + vzc // 4 + u_ind, V + vzc // 2 + U]
    ex = (f"Vergi aslı indirime konu değildir: {fmt(V)} TL. VZC " + (f"tekerrür nedeniyle %50 artırımlı {fmt(vzc)} TL" if tek else f"{fmt(vzc)} TL") +
          f"; %50 indirimle {fmt(vzc // 2)} TL. Özel usulsüzlük cezası " +
          (f"40.000 TL'yi aşmadığından %75 indirimle {fmt(u_ind)} TL" if U <= 40_000 else f"%50 indirimle {fmt(u_ind)} TL") +
          f". Toplam {fmt(ans)} TL.")
    return soru("VUK", "Vergi cezaları", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "VUK 376 ve 2026'da 40.000 TL sınırı")


# =================================================================== 6183: tarihli gecikme zammı, kısmi ödeme, sorumluluk
def g_s_gecikme_zor(rng, pos):
    A = r(rng, 200_000, 1_000_000, 100_000)
    v = rng.choice(["tarih", "tarih", "kismi"])
    if v == "tarih":
        d0 = dt.date(2026, rng.randint(1, 6), rng.choice([10, 15, 20, 26]))
        ay = rng.randint(1, 4)
        gun = rng.choice([6, 9, 12, 15, 18, 21, 24])
        d1 = ay_ekle(d0, ay) + dt.timedelta(days=gun)
        ans = A * 37 * (ay * 30 + gun) // 30000
        stem = (f"Vadesi {uzun_tarih(d0)} olan {tl(A)} gelir vergisi {uzun_tarih(d1)} tarihinde ödenmiştir. Aylık gecikme "
                f"zammı oranı %3,7 olduğuna göre ödenecek gecikme zammı kaç TL'dir?")
        wr = [A * 37 * (ay + 1) // 1000, A * 37 * ay // 1000, A * 37 * (ay * 30 + gun + 30) // 30000,
              A * 45 * (ay * 30 + gun) // 30000, A * 37 * (ay * 30 + gun - 3) // 30000]
        ex = (f"Vade ile ödeme arasında {ay} ay {gun} gün vardır; ay kesirleri gün hesabıyla: {fmt(A)} × %3,7 × "
              f"({ay} + {gun}/30) = {fmt(ans)} TL.")
    else:
        a1 = rng.choice([1, 2])
        g1 = rng.choice([6, 15, 24])
        a2 = a1 + rng.choice([2, 3])
        h = A // 2
        z1 = h * 37 * (a1 * 30 + g1) // 30000
        z2 = h * 37 * a2 // 1000
        ans = z1 + z2
        stem = (f"Vadesinde ödenmeyen {tl(A)} amme borcunun yarısı vadeden {a1} ay {g1} gün sonra, kalan yarısı vadeden "
                f"{a2} ay sonra ödenmiştir. Aylık gecikme zammı oranı %3,7 olduğuna göre toplam gecikme zammı kaç TL'dir?")
        wr = [A * 37 * a2 // 1000, h * 37 * (a1 + 1) // 1000 + z2, z1 + h * 37 * (a2 + 1) // 1000, A * 37 * (a1 * 30 + g1) // 30000 + z2,
              A * 37 * (a1 * 30 + g1) // 30000]
        ex = (f"Her ödenen kısım için ayrı hesaplanır: {fmt(h)} × %3,7 × ({a1} + {g1}/30) = {fmt(z1)} TL; {fmt(h)} × %3,7 × "
              f"{a2} = {fmt(z2)} TL; toplam {fmt(ans)} TL.")
    return soru("6183", "Gecikme zammı ve tecil", "Hesaplama", stem,
                numeric_options(rng, ans, [w for w in wr if w != ans], pos), ex, "6183 md.51: gecikme zammı")


def g_s_sorumlu_zor(rng, pos):
    X = r(rng, 400_000, 2_000_000, 200_000)
    pb = rng.choice([20, 30, 40])
    v = rng.choice(["devralan", "temsilci", "ortak"])
    stem = (f"(L) Limited Şirketi'nin 2023 yılına ait ve şirket varlığından tahsil edilemeyen {tl(X)} amme borcu "
            f"bulunmaktadır. Şirket ortaklarından (B) %{pb} paya sahiptir ve payını 2025 yılında (C)'ye devretmiştir; %{100 - pb} "
            f"paya sahip (D) ise aynı zamanda şirket müdürü ve kanuni temsilcidir. ")
    if v == "devralan":
        ans = X * pb // 100
        stem += "Bu borç nedeniyle (C)'den istenebilecek en yüksek tutar kaç TL'dir?"
        wr = [X, 0, X * (100 - pb) // 100, X * pb // 200]
        ex = (f"Ortaklık payını devralan, devredenle birlikte devredilen payın sermayeye oranı kadar ({fmt(ans)} TL) "
              f"müteselsilen sorumludur.")
    elif v == "temsilci":
        ans = X
        stem += "Bu borç nedeniyle (D)'den istenebilecek en yüksek tutar kaç TL'dir?"
        wr = [X * (100 - pb) // 100, X * pb // 100, X // 2, 0]
        ex = ("Kanuni temsilci, tüzel kişiden tahsil edilemeyen amme alacağının tamamından şahsi mal varlığıyla sorumludur; "
              f"ortaklık payıyla sınırlı değildir: {fmt(X)} TL.")
    else:
        ans = X * pb // 100
        stem += "Bu borç nedeniyle (B)'den istenebilecek en yüksek tutar kaç TL'dir?"
        wr = [0, X, X * (100 - pb) // 100, X * pb // 200]
        ex = f"Payını devreden ortak, devralanla birlikte devrettiği pay oranında ({fmt(ans)} TL) sorumluluğunu sürdürür."
    return soru("6183", "Zamanaşımı ve sorumluluk", "Hesaplama", stem,
                numeric_options(rng, ans, [w for w in wr if w != ans], pos), ex, "2024/3: limited şirket ortaklarının sorumluluğu")


# =================================================================== VİVK, Damga, Emlak
def g_vivk_hesap(rng, pos):
    M = rng.choice([12_000_000, 16_000_000, 20_000_000, 24_000_000])
    B = rng.choice([800_000, 1_200_000, 1_600_000])
    C = rng.choice([200_000, 400_000])
    net = M - B - C
    if net % 8:
        return None
    cocuk = net * 3 // 8
    ist = rng.choice([2_000_000, 3_000_000])
    mat = cocuk - ist
    d1 = rng.choice([2_000_000, 3_000_000])
    if mat <= d1:
        return None
    vergi = d1 // 100 + (mat - d1) * 3 // 100
    stem = (f"Bay (M) vefat etmiş; geride eşi ve iki çocuğu kalmıştır. Terekenin değeri {tl(M)}, murisin borçları {tl(B)}, "
            f"makul cenaze masrafları {tl(C)}'dir. Kanuni miras paylarına göre (eş 1/4, çocuklar kalan 3/4'ü eşit) çocuklardan "
            f"birinin ödeyeceği veraset ve intikal vergisi kaç TL'dir? (Füru ve eşten her birine düşen hisse için istisnanın "
            f"{tl(ist)}, tarifenin ilk {tl(d1)}'si için %1, sonraki dilim için %3 olduğu varsayılmaktadır.)")
    wr = [(M * 3 // 8 - ist - d1) * 3 // 100 + d1 // 100, (net * 3 // 8) * 3 // 100, (net // 3 - ist - d1) * 3 // 100 + d1 // 100,
          (net * 3 // 8 - d1) * 3 // 100 + d1 // 100, (net * 3 // 8 - ist) * 3 // 100]
    ex = (f"Net tereke {fmt(M)} − {fmt(B)} − {fmt(C)} = {fmt(net)} TL; bir çocuğun payı 3/8: {fmt(cocuk)} TL; istisna sonrası "
          f"matrah {fmt(mat)} TL; vergi {fmt(d1)} × %1 + {fmt(mat - d1)} × %3 = {fmt(vergi)} TL.")
    return soru("VİVK", "Beyan, mükellef ve ödeme", "Hesaplama", stem,
                numeric_options(rng, vergi, [w for w in wr if w > 0 and w != vergi], pos), ex, "Veraset vergisi hesabı")


def g_damga_zor(rng, pos):
    v = rng.choice(["ucret", "iki"])
    if v == "ucret":
        AU = rng.choice([30_000, 33_000, 35_000])
        U = AU + rng.choice([100_000, 200_000, 300_000])
        ans = (U - AU) * 759 // 100_000
        stem = (f"Bir çalışana 2026 yılında ödenen aylık brüt ücret {tl(U)}'dir. Asgari ücretin brüt tutarının {tl(AU)} "
                f"olduğu varsayıldığında, bu ödeme için hesaplanacak damga vergisi kaç TL'dir? (Oran binde 7,59)")
        wr = [U * 759 // 100_000, (U - AU) * 948 // 100_000, (U - AU) * 189 // 100_000, U * 948 // 100_000]
        ex = (f"Ücretin asgari ücrete isabet eden kısmı damga vergisinden istisnadır: ({fmt(U)} − {fmt(AU)}) × binde 7,59 = "
              f"{fmt(ans)} TL.")
    else:
        K = rng.choice([50_000, 100_000])
        ay = rng.choice([12, 24])
        T = rng.choice([1_000_000, 2_000_000, 3_000_000])
        ans = K * ay * 189 // 100_000 + T * 948 // 100_000
        stem = (f"Aynı kâğıtta düzenlenen ve birbirinden bağımsız iki hüküm içeren bir sözleşmede; aylık {tl(K)} bedelli {ay // 12} "
                f"yıllık işyeri kira hükmü ile {tl(T)} bedelli bir makine satış taahhüdü yer almaktadır. Kâğıt için ödenecek "
                f"damga vergisi kaç TL'dir? (Kira binde 1,89, belli parayı ihtiva eden mukavelename binde 9,48)")
        wr = [(K * ay + T) * 948 // 100_000, T * 948 // 100_000, (K * ay + T) * 189 // 100_000, K * 12 * 189 // 100_000 + T * 948 // 100_000]
        ex = ("Birbirinden bağımsız hükümlerin her biri ayrı ayrı vergilendirilir: kira "
              f"{fmt(K * ay)} × binde 1,89 + taahhüt {fmt(T)} × binde 9,48 = {fmt(ans)} TL.")
    return soru("Damga", "Konu, mükellef ve oranlar", "Hesaplama", stem,
                numeric_options(rng, ans, [w for w in wr if w != ans], pos), ex, "Damga vergisi hesabı")


def g_emlak_zor(rng, pos):
    V1 = r(rng, 2_000_000, 6_000_000, 1_000_000)
    V2 = r(rng, 2_000_000, 8_000_000, 1_000_000)
    V3 = r(rng, 1_000_000, 4_000_000, 1_000_000)
    yil = V1 * 2 // 1000 + V2 * 4 // 1000 + V3 * 6 // 1000
    ans = yil // 2
    stem = (f"Büyükşehir belediyesi sınırları içinde; vergi değeri {tl(V1)} olan bir konut, {tl(V2)} olan bir işyeri ve "
            f"{tl(V3)} olan bir arsa sahibi Bay (E)'nin (emekli değildir, başka konutu yoktur) Kasım ayında ödeyeceği emlak "
            f"vergisi taksiti kaç TL'dir?")
    wr = [yil, (V1 + V2 * 2 + V3 * 3) // 1000 // 2, (V1 + V2 + V3) * 2 // 1000 // 2, (V1 * 2 + V2 * 4 + V3 * 3) // 1000 // 2,
          (V1 * 2 + V2 * 2 + V3 * 6) // 1000 // 2]
    ex = (f"Büyükşehirde oranlar %100 artırımlı: konut binde 2, işyeri binde 4, arsa binde 6. Yıllık {fmt(yil)} TL; iki eşit "
          f"taksit: {fmt(ans)} TL.")
    return soru("Emlak", "Oran, mükellef ve ödeme", "Hesaplama", stem,
                numeric_options(rng, ans, [w for w in wr if w != ans], pos), ex, "Emlak vergisi oranları")


GENS = {"GVK": [(g_gv_odenecek, 32), (g_deger_zor, 6)],
        "KVK": [(g_kv_odenecek, 30)],
        "KDV": [(g_kdv_ay, 18), (g_kdv_iade_dag, 6)],
        "VUK": [(g_vuk_ceza_zor, 10)],
        "6183": [(g_s_gecikme_zor, 8), (g_s_sorumlu_zor, 4)],
        "VİVK": [(g_vivk_hesap, 5)], "Damga": [(g_damga_zor, 4)], "Emlak": [(g_emlak_zor, 4)],
        "ÖTV": [], "MTV": []}
