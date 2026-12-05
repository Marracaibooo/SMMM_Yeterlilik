from core import *

K = "GVK"
HARFLER = ["A", "B", "C", "D", "E", "F", "G", "H", "K", "L", "M", "N", "P", "R", "S", "T"]

# 2025 gelir yılı hadleri (Mart 2026'da beyan edilen gelirler)
H25 = dict(ucret4=4_300_000, ucret2=330_000, msi_c=330_000, msi_d=18_000, konut=47_000,
           deger=120_000, arizi=280_000)


def kisi(rng):
    return f"Bay ({rng.choice(HARFLER)})"


def ilgi(ad):
    harf = ad.strip()[-2]
    return ad + ("'nın" if harf in "AK" else "'nin")


def dilim(m, yil=2025, ucret=False):
    if yil == 2025:
        lims = [158_000, 330_000, 1_200_000 if ucret else 800_000, 4_300_000]
    else:
        lims = [190_000, 400_000, 1_500_000 if ucret else 1_000_000, 5_300_000]
    rates = [15, 20, 27, 35, 40]
    lo, i = 0, 0
    for i, ust in enumerate(lims + [math.inf]):
        if m <= ust:
            break
        lo = ust
    base = tarife(lo, yil, ucret) if lo else 0
    return lo, base, rates[i]


def tarife_metni(m, yil=2025, ucret=False):
    lo, base, rate = dilim(m, yil, ucret)
    tur = "ücret gelirleri" if ucret else "ücret dışındaki gelirler"
    if lo == 0:
        return f"({yil} tarifesi, {tur}: ilk dilim %15)"
    return (f"({yil} tarifesi, {tur}: {fmt(lo)} TL'den fazlasının {fmt(lo)} TL'si için {fmt(base)} TL, "
            f"fazlası %{rate})")


def madde(lines):
    return "\n".join("• " + x for x in lines)


# ------------------------------------------------------------------ karma beyan
def g_karma(rng, pos):
    p = kisi(rng)
    lines, ex, wr = [], [], []
    total = 0
    tic = rng.random() < 0.65
    if tic:
        T = r(rng, 300_000, 1_500_000, 50_000)
        if rng.random() < 0.5:
            lines.append(f"İşletme hesabı esasına göre tespit edilen ticari kazanç: {tl(T)}")
            ex.append(f"Ticari kazanç {fmt(T)} TL beyan edilir.")
        else:
            lines.append(f"Serbest meslek kazancı (tahsilatlardan giderler düşülmüş): {tl(T)}")
            ex.append(f"Serbest meslek kazancı {fmt(T)} TL beyan edilir.")
        total += T
    cat = ["ucret_tek", "ucret_cok", "kar", "isyeri", "konut", "mevduat", "repo", "euro", "ydemekli",
           "telif", "miras", "arizi"]
    if not tic:
        cat.remove("konut")
    sec = rng.sample(cat, rng.choice([4, 5, 5, 6]))
    if "ucret_tek" in sec and "ucret_cok" in sec:
        sec.remove("ucret_tek")
    if "isyeri" in sec or "konut" in sec:
        gmsi_notu = True
    else:
        gmsi_notu = False
    deltas = []
    Kp = R = 0
    if "kar" in sec:
        Kp = r(rng, 200_000, 1_200_000, 100_000)
    if "isyeri" in sec:
        R = r(rng, 100_000, 500_000, 50_000)
    havuz = Kp // 2 + R
    if (Kp or R) and abs(havuz - H25["msi_c"]) < 40_000:
        return None
    havuz_dahil = havuz > H25["msi_c"]
    for it in sec:
        if it == "ucret_tek":
            U = r(rng, 600_000, 3_600_000, 100_000)
            lines.append(f"Tek işverenden alınan ve tevkifata tabi tutulan brüt ücret: {tl(U)}")
            ex.append(f"Tek işverenden alınan {fmt(U)} TL ücret 4.300.000 TL'yi aşmadığından beyan edilmez.")
            deltas.append(U)
        elif it == "ucret_cok":
            U1 = r(rng, 700_000, 2_000_000, 100_000)
            if rng.random() < 0.5:
                U2 = r(rng, 100_000, 280_000, 20_000)
            else:
                U2 = r(rng, 400_000, 900_000, 50_000)
            if U1 + U2 > H25["ucret4"]:
                return None
            lines.append(f"Birinci işverenden alınan ve tevkifata tabi tutulan brüt ücret: {tl(U1)}")
            lines.append(f"İkinci işverenden alınan ve tevkifata tabi tutulan brüt ücret: {tl(U2)}")
            if U2 > H25["ucret2"]:
                total += U1 + U2
                ex.append(f"İkinci işverenden alınan ücret ({fmt(U2)} TL) 330.000 TL'yi aştığından ücretlerin "
                          f"tamamı ({fmt(U1 + U2)} TL) beyan edilir.")
                deltas += [-(U1 + U2), -U1]
            else:
                ex.append(f"İkinci işverenden alınan ücret 330.000 TL'yi, toplam ücret 4.300.000 TL'yi aşmadığından "
                          f"ücretler beyan edilmez.")
                deltas += [U1 + U2, U2]
        elif it == "kar":
            lines.append(f"Tam mükellef bir anonim şirketten elde edilen kâr payı (brüt): {tl(Kp)}")
            if havuz_dahil:
                total += Kp // 2
                ex.append(f"Kâr payının yarısı istisnadır; kalan {fmt(Kp // 2)} TL beyan edilir.")
                deltas += [Kp // 2, -(Kp // 2)]
            else:
                ex.append(f"Kâr payının istisna sonrası tutarı ({fmt(Kp // 2)} TL)" +
                          (" ile stopajlı işyeri kirası toplamı" if R else "") +
                          " 330.000 TL'yi aşmadığından beyan edilmez.")
                deltas += [Kp // 2, Kp]
        elif it == "isyeri":
            lines.append(f"Kiracısı şirket olan işyerinden alınan ve stopaja tabi tutulan brüt kira: {tl(R)}")
            if havuz_dahil:
                net = R * 85 // 100
                total += net
                ex.append(f"Stopajlı işyeri kirası 330.000 TL sınırı aşıldığından beyan edilir; götürü gider "
                          f"sonrası safi tutar {fmt(R)} × 0,85 = {fmt(net)} TL.")
                deltas += [R - net, -net]
            else:
                ex.append("Stopajlı işyeri kirası 330.000 TL sınırının altında kaldığından beyan edilmez.")
                deltas += [R * 85 // 100]
        elif it == "konut":
            Hk = r(rng, 60_000, 300_000, 20_000)
            net = Hk * 85 // 100
            total += net
            lines.append(f"Konut olarak kiraya verilen daireden elde edilen kira (stopajsız): {tl(Hk)}")
            ex.append(f"Ticari/mesleki kazancını beyan eden mükellef konut kira istisnasından yararlanamaz; "
                      f"{fmt(Hk)} × 0,85 = {fmt(net)} TL beyan edilir.")
            deltas += [-(H25["konut"] * 85 // 100), Hk - net]
        elif it == "mevduat":
            M = r(rng, 20_000, 300_000, 10_000)
            lines.append(f"Türkiye'deki bankalardan elde edilen mevduat faizi: {tl(M)}")
            ex.append("Mevduat faizinde stopaj nihai vergidir; beyan edilmez.")
            deltas.append(M)
        elif it == "repo":
            P = r(rng, 10_000, 100_000, 10_000)
            lines.append(f"Repo geliri: {tl(P)}")
            ex.append("Repo gelirinde stopaj nihai vergidir; beyan edilmez.")
            deltas.append(P)
        elif it == "euro":
            E = rng.choice([24_000, 30_000, 40_000, 50_000, 60_000])
            lines.append(f"Hazinece yurt dışında ihraç edilen Eurobond faizi (tevkifata tabi değil): {tl(E)}")
            if E > H25["msi_d"]:
                total += E
                ex.append(f"Tevkifata tabi olmayan Eurobond faizi 18.000 TL'yi aştığından tamamı ({fmt(E)} TL) "
                          f"beyan edilir; 18.000 TL istisna değil beyan sınırıdır.")
                deltas += [-E, -H25["msi_d"]]
            else:
                ex.append("Tevkifata tabi olmayan Eurobond faizi 18.000 TL'yi aşmadığından beyan edilmez.")
                deltas.append(E)
        elif it == "ydemekli":
            Y = r(rng, 60_000, 300_000, 10_000)
            lines.append(f"Yabancı bir ülkenin sosyal güvenlik kurumundan alınan emekli aylığı: {tl(Y)}")
            ex.append("Yurt dışı sosyal güvenlik kurumundan alınan emekli aylığı istisnadır; beyan edilmez.")
            deltas.append(Y)
        elif it == "telif":
            W = r(rng, 50_000, 400_000, 10_000)
            lines.append(f"Kendi yazdığı kitabın yayınevine satışından elde edilen telif kazancı: {tl(W)}")
            ex.append("Telif kazancı (4.300.000 TL'yi aşmadığından) GVK 18 kapsamında istisnadır.")
            deltas.append(W)
        elif it == "miras":
            D = r(rng, 200_000, 1_000_000, 50_000)
            lines.append(f"Miras yoluyla edinilen dairenin satışından elde edilen kazanç: {tl(D)}")
            ex.append("Miras yoluyla edinilen malların satışı değer artışı kazancı sayılmaz; beyan edilmez.")
            deltas += [D, D - H25["deger"]]
        elif it == "arizi":
            X = r(rng, 320_000, 600_000, 10_000)
            total += X - H25["arizi"]
            lines.append(f"Arızi olarak ticari muamelelere aracılıktan elde edilen komisyon: {tl(X)}")
            ex.append(f"Arızi kazancın 280.000 TL'si istisnadır; {fmt(X - H25['arizi'])} TL beyan edilir.")
            deltas += [H25["arizi"], -(X - H25["arizi"])]
    if total <= 0:
        return None
    wr = [total + d for d in deltas]
    if len(deltas) >= 2:
        for _ in range(3):
            a, b = rng.sample(deltas, 2)
            wr.append(total + a + b)
    stem = (f"{ilgi(p)} 2025 yılında elde ettiği gelirlere ilişkin bilgiler aşağıdadır:\n\n{madde(lines)}\n\n")
    if gmsi_notu:
        stem += f"{p} gayrimenkul sermaye iratlarında götürü gider usulünü seçmiştir. "
    stem += (f"Buna göre {ilgi(p)} 2025 yılı yıllık gelir vergisi beyannamesine dahil edilmesi gereken "
             f"gelirlerin (safi tutarların) toplamı kaç TL'dir?")
    if rng.random() < 0.5:
        stem += ("\n\n(2025 yılı için: ücret beyan sınırı 4.300.000 TL, ikinci işveren sınırı 330.000 TL, GVK 86/1-c "
                 "sınırı 330.000 TL, 86/1-d sınırı 18.000 TL, konut kira istisnası 47.000 TL, arızi kazanç "
                 "istisnası 280.000 TL'dir.)")
    exp = " ".join(ex) + f" Toplam: {fmt(total)} TL."
    return soru(K, "Yıllık beyan (karma)", "Hesaplama", stem, numeric_options(rng, total, wr, pos), exp,
                "2023/2–2026/2: her klasik sınavda çoklu gelir beyanı")


# ------------------------------------------------------------------ ücret
def g_ucret(rng, pos):
    p = kisi(rng)
    v = rng.choice(["alt", "ust", "tek", "uc"])
    if v == "tek":
        U = r(rng, 4_500_000, 7_000_000, 100_000)
        lines = [f"Tek işverenden alınan ve tevkifata tabi tutulan brüt ücret: {tl(U)}"]
        ans = U
        ex = f"Tek işverenden alınan ücret 4.300.000 TL'yi aştığından tamamı ({fmt(U)} TL) beyan edilir."
        wr = [U - H25["ucret4"], 0, U // 2]
    elif v == "uc":
        U1 = r(rng, 800_000, 1_800_000, 100_000)
        U2 = r(rng, 150_000, 250_000, 10_000)
        U3 = r(rng, 120_000, 200_000, 10_000)
        lines = [f"Birinci işverenden alınan brüt ücret: {tl(U1)}", f"İkinci işverenden alınan brüt ücret: {tl(U2)}",
                 f"Üçüncü işverenden alınan brüt ücret: {tl(U3)}"]
        if U2 + U3 > H25["ucret2"]:
            ans = U1 + U2 + U3
            ex = (f"Birinciden sonraki işverenlerden alınan ücretlerin toplamı {fmt(U2 + U3)} TL olup 330.000 TL'yi "
                  f"aştığından ücretlerin tamamı ({fmt(ans)} TL) beyan edilir.")
            wr = [U2 + U3, 0, U1, U2 + U3 - H25["ucret2"]]
        else:
            ans = 0
            ex = "Birinciden sonraki işverenlerden alınan ücretlerin toplamı 330.000 TL'yi aşmadığından beyan edilmez."
            wr = [U1 + U2 + U3, U2 + U3, U1]
    else:
        U1 = r(rng, 900_000, 2_500_000, 100_000)
        U2 = r(rng, 120_000, 290_000, 10_000) if v == "alt" else r(rng, 380_000, 900_000, 20_000)
        lines = [f"Birinci işverenden alınan brüt ücret: {tl(U1)}", f"İkinci işverenden alınan brüt ücret: {tl(U2)}"]
        if U2 > H25["ucret2"]:
            ans = U1 + U2
            ex = f"İkinci işverenden alınan ücret 330.000 TL'yi aştığından ücretlerin tamamı ({fmt(ans)} TL) beyan edilir."
            wr = [U2, U2 - H25["ucret2"], 0, U1]
        else:
            ans = 0
            ex = "İkinci işverenden alınan ücret 330.000 TL'yi, toplam ücret 4.300.000 TL'yi aşmadığından beyanname verilmez."
            wr = [U1 + U2, U2, U1]
    stem = (f"{ilgi(p)} 2025 yılında elde ettiği ücretler (tamamı tevkifata tabi tutulmuştur) aşağıdadır:\n\n"
            f"{madde(lines)}\n\n{ilgi(p)} başka geliri yoktur. Buna göre yıllık beyannameyle beyan edilmesi gereken "
            f"ücret tutarı kaç TL'dir?")
    return soru(K, "Ücret", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2025/1–2025/3: çok işverenli ücret beyanı")


# ------------------------------------------------------------------ kira (GMSİ)
def g_kira(rng, pos):
    p = kisi(rng)
    v = rng.choice(["istisna", "istisna", "ticari", "isyeri", "alti"])
    ist = H25["konut"]
    if v == "istisna":
        Hk = ist + r(rng, 60_000, 340_000, 20_000)
        net = (Hk - ist) * 85 // 100
        stem = (f"{p}, sahibi olduğu bir daireyi konut olarak kiraya vermiş ve 2025 yılında {tl(Hk)} kira tahsil "
                f"etmiştir. {ilgi(p)} başka geliri yoktur ve götürü gider usulünü seçmiştir. Buna göre beyan edilmesi "
                f"gereken safi gayrimenkul sermaye iradı kaç TL'dir?")
        wr = [Hk * 85 // 100, Hk - ist, (Hk * 85 // 100) - ist, Hk - ist - Hk * 15 // 100]
        ex = (f"Konut kira istisnası (2025) 47.000 TL: {fmt(Hk)} − 47.000 = {fmt(Hk - ist)} TL. Götürü gider, istisna "
              f"sonrası tutarın %15'idir: {fmt(Hk - ist)} × 0,85 = {fmt(net)} TL.")
    elif v == "ticari":
        Hk = r(rng, 100_000, 400_000, 20_000)
        net = Hk * 85 // 100
        stem = (f"Ticari kazancını yıllık beyannameyle bildiren {p}, bir daireyi konut olarak kiraya vermiş ve 2025 "
                f"yılında {tl(Hk)} kira tahsil etmiştir. Götürü gider usulünü seçen {ilgi(p)} beyan edeceği safi kira "
                f"geliri kaç TL'dir?")
        wr = [(Hk - ist) * 85 // 100, Hk, Hk - ist, Hk * 75 // 100]
        ex = (f"Ticari kazancını beyan etmek zorunda olanlar konut kira istisnasından yararlanamaz. "
              f"{fmt(Hk)} × 0,85 = {fmt(net)} TL.")
    elif v == "isyeri":
        Hk = ist + r(rng, 40_000, 200_000, 20_000)
        R = rng.choice([r(rng, 100_000, 280_000, 20_000), r(rng, 380_000, 480_000, 20_000)])
        konut_net = (Hk - ist) * 85 // 100
        dahil = R > H25["msi_c"]
        net = konut_net + (R * 85 // 100 if dahil else 0)
        stem = (f"{p} 2025 yılında bir daireyi konut olarak kiraya vererek {tl(Hk)} kira tahsil etmiştir. Ayrıca "
                f"kiracısı şirket olan bir işyerinden {tl(R)} brüt kira elde etmiş, bu kira üzerinden %20 stopaj "
                f"yapılmıştır. {p} götürü gider usulünü seçmiştir ve başka geliri yoktur. Beyan edilecek safi "
                f"gayrimenkul sermaye iradı toplamı kaç TL'dir?")
        wr = [konut_net + R * 85 // 100 if not dahil else konut_net, (Hk + R) * 85 // 100,
              (Hk + R - ist) * 85 // 100, Hk * 85 // 100]
        ex = f"Konut: ({fmt(Hk)} − 47.000) × 0,85 = {fmt(konut_net)} TL. "
        ex += (f"Stopajlı işyeri kirası 330.000 TL'yi aştığından beyan edilir: {fmt(R)} × 0,85 = {fmt(R * 85 // 100)} TL."
               if dahil else "Stopajlı işyeri kirası 330.000 TL'yi aşmadığından beyannameye dahil edilmez.")
        ex += f" Toplam {fmt(net)} TL."
    else:
        Hk = r(rng, 20_000, 44_000, 2_000)
        net = 0
        stem = (f"{p} 2025 yılında konut olarak kiraya verdiği daireden {tl(Hk)} kira tahsil etmiştir. Başka geliri "
                f"yoktur. Beyan edilmesi gereken safi gayrimenkul sermaye iradı kaç TL'dir?")
        wr = [Hk, Hk * 85 // 100, ist - Hk]
        ex = "Kira hasılatı konut kira istisnasını (2025: 47.000 TL) aşmadığından beyan edilecek gelir yoktur."
    return soru(K, "Gayrimenkul sermaye iradı", "Hesaplama", stem, numeric_options(rng, net, wr, pos), ex,
                "2023/2, 2024/3, 2026/2: konut kira istisnası ve götürü gider")


# ------------------------------------------------------------------ MSİ
def g_msi(rng, pos):
    p = kisi(rng)
    v = rng.choice(["beyan", "beyan", "stopaj"])
    Kp = r(rng, 400_000, 1_600_000, 100_000)
    if v == "stopaj":
        stem = (f"{p} 2025 yılında tam mükellef bir anonim şirketten {tl(Kp)} brüt kâr payı elde etmiş, kâr payı "
                f"üzerinden %15 stopaj yapılmıştır. Kâr payını beyan eden {ilgi(p)} beyanname üzerinden hesaplanan "
                f"gelir vergisinden mahsup edebileceği stopaj tutarı kaç TL'dir?")
        ans = Kp * 15 // 100
        wr = [ans // 2, Kp * 10 // 100, Kp * 20 // 100, Kp * 15 // 200 * 3]
        ex = (f"Kâr payının yarısı istisna olsa da kesilen stopajın tamamı mahsup edilir: {fmt(Kp)} × %15 = "
              f"{fmt(ans)} TL.")
        return soru(K, "Menkul sermaye iradı", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                    "2025/1: kâr payı stopajı mahsubu")
    M = r(rng, 50_000, 400_000, 10_000)
    E = rng.choice([25_000, 30_000, 40_000, 50_000])
    lines = [f"Tam mükellef bir anonim şirketten elde edilen kâr payı (brüt): {tl(Kp)}",
             f"Türkiye'deki bankalardan elde edilen mevduat faizi: {tl(M)}",
             f"Tevkifata tabi olmayan Eurobond faizi: {tl(E)}"]
    rep = rng.random() < 0.5
    if rep:
        P = r(rng, 10_000, 80_000, 10_000)
        lines.append(f"Repo geliri: {tl(P)}")
    ans, ex = 0, []
    if Kp // 2 > H25["msi_c"]:
        ans += Kp // 2
        ex.append(f"Kâr payının yarısı istisnadır; kalan {fmt(Kp // 2)} TL 330.000 TL'yi aştığından beyan edilir.")
    else:
        ex.append(f"Kâr payının istisna sonrası tutarı {fmt(Kp // 2)} TL olup 330.000 TL'yi aşmadığından beyan edilmez.")
    if E > H25["msi_d"]:
        ans += E
        ex.append(f"Eurobond faizi 18.000 TL'yi aştığından tamamı beyan edilir.")
    else:
        ex.append("Eurobond faizi 18.000 TL'yi aşmadığından beyan edilmez.")
    ex.append("Mevduat faizi" + (" ve repo geliri" if rep else "") + " stopajla nihai olarak vergilendirilir.")
    if ans == 0:
        return None
    wr = [ans + M, Kp + (E if E > H25["msi_d"] else 0), ans - E if E > H25["msi_d"] else ans + E,
          ans + Kp // 2, Kp // 2 + E + M, ans - H25["msi_d"]]
    stem = (f"{ilgi(p)} 2025 yılında elde ettiği menkul sermaye iratları aşağıdadır:\n\n{madde(lines)}\n\n"
            f"Buna göre beyan edilmesi gereken menkul sermaye iradı toplamı kaç TL'dir?")
    return soru(K, "Menkul sermaye iradı", "Hesaplama", stem, numeric_options(rng, ans, wr, pos),
                " ".join(ex) + f" Toplam {fmt(ans)} TL.", "2025/1, 2026/2: kâr payı, Eurobond, mevduat")


# ------------------------------------------------------------------ değer artışı
def g_deger(rng, pos):
    p = kisi(rng)
    v = rng.choice(["endeks", "endeks", "endekssiz", "miras", "bes_yil"])
    A = r(rng, 1_000_000, 3_000_000, 500_000)
    if v == "miras":
        S = A * 2
        stem = (f"{p}, 2022 yılında babasından miras yoluyla intikal eden daireyi 2025 yılında {tl(S)}'ye satmıştır. "
                f"Dairenin intikal sırasındaki değeri {tl(A)}'dir. Bu satış nedeniyle beyan edilmesi gereken değer artışı "
                f"kazancı kaç TL'dir?")
        ans = 0
        wr = [S - A, S - A - H25["deger"], S, (S - A) // 2]
        ex = "Miras yoluyla edinilen malların elden çıkarılması değer artışı kazancı sayılmaz; beyan edilecek tutar yoktur."
    elif v == "bes_yil":
        S = A * 3
        stem = (f"{p}, 2018 yılında {tl(A)}'ye satın aldığı konutu 2025 yılında {tl(S)}'ye satmıştır. Bu satış "
                f"nedeniyle beyan edilmesi gereken değer artışı kazancı kaç TL'dir?")
        ans = 0
        wr = [S - A, S - A - H25["deger"], S - 2 * A, S]
        ex = "Konut iktisaptan itibaren 5 yıl geçtikten sonra satıldığından kazanç değer artışı kazancı sayılmaz."
    else:
        oran = rng.choice([50, 60, 80, 100]) if v == "endeks" else rng.choice([4, 6, 8])
        Am = A * (100 + oran) // 100 if v == "endeks" else A
        S = Am + r(rng, 400_000, 1_400_000, 100_000)
        kaz = S - Am
        ans = kaz - H25["deger"]
        stem = (f"{p}, 2023 yılında {tl(A)}'ye satın aldığı konutu 2025 yılında {tl(S)}'ye satmıştır. İktisap ve satış "
                f"tarihleri arasında Yİ-ÜFE artış oranı %{oran}'dir. 2025 yılı değer artışı kazancı istisnası 120.000 TL "
                f"olduğuna göre beyan edilmesi gereken değer artışı kazancı kaç TL'dir?")
        if v == "endeks":
            wr = [S - A - H25["deger"], kaz, S - A, ans + H25["deger"] // 2]
            ex = (f"Yİ-ÜFE artışı %10'u aştığından maliyet endekslenir: {fmt(A)} × {1 + oran / 100:.2f}".replace(".", ",") +
                  f" = {fmt(Am)} TL. Kazanç {fmt(S)} − {fmt(Am)} = {fmt(kaz)} TL; istisna sonrası {fmt(ans)} TL.")
        else:
            Ae = A * (100 + oran) // 100
            wr = [S - Ae - H25["deger"], kaz, kaz - H25["deger"] * 2]
            ex = (f"Yİ-ÜFE artışı %10'un altında olduğundan endeksleme yapılmaz. Kazanç {fmt(S)} − {fmt(A)} = {fmt(kaz)} "
                  f"TL; istisna sonrası {fmt(ans)} TL.")
    return soru(K, "Değer artışı kazancı", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2025/2–2025/3: değer artışı, miras daire satışı")


# ------------------------------------------------------------------ arızi
def g_arizi(rng, pos):
    p = kisi(rng)
    X = r(rng, 320_000, 700_000, 10_000)
    ans = X - H25["arizi"]
    stem = (f"Ticari faaliyeti bulunmayan {p}, 2025 yılında bir gayrimenkul alım satımına arızi olarak aracılık ederek "
            f"{tl(X)} komisyon elde etmiştir. 2025 yılı arızi kazanç istisnası 280.000 TL olduğuna göre beyan edilmesi "
            f"gereken arızi kazanç kaç TL'dir?")
    wr = [X, X - 120_000, 0, X - 330_000]
    ex = f"Arızi kazancın 280.000 TL'si istisnadır: {fmt(X)} − 280.000 = {fmt(ans)} TL."
    return soru(K, "Arızi kazanç", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex, "Arızi kazanç istisnası")


# ------------------------------------------------------------------ ticari kazanç
def g_ticari(rng, pos):
    p = kisi(rng)
    H = r(rng, 3_000_000, 8_000_000, 500_000)
    M = H * rng.choice([40, 50, 60]) // 100
    havuz = [("Bağ-Kur primi", 60_000, 180_000, 0, "Bağ-Kur primleri ticari kazançtan indirilebilir."),
             ("bireysel emeklilik katkı payı", 30_000, 120_000, 1, "BES katkı payı gider yazılamaz."),
             ("işletme sahibinin kendisine ödediği ücret", 200_000, 600_000, 1, "Teşebbüs sahibine ödenen ücret gider yazılamaz."),
             ("işletme sahibinin eşine ödenen ücret", 150_000, 400_000, 1, "Teşebbüs sahibinin eşine ödenen ücret gider yazılamaz."),
             ("işletme sahibinin çocuğu için ödenen özel okul ücreti", 100_000, 300_000, 1, "Özel okul ücreti işletmeyle ilgili değildir."),
             ("trafik para cezası", 10_000, 40_000, 1, "Para cezaları gider yazılamaz."),
             ("işyeri binasının emlak vergisi", 10_000, 50_000, 0, "İşletmede kullanılan mala ait emlak vergisi gider yazılır."),
             ("işletmeye konulan sermaye için hesaplanan faiz", 50_000, 200_000, 1, "Teşebbüs sahibinin sermayesine faiz yürütülemez."),
             ("binek otomobilin akaryakıt ve bakım gideri", 100_000, 300_000, 2, "Binek otomobil giderlerinin %30'u kanunen kabul edilmez.")]
    sec = rng.sample(havuz, 4)
    lines, addb, ex, wr_d, top_g = [], 0, [], [], 0
    for ad, lo, hi, tip, ac in sec:
        v = r(rng, lo, hi, 10_000)
        top_g += v
        lines.append(f"{ad[0].upper() + ad[1:]}: {tl(v)}")
        if tip == 1:
            addb += v
            wr_d.append(-v)
        elif tip == 2:
            addb += v * 30 // 100
            wr_d += [v * 70 // 100, -(v * 30 // 100)]
        else:
            wr_d.append(v)
        ex.append(ac)
    G = top_g + r(rng, 200_000, 800_000, 50_000)
    ans = H - M - G + addb
    if ans <= 0:
        return None
    stem = (f"İşletme hesabı esasına göre defter tutan {ilgi(p)} 2025 yılı hasılatı {tl(H)}, satılan malın maliyeti "
            f"{tl(M)}, gider olarak kaydedilen tutarların toplamı {tl(G)}'dir. Gider olarak kaydedilen tutarlar arasında "
            f"şunlar bulunmaktadır:\n\n{madde(lines)}\n\nBuna göre {ilgi(p)} 2025 yılı ticari kazancı kaç TL'dir?")
    wr = [ans + d for d in wr_d] + [H - M - G, ans + addb]
    exp = " ".join(ex) + f" Ticari kazanç: {fmt(H)} − {fmt(M)} − {fmt(G)} + {fmt(addb)} = {fmt(ans)} TL."
    return soru(K, "Ticari kazanç", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), exp,
                "2026/1: ticari kazanç (Bağ-Kur, BES, özel eğitim)")


# ------------------------------------------------------------------ serbest meslek
def g_serbest(rng, pos):
    p = kisi(rng)
    X = r(rng, 1_500_000, 4_000_000, 100_000)
    Y = r(rng, 100_000, 500_000, 50_000)
    Z = r(rng, 100_000, 300_000, 50_000)
    G = r(rng, 400_000, 1_200_000, 50_000)
    W = r(rng, 50_000, 300_000, 10_000)
    ceza = r(rng, 10_000, 50_000, 5_000)
    ans = X + Z - (G - ceza)
    stem = (f"Serbest meslek erbabı mali müşavir {ilgi(p)} 2025 yılına ilişkin bilgileri şöyledir:\n\n" + madde([
        f"2025 yılında verilen hizmetler karşılığında tahsil edilen ücretler: {tl(X)}",
        f"2025 yılında hizmeti verilen ancak 2026'da tahsil edilecek ücretler: {tl(Y)}",
        f"2024 yılında verilen hizmet için 2025'te tahsil edilen ücret: {tl(Z)}",
        f"Mesleki giderler (içinde {tl(ceza)} vergi cezası bulunmaktadır): {tl(G)}",
        f"Yazdığı mesleki kitap için yayınevinden aldığı telif ücreti: {tl(W)}"]) +
        f"\n\nBuna göre {ilgi(p)} 2025 yılı serbest meslek kazancı kaç TL'dir?")
    wr = [X + Y + Z - G + ceza, X - G + ceza, X + Z - G, X + Z + W - G + ceza, X + Y - G]
    ex = (f"Serbest meslek kazancında tahsil esası geçerlidir: 2025'te tahsil edilen {fmt(X)} + {fmt(Z)} TL hasılata girer; "
          f"tahsil edilmeyen {fmt(Y)} TL girmez. Vergi cezası ({fmt(ceza)} TL) gider yazılamaz. Telif kazancı GVK 18 "
          f"kapsamında istisnadır. Kazanç: {fmt(X + Z)} − {fmt(G - ceza)} = {fmt(ans)} TL.")
    return soru(K, "Serbest meslek kazancı", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2024/2: serbest meslek kazancı (tahsil esası, telif istisnası)")


# ------------------------------------------------------------------ geçici vergi (gerçek kişi)
def g_gecici(rng, pos):
    p = kisi(rng)
    k1 = r(rng, 200_000, 600_000, 100_000)
    k2 = k1 + r(rng, 200_000, 800_000, 100_000)
    v = rng.choice(["ucuncu", "ucuncu", "ikinci", "dusus"])
    if v == "ikinci":
        ans = (k2 - k1) * 15 // 100
        stem = (f"Ticari kazanç sahibi {ilgi(p)} 2026 yılı geçici vergi dönemlerine ilişkin kümülatif kazançları: "
                f"Ocak–Mart {tl(k1)}, Ocak–Haziran {tl(k2)}. Birinci dönem geçici vergisi ödenmiştir. İkinci dönem için "
                f"ödenecek geçici vergi kaç TL'dir?")
        wr = [k2 * 15 // 100, (k2 - k1) * 25 // 100, k2 * 25 // 100 - k1 * 25 // 100 + 0, k1 * 15 // 100]
        ex = (f"Gerçek kişilerde geçici vergi oranı %15'tir. {fmt(k2)} × %15 = {fmt(k2 * 15 // 100)} TL; önceki dönem "
              f"ödenen {fmt(k1 * 15 // 100)} TL düşülür: {fmt(ans)} TL.")
    elif v == "dusus":
        k3 = k2 - r(rng, 100_000, k2 - 100_000, 100_000) if k2 > 200_000 else None
        if not k3 or k3 <= 0:
            return None
        ans = 0
        stem = (f"Ticari kazanç sahibi {ilgi(p)} 2026 yılı kümülatif geçici vergi matrahları: Ocak–Haziran {tl(k2)}, "
                f"Ocak–Eylül {tl(k3)}. Önceki dönemlerin geçici vergileri ödenmiştir. Üçüncü dönem için ödenecek geçici "
                f"vergi kaç TL'dir?")
        wr = [k3 * 15 // 100, (k2 - k3) * 15 // 100, k3 * 25 // 100]
        ex = (f"Üçüncü dönem kümülatif vergisi {fmt(k3 * 15 // 100)} TL, önceki dönemlerde ödenen {fmt(k2 * 15 // 100)} "
              f"TL'den azdır; ödenecek geçici vergi çıkmaz (fark iade edilmez, yıllık beyannamede mahsup edilir).")
    else:
        k3 = k2 + r(rng, 200_000, 800_000, 100_000)
        ans = (k3 - k2) * 15 // 100
        stem = (f"Ticari kazanç sahibi {ilgi(p)} 2026 yılı kümülatif geçici vergi matrahları: Ocak–Mart {tl(k1)}, "
                f"Ocak–Haziran {tl(k2)}, Ocak–Eylül {tl(k3)}. Önceki dönem geçici vergileri ödenmiştir. Üçüncü dönem için "
                f"ödenecek geçici vergi kaç TL'dir?")
        wr = [k3 * 15 // 100, (k3 - k1) * 15 // 100, (k3 - k2) * 25 // 100, (k3 - k2 - k1) * 15 // 100]
        ex = (f"{fmt(k3)} × %15 = {fmt(k3 * 15 // 100)} TL; önceki dönemlerde ödenen {fmt(k2 * 15 // 100)} TL mahsup "
              f"edilir: {fmt(ans)} TL.")
    return soru(K, "Geçici vergi", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2023/2, 2026/2: gerçek kişilerde geçici vergi (%15)")


# ------------------------------------------------------------------ tarife
def g_tarife(rng, pos):
    p = kisi(rng)
    yil = rng.choice([2025, 2025, 2026])
    if yil == 2025:
        m = rng.choice([500_000, 600_000, 700_000, 1_000_000, 1_300_000, 1_800_000, 2_300_000, 3_300_000,
                        5_300_000, 6_300_000, 8_300_000, 10_300_000])
    else:
        m = rng.choice([500_000, 700_000, 1_200_000, 1_500_000, 2_000_000, 3_000_000, 6_300_000, 7_300_000])
    v = tarife(m, yil)
    lo, base, rate = dilim(m, yil)
    stem = (f"Ücret dışı gelirleri bulunan {ilgi(p)} {yil} yılı gelir vergisi matrahı {tl(m)}'dir. "
            f"{tarife_metni(m, yil)} Buna göre hesaplanan gelir vergisi kaç TL'dir?")
    wr = [m * rate // 100, base + (m - lo) * (rate - 5) // 100, base + (m - lo) * (rate + 5) // 100 if rate < 40 else None,
          tarife(m, yil, ucret=True), base + m * rate // 100]
    ex = f"{fmt(base)} + ({fmt(m)} − {fmt(lo)}) × %{rate} = {fmt(v)} TL."
    return soru(K, "Tarife", "Hesaplama", stem, numeric_options(rng, v, [w for w in wr if w], pos), ex,
                "2026/2: tarife uygulaması (2025 tarifesi)")


# ------------------------------------------------------------------ yurt dışı vergi mahsubu
def g_ydmahsup(rng, pos):
    p = kisi(rng)
    top = rng.choice([5_300_000, 6_300_000, 8_300_000, 10_300_000])
    yd_pay = rng.choice([[1, 5], [1, 4], [1, 2]])
    if top == 6_300_000 and yd_pay == [1, 4]:
        return None
    vergi = tarife(top, 2025)
    yd_kaz = top * yd_pay[0] // yd_pay[1]
    sinir = vergi * yd_pay[0] // yd_pay[1]
    over = rng.random() < 0.4
    yd_v = yuvarla(sinir * 1.3, 10_000) if over else yuvarla(sinir * rng.uniform(0.4, 0.8), 10_000)
    gec = yuvarla(vergi * rng.uniform(0.2, 0.4), 10_000)
    mah = min(yd_v, sinir)
    ans = vergi - mah - gec
    stem = (f"Tam mükellef {ilgi(p)} 2025 yılı gelir vergisi matrahı {tl(top)}'dir; bu tutarın {tl(yd_kaz)}'si yurt "
            f"dışında elde edilen ticari kazançtır ve bu kazanç için yurt dışında {tl(yd_v)} vergi ödenmiştir. Yıl içinde "
            f"{tl(gec)} geçici vergi ödenmiştir. {tarife_metni(top)} Buna göre ödenecek gelir vergisi kaç TL'dir?")
    wr = [vergi - yd_v - gec, vergi - gec, vergi - mah, vergi - sinir - gec if over else vergi - yd_v,
          vergi - yd_v]
    ex = (f"Hesaplanan vergi: {fmt(vergi)} TL. Yurt dışında ödenen vergi, o kazanca isabet eden Türk vergisini aşamaz: "
          f"{fmt(vergi)} × {yd_pay[0]}/{yd_pay[1]} = {fmt(sinir)} TL; mahsup edilecek {fmt(mah)} TL. "
          f"Ödenecek: {fmt(vergi)} − {fmt(mah)} − {fmt(gec)} = {fmt(ans)} TL.")
    return soru(K, "Yurt dışı vergi mahsubu", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2026/2: yurt dışında ödenen verginin mahsubu")


# ------------------------------------------------------------------ zarar mahsubu
def g_zarar(rng, pos):
    p = kisi(rng)
    Kz = r(rng, 1_000_000, 2_500_000, 100_000)
    z19 = r(rng, 100_000, 300_000, 50_000)
    z20 = r(rng, 100_000, 300_000, 50_000)
    z23 = r(rng, 100_000, 400_000, 50_000)
    ans = Kz - z20 - z23
    stem = (f"Ticari kazanç sahibi {ilgi(p)} 2025 yılı kazancı {tl(Kz)}'dir. Önceki yıllardan devreden ve henüz mahsup "
            f"edilmemiş zararları şöyledir: 2019 yılı {tl(z19)}, 2020 yılı {tl(z20)}, 2023 yılı {tl(z23)}. Buna göre 2025 "
            f"yılı için zarar mahsubu sonrası beyan edilecek gelir kaç TL'dir?")
    wr = [Kz - z19 - z20 - z23, Kz - z23, Kz - z19 - z23, Kz]
    ex = (f"Zararlar en fazla 5 yıl devredilir: 2019 zararının süresi 2024 sonunda dolmuştur; 2020 zararı 2025'te son kez "
          f"mahsup edilebilir. {fmt(Kz)} − {fmt(z20)} − {fmt(z23)} = {fmt(ans)} TL.")
    return soru(K, "Zarar mahsubu", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2023/3, 2024/1, 2024/3: zarar mahsubu")


# ------------------------------------------------------------------ bağış
def g_bagis(rng, pos):
    p = kisi(rng)
    X = r(rng, 1_000_000, 3_000_000, 200_000)
    lim = X * 5 // 100
    B1 = lim + r(rng, 20_000, 100_000, 10_000) if rng.random() < 0.6 else lim - r(rng, 10_000, lim // 2, 10_000)
    B2 = r(rng, 20_000, 150_000, 10_000)
    ind1 = min(B1, lim)
    ans = X - ind1 - B2
    stem = (f"{ilgi(p)} 2025 yılı beyan edilen geliri (indirimlerden önce) {tl(X)}'dir. Yıl içinde bir belediyeye "
            f"{tl(B1)} nakdi bağış, AFAD aracılığıyla deprem bölgesine {tl(B2)} nakdi bağış yapmış ve bunları "
            f"belgelendirmiştir. Buna göre gelir vergisi matrahı kaç TL'dir?")
    wr = [X - B1 - B2, X - ind1 - min(B2, lim), X - lim - B2 if ind1 != lim else X - B1 - B2, X - ind1, X - X * 10 // 100 - B2]
    ex = (f"Kamu idarelerine yapılan bağışlar beyan edilen gelirin %5'i ({fmt(lim)} TL) ile sınırlıdır: indirilecek "
          f"{fmt(ind1)} TL. AFAD aracılığıyla yapılan bağışların tamamı indirilir. {fmt(X)} − {fmt(ind1)} − {fmt(B2)} = "
          f"{fmt(ans)} TL.")
    return soru(K, "Beyan ve indirimler", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2024/2, 2024/3, 2025/2: bağış indirimi")


# ------------------------------------------------------------------ eğitim-sağlık
def g_egitim(rng, pos):
    p = kisi(rng)
    X = r(rng, 1_000_000, 3_000_000, 200_000)
    lim = X * 10 // 100
    E1 = r(rng, 60_000, lim + 100_000, 10_000)
    E2 = r(rng, 20_000, 120_000, 10_000)
    ind = min(E1, lim)
    ans = X - ind
    stem = (f"{ilgi(p)} 2025 yılı beyan edilen geliri (indirimlerden önce) {tl(X)}'dir. Türkiye'de yaptığı ve belgelediği "
            f"eğitim ve sağlık harcamaları {tl(E1)}, yurt dışında yaptırdığı tedavi için ödediği tutar {tl(E2)}'dir. Buna "
            f"göre gelir vergisi matrahı kaç TL'dir?")
    wr = [X - min(E1 + E2, lim), X - E1 - E2, X - E1, X - X * 5 // 100, X - min(E1, X * 5 // 100)]
    ex = (f"Eğitim ve sağlık harcamaları beyan edilen gelirin %10'u ({fmt(lim)} TL) ile sınırlıdır ve Türkiye'de "
          f"yapılmış olmalıdır; yurt dışı harcama indirilemez. İndirilecek {fmt(ind)} TL; matrah {fmt(ans)} TL.")
    return soru(K, "Beyan ve indirimler", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2025/1: eğitim ve sağlık harcaması indirimi")


GENS = [(g_karma, 14), (g_ucret, 6), (g_kira, 8), (g_msi, 8), (g_deger, 6), (g_arizi, 4), (g_ticari, 8),
        (g_serbest, 6), (g_gecici, 6), (g_tarife, 6), (g_ydmahsup, 4), (g_zarar, 4), (g_bagis, 4), (g_egitim, 4)]
