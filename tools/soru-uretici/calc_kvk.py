from core import *

K = "KVK"
HARF = list("ABCDEFGHKLMNPRSTYZ")


def sirket(rng):
    return f"({rng.choice(HARF)}) AŞ"


def g_matrah(rng, pos):
    s = sirket(rng)
    kar = r(rng, 3_000_000, 12_000_000, 100_000)
    ist = r(rng, 200_000, 1_500_000, 50_000)
    sat = r(rng, 400_000, 2_000_000, 100_000) if rng.random() < 0.6 else 0
    pool = [("VUK usulsüzlük cezası", 10_000, 80_000), ("trafik para cezası", 5_000, 40_000),
            ("binek otomobilin motorlu taşıtlar vergisi", 10_000, 60_000),
            ("vergi ziyaı cezası", 20_000, 200_000), ("özel usulsüzlük cezası", 10_000, 100_000)]
    items = [(n, r(rng, lo, hi, 5_000)) for n, lo, hi in rng.sample(pool, rng.choice([2, 3]))]
    kkeg = sum(v for _, v in items)
    zarar = r(rng, 100_000, 800_000, 50_000) if rng.random() < 0.5 else 0
    ist_s = sat * 3 // 4
    m = kar + kkeg - ist - ist_s - zarar
    kv_sor = rng.random() < 0.5
    kalem = ", ".join(f"{tl(v)} {n}" for n, v in items)
    stem = (f"{s}'nin 2026 yılı ticari bilanço kârı {tl(kar)}'dir. Kârın içinde tam mükellef bir kurumdan alınan "
            f"{tl(ist)} kâr payı")
    if sat:
        stem += f" ile iki tam yıldan fazla aktifte bulunan iştirak hissesinin satışından doğan ve istisna şartları sağlanan {tl(sat)} kazanç"
    stem += f" vardır. Gider yazılan kalemler arasında {kalem} bulunmaktadır."
    if zarar:
        stem += f" Şirketin 2022 yılına ait, beyannamede gösterilmiş {tl(zarar)} geçmiş yıl zararı vardır."
    if kv_sor:
        stem += " Buna göre hesaplanan kurumlar vergisi kaç TL'dir? (Asgari kurumlar vergisi dikkate alınmayacaktır.)"
    else:
        stem += " Buna göre 2026 yılı kurumlar vergisi matrahı kaç TL'dir?"
    wr = [m + ist, m - kkeg, kar + kkeg, kar - ist - ist_s - zarar]
    if sat:
        wr += [m + ist_s, m - (sat - ist_s)]
    if zarar:
        wr += [m + zarar]
    exp = (f"KKEG: {' + '.join(fmt(v) for _, v in items)} = {fmt(kkeg)} TL (para ve vergi cezaları ile binek otomobil MTV'si gider yazılamaz). "
           f"İstisnalar: iştirak kazancı {fmt(ist)} TL")
    if sat:
        exp += f" ve satış kazancının %75'i {fmt(ist_s)} TL"
    exp += "."
    if zarar:
        exp += f" 2022 zararı beş yıllık süre içinde olduğu için {fmt(zarar)} TL indirilir."
    exp += f" Matrah: {fmt(kar)} + {fmt(kkeg)} − {fmt(ist)}"
    if sat:
        exp += f" − {fmt(ist_s)}"
    if zarar:
        exp += f" − {fmt(zarar)}"
    exp += f" = {fmt(m)} TL."
    if kv_sor:
        exp += f" Kurumlar vergisi %25 ile {fmt(m * 0.25)} TL."
        return soru(K, "Kurum kazancı ve KKEG", "Hesaplama", stem,
                    numeric_options(rng, m * 0.25, [w * 0.25 for w in wr], pos), exp, "2026/1: KV matrahı")
    return soru(K, "Kurum kazancı ve KKEG", "Hesaplama", stem, numeric_options(rng, m, wr, pos), exp,
                "2026/1: KV matrahı (iştirak kazancı, KKEG, zarar)")


def g_akv(rng, pos):
    s = sirket(rng)
    kar = r(rng, 3_000_000, 15_000_000, 100_000)
    yd = yuvarla(kar * rng.uniform(0.3, 0.85), 100_000)
    ist = yuvarla(kar * rng.uniform(0, 0.12), 50_000)
    kkeg = r(rng, 50_000, 400_000, 10_000)
    kvm = max(0, kar + kkeg - yd - ist)
    kv = kvm * 0.25
    akvm = kar + kkeg - ist
    akv = akvm * 0.10
    if abs(kv - akv) < 20_000:
        return None
    pay = max(kv, akv)
    stem = (f"{s}'nin 2026 yılı ticari bilanço kârı {tl(kar)}'dir. Kârın {tl(yd)}'si yurt dışında yapılan inşaat "
            f"işlerinden elde edilen ve 5/1-h kapsamında istisna olan kazanç")
    if ist:
        stem += f", {tl(ist)}'si tam mükellef bir iştirakten alınan kâr payıdır"
    else:
        stem += "dır"
    stem += f". Kanunen kabul edilmeyen giderler toplamı {tl(kkeg)}'dir. Şirketin 2026 yılı için ödeyeceği kurumlar vergisi kaç TL'dir? (Geçici vergi ödemesi yoktur.)"
    wr = [kv if pay == akv else akv, (kar + kkeg) * 0.10, (kar + kkeg - yd - ist) * 0.10, kv + akv,
          (kar + kkeg - ist) * 0.25]
    exp = (f"Normal hesap: {fmt(kar)} + {fmt(kkeg)} − {fmt(yd)}" + (f" − {fmt(ist)}" if ist else "") +
           f" = {fmt(kvm)} TL; %25 ile {fmt(kv)} TL. Asgari kurumlar vergisi: matrahtan yalnızca kanunda sayılan "
           f"istisnalar düşülür; yurt içi iştirak kazancı düşülebilir, yurt dışı inşaat kazancı düşülemez: "
           f"{fmt(akvm)} × %10 = {fmt(akv)} TL. Yüksek olan {fmt(pay)} TL ödenir.")
    return soru(K, "Asgari kurumlar vergisi", "Hesaplama", stem, numeric_options(rng, pay, wr, pos), exp,
                "2026/2: asgari kurumlar vergisi")


def g_ortulu(rng, pos):
    s = sirket(rng)
    E = r(rng, 1_000_000, 8_000_000, 500_000)
    banka = rng.random() < 0.25
    mult = rng.choice([2, 2.5, 3.5, 4, 4.5, 5, 6])
    B = yuvarla(E * mult, 500_000)
    pay = rng.choice([20, 30, 40, 51, 60, 75])
    if banka:
        Beff = B / 2
        OS = int(max(0, Beff - 3 * E))
        stem = (f"{s}'nin 2026 dönem başı öz sermayesi {tl(E)}'dir. Şirket, %{pay} ortağı olan X Bankası'ndan yıl "
                f"başında {tl(B)} kredi kullanmış ve borç yıl boyunca değişmemiştir; başka ilişkili kişi borcu yoktur. "
                f"Örtülü sermaye tutarı kaç TL'dir?")
        wr = [max(0, B - 3 * E), B - E, Beff, 3 * E, max(0, Beff - E)]
        exp = (f"İlişkili kişi banka olduğundan borcun yarısı ({fmt(Beff)} TL) dikkate alınır. Sınır: dönem başı öz "
               f"sermayenin üç katı, {fmt(3 * E)} TL. " + (f"Aşan {fmt(OS)} TL örtülü sermayedir." if OS else
                                                         "Sınır aşılmadığından örtülü sermaye oluşmaz."))
        return soru(K, "Örtülü sermaye", "Hesaplama", stem, numeric_options(rng, OS, wr, pos), exp, "2026/2: örtülü sermaye")
    OS = int(max(0, B - 3 * E))
    F = yuvarla(B * rng.choice([0.25, 0.3, 0.35, 0.4, 0.45, 0.5]), 10_000)
    stem = (f"{s}'nin 2026 dönem başı öz sermayesi {tl(E)}'dir. Şirket, %{pay} ortağından (banka değil) yıl başında "
            f"{tl(B)} borç almış, borç yıl boyunca değişmemiştir. Bu borç için {tl(F)} faiz gideri yazılmıştır.")
    if OS and rng.random() < 0.6:
        KK = int(round(F * OS / B))
        stem += " Kanunen kabul edilmeyen gider olarak dikkate alınacak faiz kaç TL'dir?"
        wr = [F, F * (B - E) / B, F * 3 * E / B, F * OS / (3 * E), OS * 0.1]
        exp = (f"Sınır {fmt(E)} × 3 = {fmt(3 * E)} TL; örtülü sermaye {fmt(B)} − {fmt(3 * E)} = {fmt(OS)} TL. "
               f"Faizin örtülü sermayeye isabet eden kısmı {fmt(F)} × {fmt(OS)} / {fmt(B)} = {fmt(KK)} TL KKEG'dir ve "
               f"dönem sonunda dağıtılmış kâr payı sayılır.")
        return soru(K, "Örtülü sermaye", "Hesaplama", stem, numeric_options(rng, KK, wr, pos), exp, "2026/2: örtülü sermaye")
    stem += " Örtülü sermaye tutarı kaç TL'dir?"
    wr = [B - E, B, 3 * E, max(0, B - 2 * E), max(0, B - 4 * E) or None]
    exp = (f"Sınır, dönem başı öz sermayenin üç katıdır: {fmt(3 * E)} TL. " +
           (f"Aşan {fmt(OS)} TL örtülü sermayedir." if OS else "Borç sınırı aşmadığından örtülü sermaye oluşmaz."))
    return soru(K, "Örtülü sermaye", "Hesaplama", stem, numeric_options(rng, OS, wr, pos), exp, "2026/2: örtülü sermaye")


def g_fgk(rng, pos):
    s = sirket(rng)
    YK = r(rng, 4_000_000, 40_000_000, 1_000_000)
    asim = rng.random() < 0.85
    OK = yuvarla(YK * (rng.uniform(0.2, 0.8) if asim else rng.uniform(1.05, 1.5)), 500_000)
    FG = r(rng, 500_000, 6_000_000, 50_000)
    Y = yuvarla(FG * rng.uniform(0.1, 0.4), 50_000) if rng.random() < 0.3 else 0
    fin = rng.random() < 0.08
    if fin:
        s = f"Finansman şirketi olan {s}"
    stem = (f"{s}'nin 2026 sonunda yabancı kaynakları {tl(YK)}, öz kaynakları {tl(OK)}'dir. Yıl içinde katlanılan "
            f"finansman gideri {tl(FG)}'dir")
    stem += f"; bunun {tl(Y)}'si yatırımın maliyetine eklenmiştir." if Y else "; yatırım maliyetine eklenen kısım yoktur."
    stem += " Finansman gider kısıtlaması nedeniyle KKEG olarak dikkate alınacak tutar kaç TL'dir?"
    if fin or YK <= OK:
        KK = 0
    else:
        KK = int(round((FG - Y) * (YK - OK) / YK * 0.10))
    wr = [FG * 0.10, (FG - Y) * (YK - OK) / YK if YK > OK else FG * 0.05, FG * (YK - OK) / YK * 0.10 if YK > OK else FG * 0.02,
          (FG - Y) * 0.10, (FG - Y) * OK / YK * 0.10]
    if fin:
        exp = "Finansman şirketleri, bankalar, finansal kiralama ve faktoring şirketleri kısıtlamanın kapsamı dışındadır; KKEG yoktur."
    elif YK <= OK:
        exp = "Yabancı kaynaklar öz kaynakları aşmadığı için kısıtlama uygulanmaz."
    else:
        exp = (f"Aşan kısım oranı ({fmt(YK)} − {fmt(OK)}) / {fmt(YK)}. Kısıtlamaya konu gider {fmt(FG - Y)} TL"
               + (" (yatırım maliyetine eklenen kısım hariç)" if Y else "") +
               f"; KKEG = {fmt(FG - Y)} × ({fmt(YK - OK)} / {fmt(YK)}) × %10 = {fmt(KK)} TL.")
    return soru(K, "Finansman gider kısıtlaması", "Hesaplama", stem, numeric_options(rng, KK, wr, pos), exp,
                "2026/2: finansman gider kısıtlaması")


def g_satis(rng, pos):
    s = sirket(rng)
    tur = rng.choice(["hisse", "hisse", "tas_once", "tas_once", "tas_sonra", "hisse_kisa"])
    mal = r(rng, 500_000, 4_000_000, 100_000)
    kaz = r(rng, 400_000, 5_000_000, 100_000)
    sat = mal + kaz
    if tur == "hisse":
        alis, oran, ne = f"{rng.choice([2019, 2020, 2021, 2022, 2023])} yılında aldığı iştirak hisselerini", 0.75, "iştirak hissesi"
    elif tur == "tas_once":
        alis, oran, ne = f"{rng.choice([2017, 2018, 2019, 2020, 2021, 2022])} yılında aldığı arsayı", 0.25, "taşınmaz"
    elif tur == "tas_sonra":
        alis, oran, ne = f"{rng.choice(['Eylül 2023', 'Mart 2024', 'Ocak 2024'])}'te aldığı dükkânı", 0.0, "taşınmaz"
    else:
        alis, oran, ne = f"{rng.choice(['Şubat 2025', 'Nisan 2025', 'Haziran 2025'])}'te aldığı iştirak hisselerini", 0.0, "iştirak hissesi"
    stem = (f"{s}, {alis} Ağustos 2026'da {tl(sat)}'ye peşin satmıştır. Kıymetin kayıtlı değeri {tl(mal)}'dir; "
            f"özel fon ve tahsil şartları sağlanmıştır.")
    ist = int(kaz * oran)
    if rng.random() < 0.5:
        stem += " Satış kazancının kurumlar vergisinden istisna edilecek kısmı kaç TL'dir?"
        cor = ist
    else:
        stem += " Satış kazancının kurumlar vergisine tabi tutulacak kısmı kaç TL'dir?"
        cor = kaz - ist
    wr = [kaz * 0.75, kaz * 0.5, kaz * 0.25, kaz, sat * 0.75, 0, kaz * 0.25 if cor != kaz * 0.25 else kaz * 0.5]
    if tur == "hisse":
        why = "İki tam yıldan fazla aktifte kalan iştirak hisselerinde satış kazancının %75'i istisnadır."
    elif tur == "tas_once":
        why = "15.07.2023'ten önce edinilip iki tam yıl aktifte kalan taşınmazlarda istisna oranı %25'tir."
    elif tur == "tas_sonra":
        why = "15.07.2023'ten sonra edinilen taşınmazların satış kazancı istisnadan yararlanamaz; kazancın tamamı vergiye tabidir."
    else:
        why = "Hisseler iki tam yıl (730 gün) aktifte kalmadığı için istisna uygulanmaz; kazancın tamamı vergiye tabidir."
    exp = f"Satış kazancı {fmt(sat)} − {fmt(mal)} = {fmt(kaz)} TL. {why} İstisna {fmt(ist)} TL, vergiye tabi kısım {fmt(kaz - ist)} TL."
    return soru(K, "İstisnalar (5/1-e)", "Hesaplama", stem, numeric_options(rng, cor, wr, pos), exp, "KVK 5/1-e")


def g_stopaj(rng, pos):
    s = sirket(rng)
    D = r(rng, 500_000, 5_000_000, 100_000)
    a = rng.choice([20, 30, 40, 50, 60])
    rem = 100 - a
    c = rng.choice([0, 10, 20]) if rem > 30 else 0
    b = rem - c
    st = int(D * (b + c) / 100 * 0.15)
    stem = (f"{s}, 2026'da 2025 kârından {tl(D)} nakit kâr payı dağıtmıştır. Ortaklık yapısı şöyledir: tam mükellef (Y) AŞ %{a}, "
            f"tam mükellef gerçek kişi ortaklar %{b}")
    if c:
        stem += f", Türkiye'de işyeri bulunmayan dar mükellef bir kurum %{c}"
    stem += ". Çifte vergilendirmeyi önleme anlaşması dikkate alınmayacaktır. Şirketin yapacağı kâr payı stopajı toplamı kaç TL'dir?"
    wr = [D * 0.15, D * b / 100 * 0.15, D * (b + c) / 100 * 0.075, D * a / 100 * 0.15, D * (b + c) / 100 * 0.10]
    exp = (f"Tam mükellef kuruma dağıtılan kâr payından stopaj yapılmaz. Gerçek kişilere" + (" ve dar mükellef kuruma" if c else "") +
           f" düşen {fmt(D * (b + c) / 100)} TL üzerinden %15 ile {fmt(st)} TL stopaj yapılır.")
    return soru(K, "Kâr dağıtımı stopajı", "Hesaplama", stem, numeric_options(rng, st, wr, pos), exp, "GVK 94/6-b")


def g_indirimli(rng, pos):
    s = sirket(rng)
    X = r(rng, 500_000, 6_000_000, 100_000)
    Y = r(rng, 500_000, 6_000_000, 100_000)
    Z = r(rng, 0, 3_000_000, 100_000)
    kv = int(X * 0.20 + Y * 0.24 + Z * 0.25)
    stem = (f"Sanayi sicil belgesine sahip {s}'nin 2026 kurum kazancı şöyledir: dışarıdan satın aldığı malların "
            f"ihracatından {tl(X)}, kendi ürettiği malların yurt içi satışından {tl(Y)}")
    stem += f", diğer faaliyetlerden {tl(Z)}." if Z else "."
    stem += " Hesaplanan kurumlar vergisi kaç TL'dir? (Asgari kurumlar vergisi ve geçici vergi dikkate alınmayacaktır.)"
    wr = [(X + Y + Z) * 0.25, X * 0.20 + (Y + Z) * 0.25, X * 0.25 + Y * 0.24 + Z * 0.25, (X + Y) * 0.20 + Z * 0.25,
          X * 0.20 + Y * 0.125 + Z * 0.25]
    exp = (f"2026'da münhasıran ihracat kazancına oran 5 puan indirimli (%20), sanayi sicil belgeli üretim kazancına 1 puan "
           f"indirimli (%24), diğer kazanca %25 uygulanır: {fmt(X)} × %20 + {fmt(Y)} × %24" + (f" + {fmt(Z)} × %25" if Z else "") +
           f" = {fmt(kv)} TL. %12,5 üretim oranı 2027'den itibaren geçerlidir.")
    return soru(K, "Oranlar", "Hesaplama", stem, numeric_options(rng, kv, wr, pos), exp, "KVK 32 (2026 oranları)")


def g_bagis(rng, pos):
    s = sirket(rng)
    M = r(rng, 2_000_000, 10_000_000, 100_000)
    B = yuvarla(M * rng.uniform(0.02, 0.09), 10_000)
    O = r(rng, 50_000, 500_000, 10_000) if rng.random() < 0.5 else 0
    ind = min(B, M * 0.05) + O
    mat = int(M - ind)
    stem = (f"{s}'nin bağış indirimi öncesi kurum kazancı (KKEG eklenmiş, istisnalar ve zararlar düşülmüş) {tl(M)}'dir. "
            f"Şirket yıl içinde kamu yararına çalışan bir derneğe makbuz karşılığı {tl(B)} nakdi bağış yapmıştır")
    stem += f"; ayrıca belediyeye okul inşası için {tl(O)} bağışlamıştır." if O else "."
    stem += " Kurumlar vergisi matrahı kaç TL'dir?"
    wr = [M - B - O, M - M * 0.05 - O, M - min(B, M * 0.10) - O, M, M - min(B, M * 0.05), M - B]
    exp = (f"Kamu yararına çalışan derneğe yapılan bağış kurum kazancının %5'i ({fmt(M * 0.05)} TL) ile sınırlıdır: "
           f"indirilecek {fmt(min(B, M * 0.05))} TL." + (f" Belediyeye okul inşası bağışının tamamı ({fmt(O)} TL) indirilir." if O else "") +
           f" Matrah {fmt(M)} − {fmt(ind)} = {fmt(mat)} TL.")
    return soru(K, "İndirimler (md. 10)", "Hesaplama", stem, numeric_options(rng, mat, wr, pos), exp, "KVK 10")


def g_sponsor(rng, pos):
    s = sirket(rng)
    M = r(rng, 2_000_000, 9_000_000, 100_000)
    A = r(rng, 100_000, 600_000, 10_000)
    P = r(rng, 100_000, 800_000, 10_000)
    mat = int(M - A - P / 2)
    stem = (f"{s}'nin sponsorluk indirimi öncesi kurum kazancı {tl(M)}'dir. Şirket amatör spor dalında {tl(A)}, "
            f"profesyonel spor dalında {tl(P)} sponsorluk harcaması yapmıştır. Kurumlar vergisi matrahı kaç TL'dir?")
    wr = [M - A - P, M - A / 2 - P, M - (A + P) / 2, M - A, M - P / 2]
    exp = f"Amatör spor harcamasının tamamı, profesyonel spor harcamasının %50'si indirilir: {fmt(M)} − {fmt(A)} − {fmt(P / 2)} = {fmt(mat)} TL."
    return soru(K, "İndirimler (md. 10)", "Hesaplama", stem, numeric_options(rng, mat, wr, pos), exp, "KVK 10/1-b")


def _gun_sec(rng, ofs, yil=2026):
    for _ in range(200):
        d = dt.date(yil, rng.randint(1, 10), rng.randint(1, 28))
        if is_gunu(d) and is_gunu(d + dt.timedelta(days=ofs)):
            return d
    return None


def g_tarih(rng, pos):
    tur = rng.choice(["ozel", "ozel", "birlesme", "tasfiye", "gecici"])
    if tur == "ozel":
        cm = rng.choice([3, 4, 5, 6, 8, 9])
        bm = (cm + 4 - 1) % 12 + 1
        yil_b = 2026 if cm + 4 <= 12 else 2027
        bas = AYLAR[cm % 12]
        stem = (f"Özel hesap dönemi kullanan (K) AŞ'nin hesap dönemi 1 {bas} 2025 – {AYLAR[cm - 1]} 2026 sonudur. "
                f"Bu döneme ait kurumlar vergisi beyannamesi hangi tarihler arasında verilmelidir?")
        pool = []
        for k in range(1, 9):
            m = (cm + k - 1) % 12 + 1
            yy = 2026 if cm + k <= 12 else 2027
            pool.append(f"1-25 {AYLAR[m - 1]} {yy}")
        cor = f"1-25 {AYLAR[bm - 1]} {yil_b}"
        exp = ("Beyanname, hesap döneminin kapandığı ayı izleyen dördüncü ayın 1'inden 25'i akşamına kadar verilir; "
               f"dönem {AYLAR[cm - 1]} sonunda kapandığı için süre {cor} arasıdır. Vergi aynı ayın sonuna kadar ödenir.")
        return soru(K, "Beyan ve ödeme", "Süre-Oran", stem, ordered_options(cor, pool, pos), exp, "KVK 14")
    if tur in ("birlesme", "tasfiye"):
        d = _gun_sec(rng, 30)
        if d is None:
            return None
        son = d + dt.timedelta(days=30)
        ofs = [7, 10, 15, 20, 25, 30, 35, 45, 60, 90]
        pool = [tarih(d + dt.timedelta(days=o)) for o in ofs]
        if tur == "birlesme":
            stem = (f"(P) AŞ, (R) AŞ'yi KVK md. 19-20 şartlarına uygun olarak devralmış; birleşme {uzun_tarih(d)} tarihinde "
                    f"ticaret siciline tescil edilmiştir. (R) AŞ'nin birleşme tarihine kadarki kazancına ait beyanname en geç hangi tarihte verilmelidir?")
            exp = (f"Devir hâlinde beyanname, birleşmenin ticaret siciline tescil edildiği tarihten itibaren 30 gün içinde devrolan "
                   f"ve devralan kurumca birlikte verilir: {tarih(son)}.")
            ref = "KVK 20"
        else:
            stem = (f"Tasfiye hâlindeki (T) Ltd.'nin tasfiyesinin sona ermesi {uzun_tarih(d)} tarihinde ticaret siciline tescil "
                    f"edilmiştir. Tasfiyenin sona erdiği döneme ait tasfiye beyannamesi en geç hangi tarihte verilmelidir?")
            exp = (f"Tasfiyenin sona erdiği döneme ait beyanname, tasfiyenin sonuçlandığı (tescil edildiği) tarihten itibaren 30 gün "
                   f"içinde verilir: {tarih(son)}. Ara tasfiye dönemlerinin beyannameleri normal sürede verilir.")
            ref = "2026/2: tasfiye beyan süresi"
        return soru(K, "Tasfiye, birleşme, devir", "Süre-Oran", stem, ordered_options(tarih(son), pool, pos), exp, ref)
    q = rng.choice([1, 2, 3, 4])
    donem = {1: "Ocak-Mart", 2: "Nisan-Haziran", 3: "Temmuz-Eylül", 4: "Ekim-Aralık"}[q]
    cor = {1: "17 Mayıs 2026", 2: "17 Ağustos 2026", 3: "17 Kasım 2026", 4: "Bu dönem için geçici vergi beyannamesi verilmez"}[q]
    wrongs = ["17 Mayıs 2026", "17 Ağustos 2026", "17 Kasım 2026", "17 Şubat 2027", "25 Nisan 2026", "28 Haziran 2026",
              "Bu dönem için geçici vergi beyannamesi verilmez", "26 Ocak 2027"]
    stem = (f"Kurumlar vergisi mükellefi (G) AŞ'nin 2026 yılı {donem} geçici vergi dönemine ait beyannamenin kanuni verilme süresinin "
            f"son günü hangisidir? (Hafta sonu ve resmî tatil kaydırması dikkate alınmayacaktır.)")
    exp = ("Geçici vergi, üç aylık dönemi izleyen ikinci ayın 17'sine kadar beyan edilip ödenir; dördüncü dönem için geçici vergi "
           "beyannamesi verilmez." + (f" {donem} dönemi için son gün {cor}'dır." if q < 4 else ""))
    return soru(K, "Beyan ve ödeme", "Süre-Oran", stem, text_options(rng, cor, wrongs, pos), exp, "KVK 32")


def g_devralinan(rng, pos):
    Z = r(rng, 500_000, 4_000_000, 100_000)
    E = r(rng, 300_000, 4_000_000, 100_000)
    if Z == E:
        return None
    cond = rng.choice(["ok", "ok", "ok", "bes", "beyan"])
    stem = (f"(S) AŞ, 2026'da (T) AŞ'yi devralmıştır. (T) AŞ'nin devir tarihindeki öz sermayesi {tl(E)}, son beş yılda beyan "
            f"ettiği ve süresi dolmamış zararları toplamı {tl(Z)}'dir.")
    if cond == "ok":
        stem += " Son beş yılın beyannameleri süresinde verilmiş, (S) AŞ devralınan faaliyete en az beş yıl devam edecektir."
        cor = min(Z, E)
        exp = f"Üç şart da sağlanmıştır. Devralınan zarar, devralınan kurumun öz sermayesiyle sınırlıdır: {fmt(cor)} TL mahsup edilebilir."
    elif cond == "bes":
        stem += " Beyannameler süresinde verilmiştir; ancak (S) AŞ devralınan faaliyeti iki yıl sonra durduracaktır."
        cor = 0
        exp = "Devralınan faaliyete devir tarihinden itibaren en az beş yıl devam edilmesi şartı sağlanmadığından zarar mahsup edilemez."
    else:
        stem += " Ancak (T) AŞ'nin iki yıla ait kurumlar vergisi beyannamesi kanuni süresinden sonra verilmiştir."
        cor = 0
        exp = "Son beş yıla ait beyannamelerin kanuni süresinde verilmiş olması şartı sağlanmadığından devralınan zarar mahsup edilemez."
    stem += " (S) AŞ'nin mahsup edebileceği devralınan zarar en fazla kaç TL'dir?"
    wr = [Z, E, abs(Z - E), min(Z, E) // 2, max(Z, E), 0]
    return soru(K, "Tasfiye, birleşme, devir", "Hesaplama", stem, numeric_options(rng, cor, wr, pos), exp, "KVK 20")


def g_zarar(rng, pos):
    y0 = rng.choice([2020, 2021, 2021, 2022, 2022])
    Z = r(rng, 600_000, 3_000_000, 100_000)
    yillar = list(range(y0 + 1, 2026))
    kar = {y: (r(rng, 0, 800_000, 50_000) if rng.random() < 0.6 else 0) for y in yillar}
    kalan = Z
    for y in yillar:
        if y <= y0 + 5:
            kalan -= min(kalan, kar[y])
    P = r(rng, 400_000, 3_000_000, 100_000)
    gecerli = (2026 <= y0 + 5)
    cor = min(kalan, P) if gecerli else 0
    liste = ", ".join(f"{y}: {fmt(kar[y]) + ' TL kazanç' if kar[y] else 'kazanç yok'}" for y in yillar)
    stem = (f"(F) AŞ, {y0} hesap dönemi için {tl(Z)} zarar beyan etmiştir. Sonraki yıllarda beyan edilen sonuçlar şöyledir: "
            f"{liste}. 2026'da {tl(P)} kurum kazancı elde eden şirketin 2026 matrahından indirebileceği geçmiş yıl zararı kaç TL'dir?")
    wr = [Z, kalan, min(Z, P), P, max(0, kalan - P) or None, 0]
    exp = (f"{y0} zararı {y0 + 1}-{y0 + 5} yıllarında mahsup edilebilir. " +
           (f"Önceki yıllardaki mahsuplardan sonra kalan {fmt(kalan)} TL'nin 2026 kazancını aşmayan kısmı ({fmt(cor)} TL) indirilir." if gecerli
            else f"Beş yıllık süre {y0 + 5} sonunda dolduğu için 2026'da indirilebilecek zarar yoktur."))
    return soru(K, "Zarar mahsubu", "Hesaplama", stem, numeric_options(rng, cor, wr, pos), exp, "2026/1: KV matrahı (zarar)")


def g_ydistirak(rng, pos):
    D = r(rng, 400_000, 4_000_000, 100_000)
    fail = rng.choice([None, None, "pay", "sure", "yuk", "transfer"])
    pay = 8 if fail == "pay" else rng.choice([10, 15, 25, 40, 60])
    ay = 10 if fail == "sure" else rng.choice([14, 18, 26, 40])
    yuk = 12 if fail == "yuk" else rng.choice([15, 19, 21, 25, 30])
    tr = ("kurumlar vergisi beyannamesinin verilmesi gereken tarihten sonra" if fail == "transfer"
          else "kurumlar vergisi beyannamesinin verilmesi gereken tarihten önce")
    stem = (f"Tam mükellef (M) AŞ, ödenmiş sermayesindeki payı %{pay} olan ve paylarını {ay} aydır kesintisiz elinde tuttuğu "
            f"Alman GmbH'dan (üretim şirketi) 2026'da {tl(D)} kâr payı almıştır. İştirak kazancı Almanya'da %{yuk} oranında vergi yükü taşımaktadır ve kâr payı {tr} "
            f"Türkiye'ye transfer edilmiştir. Bu kâr payının kurumlar vergisi matrahına girecek kısmı kaç TL'dir?")
    cor = D if fail else 0
    wr = [0, D, D // 2, D // 4, D * 3 // 4]
    neden = {None: "Bütün şartlar (anonim/limited nitelik, en az %10 pay, en az 1 yıl, en az %15 vergi yükü, süresinde transfer) sağlandığından kâr payının tamamı istisnadır; matraha girecek tutar 0'dır.",
             "pay": "Pay oranı %10'un altında olduğu için 5/1-b istisnası uygulanmaz; kâr payının tamamı matraha girer.",
             "sure": "Paylar en az bir yıl kesintisiz elde tutulmadığı için istisna uygulanmaz; kâr payının tamamı matraha girer.",
             "yuk": "Vergi yükü %15'in altında olduğu için istisna uygulanmaz; kâr payının tamamı matraha girer.",
             "transfer": "Kâr payı beyanname verme süresine kadar Türkiye'ye transfer edilmediği için istisna uygulanmaz; tamamı matraha girer."}[fail]
    return soru(K, "İstisnalar (5/1-b)", "Hesaplama", stem, numeric_options(rng, cor, wr, pos), neden, "KVK 5/1-b")


GENS = [(g_matrah, 14), (g_akv, 10), (g_ortulu, 10), (g_fgk, 8), (g_satis, 10), (g_stopaj, 6), (g_indirimli, 6),
        (g_bagis, 5), (g_sponsor, 4), (g_tarih, 10), (g_devralinan, 5), (g_zarar, 6), (g_ydistirak, 6)]
