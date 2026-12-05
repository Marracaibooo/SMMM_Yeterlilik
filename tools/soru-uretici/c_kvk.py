from core import *
import datetime as dt

K = "KVK"
HARF = list("ABCDEFGHKLMNPRSTYZ")


def sirket(rng):
    return f"({rng.choice(HARF)}) AŞ"


def madde(lines):
    return "\n".join("• " + x for x in lines)


def tarih_options(rng, correct, wrongs, pos):
    c = set(d for d in wrongs if d and d != correct)
    pool = sorted(c | {correct})
    if len(pool) < 5:
        return None
    i = pool.index(correct)
    lo = max(0, min(i - pos, len(pool) - 5))
    win = pool[lo:lo + 5]
    if correct not in win:
        return None
    return [uzun_tarih(d) for d in win], win.index(correct)


# ------------------------------------------------------------------ matrah
def g_matrah(rng, pos):
    s = sirket(rng)
    kar = r(rng, 3_000_000, 12_000_000, 500_000)
    ist = r(rng, 200_000, 1_500_000, 100_000)
    sat = r(rng, 400_000, 2_000_000, 400_000) if rng.random() < 0.5 else 0
    emi = r(rng, 500_000, 2_000_000, 500_000) if rng.random() < 0.3 else 0
    pool = [("vergi ziyaı cezası", 20_000, 200_000), ("özel usulsüzlük cezası", 10_000, 100_000),
            ("trafik para cezası", 5_000, 40_000), ("binek otomobillere ait motorlu taşıtlar vergisi", 10_000, 60_000),
            ("örtülü sermaye kapsamındaki faiz", 50_000, 300_000), ("gider yazılan kurumlar vergisi", 100_000, 400_000)]
    items = [(n, r(rng, lo, hi, 10_000)) for n, lo, hi in rng.sample(pool, rng.choice([2, 3]))]
    kkeg = sum(v for _, v in items)
    zarar = r(rng, 200_000, 1_000_000, 100_000) if rng.random() < 0.5 else 0
    eski = r(rng, 100_000, 500_000, 100_000) if zarar and rng.random() < 0.5 else 0
    ist_s = sat * 3 // 4
    m = kar + kkeg - ist - ist_s - emi - zarar
    if m <= 0:
        return None
    lines = [f"Ticari bilanço kârı: {tl(kar)}",
             f"Kâr içinde yer alan, tam mükellef bir kurumdan alınan kâr payı: {tl(ist)}"]
    if sat:
        lines.append(f"Kâr içinde yer alan, 3 yıldır aktifte bulunan iştirak hissesinin satış kazancı (istisna şartları "
                     f"sağlanmıştır): {tl(sat)}")
    if emi:
        lines.append(f"Kâr içinde yer alan, sermaye artırımında hisselerin itibari değerin üzerinde satışından doğan "
                     f"emisyon primi: {tl(emi)}")
    lines.append("Gider yazılan kalemler: " + ", ".join(f"{n} {tl(v)}" for n, v in items))
    if zarar:
        lines.append(f"2022 yılından devreden ve beyannamede gösterilen geçmiş yıl zararı: {tl(zarar)}")
    if eski:
        lines.append(f"2020 yılından devreden geçmiş yıl zararı: {tl(eski)}")
    kv_sor = rng.random() < 0.4
    stem = f"{s}'nin 2026 yılına ilişkin bilgileri aşağıdadır:\n\n{madde(lines)}\n\n"
    stem += ("Buna göre hesaplanan kurumlar vergisi kaç TL'dir? (Asgari kurumlar vergisi dikkate alınmayacaktır.)"
             if kv_sor else "Buna göre 2026 yılı kurumlar vergisi matrahı kaç TL'dir?")
    wr = [m + ist, m - kkeg, kar - ist - ist_s - emi - zarar, m + zarar]
    if sat:
        wr += [m + ist_s, m - (sat - ist_s)]
    if emi:
        wr += [m + emi]
    if eski:
        wr += [m - eski]
    ex = (f"KKEG {fmt(kkeg)} TL kâra eklenir. İştirak kazancı {fmt(ist)} TL" +
          (f", hisse satış kazancının %75'i {fmt(ist_s)} TL" if sat else "") +
          (f", emisyon primi {fmt(emi)} TL" if emi else "") + " istisnadır." +
          (f" 2022 zararı {fmt(zarar)} TL indirilir." if zarar else "") +
          (" 2020 zararının 5 yıllık süresi 2025'te dolduğundan indirilemez." if eski else "") +
          f" Matrah {fmt(m)} TL.")
    if kv_sor:
        ex += f" Kurumlar vergisi %25: {fmt(m // 4)} TL."
        return soru(K, "Kurum kazancı ve KKEG", "Hesaplama", stem,
                    numeric_options(rng, m // 4, [w // 4 for w in wr], pos), ex, "2026/1: KV matrahı ve vergi")
    return soru(K, "Kurum kazancı ve KKEG", "Hesaplama", stem, numeric_options(rng, m, wr, pos), ex,
                "2026/1: KV matrahı (istisnalar, KKEG, zarar)")


# ------------------------------------------------------------------ asgari KV
def g_akv(rng, pos):
    s = sirket(rng)
    kar = r(rng, 4_000_000, 14_000_000, 1_000_000)
    kkeg = r(rng, 100_000, 800_000, 100_000)
    Z = yuvarla((kar + kkeg) * rng.choice([0.2, 0.4, 0.6, 0.7, 0.8]), 100_000)
    normal = (kar + kkeg - Z) // 4
    akv = (kar + kkeg) // 10
    if abs(normal - akv) < 50_000:
        return None
    pay = max(normal, akv)
    gec = yuvarla(pay * rng.uniform(0.3, 0.7), 10_000) if rng.random() < 0.5 else 0
    ans = pay - gec
    stem = (f"{s}'nin 2026 yılı ticari bilanço kârı {tl(kar)}, kanunen kabul edilmeyen giderleri {tl(kkeg)}'dir. "
            f"Kâr içinde, asgari kurumlar vergisi hesabında indirimi mümkün olmayan {tl(Z)} istisna kazanç "
            f"bulunmaktadır.")
    if gec:
        stem += f" Yıl içinde {tl(gec)} geçici vergi ödenmiştir. Buna göre ödenmesi gereken kurumlar vergisi kaç TL'dir?"
    else:
        stem += " Buna göre şirketin 2026 yılı için hesaplanacak kurumlar vergisi kaç TL'dir?"
    wr = [min(normal, akv) - gec, kar // 10 - gec, (kar - Z) // 10 - gec, normal + akv - gec, pay, (kar + kkeg) // 4 - gec]
    ex = (f"Normal hesap: ({fmt(kar)} + {fmt(kkeg)} − {fmt(Z)}) × %25 = {fmt(normal)} TL. Asgari kurumlar vergisi: "
          f"indirim ve istisnalar düşülmeden önceki kazanç ({fmt(kar + kkeg)} TL, KKEG dahil) × %10 = {fmt(akv)} TL. "
          f"Yüksek olan {fmt(pay)} TL hesaplanır" + (f"; geçici vergi düşülünce {fmt(ans)} TL." if gec else "."))
    return soru(K, "Asgari kurumlar vergisi", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2026/2: asgari kurumlar vergisi (kâr + KKEG) × %10")


# ------------------------------------------------------------------ örtülü sermaye
def g_ortulu(rng, pos):
    s = sirket(rng)
    E = rng.choice([1_000_000, 2_000_000, 3_000_000])
    mult = rng.choice([4, 5, 6])
    B = E * mult
    i = rng.choice([30, 40, 50])
    F = B * i // 100
    E2 = E + rng.choice([1, 2]) * E
    OS = B - 3 * E
    KK = F * OS // B
    v = rng.choice(["kkeg", "kkeg", "os", "matrah"])
    stem = (f"{s}'nin 2026 dönem başı öz sermayesi {tl(E)}, dönem sonu öz sermayesi {tl(E2)}'dir. Şirket, %60 "
            f"ortağından (banka veya finans kurumu değildir) yıl başında {tl(B)} borç almış; borç yıl boyunca "
            f"değişmemiş ve bu borç için {tl(F)} faiz gideri yazılmıştır.")
    if v == "os":
        ans = OS
        stem += " Buna göre örtülü sermaye tutarı kaç TL'dir?"
        wr = [B - E, B - 3 * E2 if B > 3 * E2 else B - 2 * E2, B - 2 * E, 3 * E, B]
        ex = f"Sınır dönem başı öz sermayenin üç katıdır: {fmt(3 * E)} TL. Örtülü sermaye {fmt(B)} − {fmt(3 * E)} = {fmt(OS)} TL."
    elif v == "matrah":
        kar = r(rng, 2_000_000, 6_000_000, 500_000)
        ans = kar + KK
        stem += f" Şirketin ticari bilanço kârı {tl(kar)}'dir ve başka düzeltme yoktur. Kurumlar vergisi matrahı kaç TL'dir?"
        wr = [kar, kar + F, kar + F * (B - E) // B, kar - KK, kar + F * (B - 3 * E2) // B if B > 3 * E2 else kar + KK // 2]
        ex = (f"Örtülü sermaye {fmt(OS)} TL; buna isabet eden faiz {fmt(F)} × {fmt(OS)} / {fmt(B)} = {fmt(KK)} TL KKEG "
              f"olarak kâra eklenir: {fmt(ans)} TL.")
    else:
        ans = KK
        stem += " Kanunen kabul edilmeyen gider olarak dikkate alınacak faiz kaç TL'dir?"
        wr = [F, F * (B - E) // B, F * 3 * E // B, F * (B - 3 * E2) // B if B > 3 * E2 else F // 4, OS * i // 200]
        ex = (f"Sınır {fmt(E)} × 3 = {fmt(3 * E)} TL (dönem başı öz sermaye esas alınır). Örtülü sermaye {fmt(OS)} TL; "
              f"isabet eden faiz {fmt(F)} × {fmt(OS)} / {fmt(B)} = {fmt(KK)} TL KKEG'dir ve dönem sonu itibarıyla "
              f"dağıtılmış kâr payı sayılır.")
    return soru(K, "Örtülü sermaye", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2025/1, 2026/2: örtülü sermaye")


# ------------------------------------------------------------------ finansman gider kısıtlaması
def g_fgk(rng, pos):
    s = sirket(rng)
    Y = rng.choice([10_000_000, 20_000_000])
    O = Y * rng.choice([40, 50, 60, 70]) // 100
    F = r(rng, 1_000_000, 3_000_000, 500_000)
    I = r(rng, 200_000, 800_000, 100_000) if rng.random() < 0.7 else 0
    yok = rng.random() < 0.15
    if yok:
        O = Y + r(rng, 1_000_000, 4_000_000, 1_000_000)
    ans = 0 if yok else (F - I) * (Y - O) // Y // 10
    stem = (f"{s}'nin 2026 yılı sonu itibarıyla yabancı kaynakları {tl(Y)}, öz kaynakları {tl(O)}'dir. Yıl içinde "
            f"{tl(F)} finansman gideri oluşmuştur" + (f"; bunun {tl(I)}'si yatırımın maliyetine eklenmiştir" if I else "") +
            ". Finansman gider kısıtlaması nedeniyle kanunen kabul edilmeyecek gider kaç TL'dir?")
    if yok:
        wr = [F // 10, (F - I) // 10, F * 3 // 100 + 10_000]
        ex = "Öz kaynaklar yabancı kaynakları aştığından finansman gider kısıtlaması uygulanmaz."
    else:
        wr = [F * (Y - O) // Y // 10, (F - I) * O // Y // 10, (F - I) // 10, (F - I) * (Y - O) // Y, F * (Y - O) // Y]
        ex = (f"Yatırım maliyetine eklenen kısım hariç finansman gideri {fmt(F - I)} TL. Yabancı kaynağın öz kaynağı aşan "
              f"kısmı {fmt(Y - O)} TL ({fmt(Y - O)}/{fmt(Y)}); isabet eden gider {fmt((F - I) * (Y - O) // Y)} TL; %10'u "
              f"{fmt(ans)} TL KKEG'dir.")
    return soru(K, "Finansman gider kısıtlaması", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2025/1, 2025/3, 2026/2: finansman gider kısıtlaması")


# ------------------------------------------------------------------ binek otomobil
def g_binek(rng, pos):
    s = sirket(rng)
    X = r(rng, 100_000, 400_000, 10_000)
    MTV = r(rng, 10_000, 60_000, 5_000)
    ans = X * 30 // 100 + MTV
    stem = (f"Faaliyeti otomobil kiralama olmayan {s}, şirket müdürünün kullandığı binek otomobil için 2026 yılında "
            f"{tl(X)} akaryakıt, bakım ve sigorta gideri ile {tl(MTV)} motorlu taşıtlar vergisi ödemiş ve tamamını gider "
            f"yazmıştır. Bu giderlerden kanunen kabul edilmeyen gider olarak dikkate alınacak tutar kaç TL'dir?")
    wr = [(X + MTV) * 30 // 100, X * 30 // 100, MTV, X * 70 // 100 + MTV, (X + MTV) * 70 // 100]
    ex = (f"Binek otomobil giderlerinin %30'u ({fmt(X * 30 // 100)} TL) ve binek otomobile ait MTV'nin tamamı "
          f"({fmt(MTV)} TL) KKEG'dir: {fmt(ans)} TL.")
    return soru(K, "Kurum kazancı ve KKEG", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2026/1: binek otomobil giderleri ve MTV")


# ------------------------------------------------------------------ KKEG listesi
def g_kkeg(rng, pos):
    s = sirket(rng)
    kkeg_p = [("Gider yazılan kurumlar vergisi", 100_000, 500_000), ("Vergi ziyaı cezası", 20_000, 150_000),
              ("Özel usulsüzlük cezası", 10_000, 80_000), ("Trafik para cezası", 5_000, 30_000),
              ("Binek otomobile ait MTV", 10_000, 50_000),
              ("İlişkili şirkete emsaline aykırı olarak fazla ödenen bedel (örtülü kazanç)", 50_000, 300_000)]
    ok_p = [("İşyeri kira gideri", 100_000, 600_000), ("Personel ücretleri", 300_000, 1_500_000),
            ("SGK işveren payı", 50_000, 300_000), ("İşyeri binasının emlak vergisi", 10_000, 60_000),
            ("İşle ilgili sözleşmeler için ödenen damga vergisi", 5_000, 40_000),
            ("VUK oranlarına göre ayrılan amortisman", 100_000, 500_000)]
    a = [(n, r(rng, lo, hi, 5_000), 1) for n, lo, hi in rng.sample(kkeg_p, 3)]
    b = [(n, r(rng, lo, hi, 5_000), 0) for n, lo, hi in rng.sample(ok_p, 3)]
    it = a + b
    rng.shuffle(it)
    ans = sum(v for _, v, f in it if f)
    stem = (f"{s}'nin 2026 yılında gider olarak kaydettiği tutarlar arasında aşağıdakiler bulunmaktadır:\n\n" +
            madde([f"{n}: {tl(v)}" for n, v, _ in it]) + "\n\nBuna göre kanunen kabul edilmeyen giderlerin toplamı kaç TL'dir?")
    wr = [ans + v for _, v, f in it if not f] + [ans - v for _, v, f in it if f]
    ex = ("KKEG: " + ", ".join(f"{n.lower()} {fmt(v)}" for n, v, f in it if f) + f" = {fmt(ans)} TL. Diğer kalemler "
          f"işletmeyle ilgili ve gider yazılabilir niteliktedir.")
    return soru(K, "Kurum kazancı ve KKEG", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2026/1: kanunen kabul edilmeyen giderler")


# ------------------------------------------------------------------ bağış
def g_bagis(rng, pos):
    s = sirket(rng)
    X = r(rng, 2_000_000, 8_000_000, 1_000_000)
    lim = X * 5 // 100
    B1 = lim + r(rng, 50_000, 200_000, 50_000) if rng.random() < 0.6 else lim - r(rng, 20_000, lim // 2, 10_000)
    B2 = r(rng, 50_000, 300_000, 50_000)
    ind = min(B1, lim)
    ans = X - ind - B2
    stem = (f"{s}'nin 2026 yılı kurum kazancı (geçmiş yıl zararları düşülmüş, bağışlar indirilmeden önce) {tl(X)}'dir. "
            f"Şirket yıl içinde bir belediyeye {tl(B1)} nakdi bağış, AFAD aracılığıyla afet bölgesine {tl(B2)} nakdi bağış "
            f"yapmıştır. Buna göre kurumlar vergisi matrahı kaç TL'dir?")
    wr = [X - B1 - B2, X - ind, X - lim - min(B2, lim), X - X // 10 - B2]
    ex = (f"Belediyeye yapılan bağış kurum kazancının %5'i ({fmt(lim)} TL) ile sınırlıdır: {fmt(ind)} TL. AFAD "
          f"aracılığıyla yapılan bağışın tamamı indirilir. Matrah {fmt(ans)} TL.")
    return soru(K, "Zarar mahsubu ve indirimler", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "KVK 10: bağış ve yardımlar")


# ------------------------------------------------------------------ kâr payı stopajı
def g_stopaj(rng, pos):
    s = sirket(rng)
    v = rng.choice(["brut", "net", "kurum"])
    B = r(rng, 1_000_000, 6_000_000, 1_000_000)
    if v == "brut":
        ans = B * 15 // 100
        stem = (f"{s}, 2026 yılında gerçek kişi ortaklarına {tl(B)} brüt kâr payı dağıtmıştır. Yapılması gereken "
                f"kâr payı stopajı kaç TL'dir?")
        wr = [B // 10, B // 5, B * 15 // 200, B * 25 // 100]
        ex = f"22.12.2024'ten itibaren kâr payı stopaj oranı %15'tir: {fmt(B)} × %15 = {fmt(ans)} TL."
    elif v == "net":
        N = B * 85 // 100
        ans = B
        stem = (f"{s}, gerçek kişi ortağının eline stopaj sonrası {tl(N)} geçecek şekilde 2026 yılında kâr payı "
                f"dağıtacaktır. Dağıtılması gereken brüt kâr payı kaç TL'dir?")
        wr = [N * 115 // 100, N + N // 10, N * 100 // 90, N * 100 // 80]
        ex = f"Brüt × 0,85 = {fmt(N)} → brüt {fmt(B)} TL (stopaj %15)."
    else:
        ans = 0
        stem = (f"{s}, 2026 yılında tam mükellef bir anonim şirket olan ortağına {tl(B)} kâr payı dağıtmıştır. Bu "
                f"dağıtım nedeniyle yapılması gereken stopaj kaç TL'dir?")
        wr = [B * 15 // 100, B // 10, B // 20]
        ex = "Tam mükellef kurumlara dağıtılan kâr paylarından stopaj yapılmaz."
    return soru(K, "Oran, beyan ve stopaj", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "KVK 15: kâr payı stopajı (%15)")


# ------------------------------------------------------------------ tarihler
def g_tarih(rng, pos):
    s = sirket(rng)
    v = rng.choice(["ozel", "gecici", "tasfiye"])
    if v == "ozel":
        y, m = rng.choice([(2025, 3), (2025, 6), (2025, 8), (2025, 9), (2025, 10), (2025, 11), (2026, 1), (2026, 2),
                           (2026, 3), (2026, 4), (2026, 5), (2026, 6)])
        son = ay_ekle(dt.date(y, m, 1), 1) - dt.timedelta(days=1)
        d = ay_ekle(dt.date(y, m, 25), 4)
        if d.year != 2026 or not is_gunu(d):
            return None
        stem = (f"Özel hesap dönemi tayin edilen {s}'nin hesap dönemi {uzun_tarih(son)} tarihinde sona ermiştir. "
                f"Kurumlar vergisi beyannamesinin verilmesi gereken son gün hangisidir?")
        wr = [ay_ekle(dt.date(y, m, 25), 3), ay_ekle(dt.date(y, m, 25), 5), ay_ekle(dt.date(y, m, 25), 4) - dt.timedelta(days=10),
              ay_ekle(dt.date(y, m, 28), 1), ay_ekle(dt.date(y, m, 30) if m != 2 else dt.date(y, m, 28), 4)]
        ex = "Beyanname, hesap döneminin kapandığı ayı izleyen dördüncü ayın 1'inden 25'i akşamına kadar verilir."
        return soru(K, "Oran, beyan ve stopaj", "Süre-oran", stem, tarih_options(rng, d, wr, pos), ex,
                    "KVK 14: beyan zamanı")
    if v == "gecici":
        donem, d = rng.choice([("Nisan–Haziran", dt.date(2026, 8, 17)), ("Temmuz–Eylül", dt.date(2026, 11, 17))])
        stem = (f"{s}'nin 2026 yılı {donem} geçici vergi dönemine ait beyannamesinin verilmesi gereken son gün hangisidir?")
        wr = [d - dt.timedelta(days=31), d - dt.timedelta(days=3), d + dt.timedelta(days=8), ay_ekle(d, 1),
              dt.date(d.year, d.month, 26), dt.date(d.year, d.month - 1, 28)]
        ex = "Geçici vergi beyannamesi, dönemi izleyen ikinci ayın 17'si akşamına kadar verilir."
        return soru(K, "Oran, beyan ve stopaj", "Süre-oran", stem, tarih_options(rng, d, wr, pos), ex,
                    "Geçici vergi beyan süresi")
    bas = dt.date(2026, rng.randint(1, 10), rng.randint(1, 28))
    d = bas + dt.timedelta(days=30)
    if not is_gunu(d):
        return None
    stem = (f"Tasfiye halindeki {s}'nin tasfiyesi {uzun_tarih(bas)} tarihinde sona ermiştir. Tasfiye sonu "
            f"beyannamesinin verilmesi gereken son gün hangisidir?")
    wr = [bas + dt.timedelta(days=15), bas + dt.timedelta(days=45), ay_ekle(bas, 3), bas + dt.timedelta(days=60),
          bas + dt.timedelta(days=20)]
    ex = "Tasfiye sonu beyannamesi, tasfiyenin sona erdiği tarihten itibaren 30 gün içinde verilir."
    return soru(K, "Tasfiye, birleşme, devir ve bölünme", "Süre-oran", stem, tarih_options(rng, d, wr, pos), ex,
                "2026/2: tasfiye beyannamesi (30 gün)")


# ------------------------------------------------------------------ zarar
def g_zarar(rng, pos):
    s = sirket(rng)
    kar = r(rng, 2_000_000, 6_000_000, 500_000)
    z20 = r(rng, 200_000, 600_000, 100_000)
    z21 = r(rng, 200_000, 600_000, 100_000)
    z23 = r(rng, 200_000, 800_000, 100_000)
    z24 = r(rng, 100_000, 400_000, 100_000)
    ans = kar - z21 - z23
    stem = (f"{s}'nin 2026 yılı kurum kazancı (zarar mahsubu öncesi) {tl(kar)}'dir. Devreden zararları şöyledir: 2020 "
            f"yılı {tl(z20)}, 2021 yılı {tl(z21)}, 2023 yılı {tl(z23)} (bu zararlar ilgili yıl beyannamelerinde "
            f"gösterilmiştir) ve 2024 yılı beyannamesinde gösterilmeyen {tl(z24)}. Buna göre zarar mahsubu sonrası "
            f"kurum kazancı kaç TL'dir?")
    wr = [kar - z20 - z21 - z23, kar - z21 - z23 - z24, kar - z20 - z21 - z23 - z24, kar - z23]
    ex = (f"2020 zararının 5 yıllık süresi 2025'te dolmuştur; beyannamede gösterilmeyen zarar indirilemez. "
          f"{fmt(kar)} − {fmt(z21)} − {fmt(z23)} = {fmt(ans)} TL.")
    return soru(K, "Zarar mahsubu ve indirimler", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "KVK 9: zarar mahsubu")


# ------------------------------------------------------------------ yurt dışı iştirak
def g_ydistirak(rng, pos):
    s = sirket(rng)
    kar = r(rng, 3_000_000, 8_000_000, 500_000)
    X = r(rng, 500_000, 2_000_000, 500_000)
    kosul = [("iştirak payı %40", "iştirak payı %8", "En az %10 iştirak payı şartı sağlanmamıştır."),
             ("hisseler 3 yıldır elde tutulmaktadır", "hisseler 8 aydır elde tutulmaktadır",
              "Kâr payının elde edildiği tarih itibarıyla en az 1 yıl elde tutma şartı sağlanmamıştır."),
             ("iştirakin bulunduğu ülkede kazanç %20 oranında vergilendirilmiştir",
              "iştirakin bulunduğu ülkede kazanç %5 oranında vergilendirilmiştir",
              "Kazancın en az %15 oranında vergi yükü taşıması şartı sağlanmamıştır."),
             ("kâr payı beyanname verme süresi içinde Türkiye'ye transfer edilmiştir",
              "kâr payı Türkiye'ye transfer edilmemiştir", "Kâr payının beyanname süresine kadar Türkiye'ye transfer "
                                                            "edilmesi şartı sağlanmamıştır.")]
    bozuk = rng.choice([None, None, 0, 1, 2, 3])
    parca = [k[1] if i == bozuk else k[0] for i, k in enumerate(kosul)]
    ans = kar if bozuk is not None else kar - X
    stem = (f"{s}'nin 2026 yılı ticari bilanço kârı {tl(kar)}'dir. Kârın {tl(X)}'si, esas faaliyet konusu finansal "
            f"kiralama ve finansman olmayan anonim şirket niteliğindeki yurt dışı iştirakten elde edilen kâr payıdır; "
            + ", ".join(parca) + ". Başka düzeltme yoksa kurumlar vergisi matrahı kaç TL'dir?")
    wr = [kar - X if bozuk is not None else kar, kar - X // 2, kar - X * 3 // 4, kar + X]
    ex = ("Yurt dışı iştirak kazancı istisnası şartları sağlanmıştır; " + f"{fmt(X)} TL istisnadır." if bozuk is None
          else kosul[bozuk][2] + " Kâr payı istisnadan yararlanamaz.") + f" Matrah {fmt(ans)} TL."
    return soru(K, "İştirak kazancı istisnası", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "KVK 5/1-b: yurt dışı iştirak kazancı")


# ------------------------------------------------------------------ iştirak hissesi satışı
def g_satis(rng, pos):
    s = sirket(rng)
    S = r(rng, 800_000, 4_000_000, 400_000)
    kar = r(rng, 3_000_000, 9_000_000, 500_000) + S
    v = rng.choice(["ok", "ok", "sure"])
    if v == "ok":
        ans = kar - S * 3 // 4
        stem = (f"{s}'nin 2026 yılı ticari bilanço kârı {tl(kar)}'dir. Kârın içinde, 2022 yılında edinilen iştirak "
                f"hisselerinin 2026'da satışından doğan {tl(S)} kazanç bulunmaktadır; satış bedeli tahsil edilmiş ve "
                f"kazanç pasifte özel fon hesabına alınmıştır. Başka düzeltme yoksa kurumlar vergisi matrahı kaç TL'dir?")
        wr = [kar - S, kar, kar - S // 2, kar - S // 4]
        ex = f"İki tam yıl aktifte bulunan iştirak hissesi satış kazancının %75'i ({fmt(S * 3 // 4)} TL) istisnadır: {fmt(ans)} TL."
    else:
        ans = kar
        stem = (f"{s}'nin 2026 yılı ticari bilanço kârı {tl(kar)}'dir. Kârın içinde, Şubat 2025'te edinilen iştirak "
                f"hisselerinin Kasım 2026'da satışından doğan {tl(S)} kazanç bulunmaktadır. Başka düzeltme yoksa "
                f"kurumlar vergisi matrahı kaç TL'dir?")
        wr = [kar - S * 3 // 4, kar - S, kar - S // 2]
        ex = "Hisseler iki tam yıl aktifte bulunmadığından satış kazancı istisnası uygulanmaz."
    return soru(K, "Taşınmaz ve iştirak hissesi satış kazancı", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "KVK 5/1-e: iştirak hissesi satış kazancı")


# ------------------------------------------------------------------ geçici vergi
def g_gecici(rng, pos):
    s = sirket(rng)
    fin = rng.random() < 0.3
    oran = 30 if fin else 25
    k1 = r(rng, 1_000_000, 3_000_000, 200_000)
    k2 = k1 + r(rng, 400_000, 2_000_000, 200_000)
    ans = (k2 - k1) * oran // 100
    tur = "Bir finansal kiralama şirketi olan " if fin else ""
    stem = (f"{tur}{s}'nin 2026 yılı kümülatif geçici vergi matrahları Ocak–Mart {tl(k1)}, Ocak–Haziran {tl(k2)}'dir. "
            f"Birinci dönem geçici vergisi ödenmiştir. İkinci dönem için ödenecek geçici vergi kaç TL'dir?")
    wr = [k2 * oran // 100, (k2 - k1) * (55 - oran) // 100, (k2 - k1) * 15 // 100, k1 * oran // 100]
    ex = (f"Kurumlarda geçici vergi oranı kurumlar vergisi oranıdır (%{oran}). {fmt(k2)} × %{oran} − {fmt(k1)} × %{oran} "
          f"= {fmt(ans)} TL.")
    return soru(K, "Oran, beyan ve stopaj", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "Kurumlarda geçici vergi")


GENS = [(g_matrah, 10), (g_akv, 8), (g_ortulu, 6), (g_fgk, 6), (g_binek, 5), (g_kkeg, 6), (g_bagis, 4),
        (g_stopaj, 4), (g_tarih, 6), (g_zarar, 4), (g_ydistirak, 4), (g_satis, 4), (g_gecici, 4)]
