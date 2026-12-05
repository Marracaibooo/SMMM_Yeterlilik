from core import *
from c_kvk import tarih_options, madde
import datetime as dt

HARF = list("ABCDEFGHKLMNPRSTYZ")


def kim(rng):
    return f"Bay ({rng.choice(HARF)})"


def ilgi(ad):
    return ad + ("'nın" if ad.strip()[-2] in "AK" else "'nin")


def yonelme(ad):
    return ad + ("'ya" if ad.strip()[-2] in "AK" else "'ye")


def gun_tarih(rng, ay_lo=1, ay_hi=11):
    return dt.date(2026, rng.randint(ay_lo, ay_hi), rng.randint(1, 28))


# =================================================================== VUK
def g_vuk_fatura(rng, pos):
    d = gun_tarih(rng)
    son = d + dt.timedelta(days=7)
    if not is_gunu(son):
        return None
    stem = (f"Bir mükellef {uzun_tarih(d)} tarihinde müşterisine mal teslim etmiştir. VUK'a göre bu teslim için "
            f"faturanın en geç hangi tarihte düzenlenmesi gerekir?")
    wr = [d + dt.timedelta(days=k) for k in (5, 6, 8, 10, 15)]
    ex = ("Fatura, malın teslimi veya hizmetin yapıldığı tarihten itibaren azami 7 gün içinde düzenlenir; bu süre içinde "
          "düzenlenmeyen fatura hiç düzenlenmemiş sayılır.")
    return soru("VUK", "Defter, belge ve bildirimler", "Süre-oran", stem, tarih_options(rng, son, wr, pos), ex,
                "VUK 231/5: fatura düzenleme süresi")


def g_vuk_isebaslama(rng, pos):
    d = gun_tarih(rng)
    son = d + dt.timedelta(days=10)
    if not is_gunu(son):
        return None
    stem = (f"Serbest meslek faaliyetine {uzun_tarih(d)} tarihinde başlayan bir mali müşavirin işe başlamayı vergi "
            f"dairesine bildirmesi gereken son gün hangisidir?")
    wr = [d + dt.timedelta(days=k) for k in (7, 15, 20, 30)] + [ay_ekle(d, 1)]
    ex = "İşe başlama, başlama tarihinden itibaren 10 gün içinde vergi dairesine bildirilir (VUK 168)."
    return soru("VUK", "Defter, belge ve bildirimler", "Süre-oran", stem, tarih_options(rng, son, wr, pos), ex,
                "2023/3: işe başlamanın bildirilmesi")


def g_vuk_zamanasimi(rng, pos):
    y = rng.choice([2020, 2021, 2022, 2023])
    v = rng.choice(["duz", "duz", "durma", "durma_ust"])
    son = dt.date(y + 5, 12, 31)
    if v == "duz":
        stem = (f"{y} yılına ait ve vergi alacağı {y} yılında doğan bir gelir vergisinin, tarh zamanaşımına uğramaması "
                f"için en geç hangi tarihe kadar tarh edilip mükellefe tebliğ edilmesi gerekir?")
        wr = [dt.date(y + k, 12, 31) for k in (3, 4, 6, 10)] + [dt.date(y + 5, 1, 1)]
        ex = "Tarh zamanaşımı, vergi alacağının doğduğu yılı izleyen yılın başından itibaren 5 yıldır (VUK 114)."
        cevap = son
    elif v == "durma":
        ay = rng.choice([3, 4, 6, 8])
        cevap = ay_ekle(son, ay)
        stem = (f"Vergi alacağı {y} yılında doğan bir vergi için matrah takdiri amacıyla zamanaşımı süresi dolmadan "
                f"takdir komisyonuna başvurulmuş; komisyon kararı {ay} ay sonra vergi dairesine tebliğ edilmiştir. Tarh "
                f"zamanaşımının sona ereceği tarih hangisidir?")
        wr = [son, ay_ekle(son, 12), ay_ekle(son, ay * 2), dt.date(y + 6, 12, 31), ay_ekle(son, -ay)]
        ex = (f"Takdir komisyonuna başvurulması zamanaşımını durdurur; durma süresi ({ay} ay) normal bitiş tarihi olan "
              f"{uzun_tarih(son)}'e eklenir. Durma süresi 1 yılı geçemez.")
    else:
        cevap = ay_ekle(son, 12)
        stem = (f"Vergi alacağı {y} yılında doğan bir vergi için zamanaşımı süresi dolmadan takdir komisyonuna "
                f"başvurulmuş; komisyon kararı 18 ay sonra vergi dairesine tebliğ edilmiştir. Tarh zamanaşımının sona "
                f"ereceği tarih hangisidir?")
        wr = [son, ay_ekle(son, 18), ay_ekle(son, 6), dt.date(y + 7, 12, 31), ay_ekle(son, 24)]
        ex = ("Takdir komisyonuna başvurulması zamanaşımını durdurur; ancak durma süresi 1 yılı geçemez. Bitiş: "
              f"{uzun_tarih(son)} + 1 yıl.")
    return soru("VUK", "Mükellefiyet ve zamanaşımı", "Süre-oran", stem, tarih_options(rng, cevap, wr, pos), ex,
                "2025/3, 2026/2: zamanaşımı")


def g_vuk_ceza(rng, pos):
    V = r(rng, 100_000, 800_000, 100_000)
    v = rng.choice(["teker", "376", "kat3", "izaha", "376top"])
    if v == "teker":
        ans = V * 3 // 2
        stem = (f"Bir mükellefin vergi ziyaına sebebiyet vermesi nedeniyle {tl(V)} vergi tarh edilmiştir. Mükellef "
                f"hakkında 3 yıl önce kesinleşmiş vergi ziyaı cezası bulunmaktadır. Kesilecek vergi ziyaı cezası kaç TL'dir?")
        wr = [V, V * 5 // 4, V * 2, V * 3, V * 9 // 2]
        ex = f"Vergi ziyaı cezası bir kat ({fmt(V)} TL); 5 yıl içinde tekerrür nedeniyle %50 artırılır: {fmt(ans)} TL."
    elif v == "kat3":
        ans = V * 3
        stem = (f"Sahte belge kullanarak vergi ziyaına sebebiyet veren bir mükellef adına {tl(V)} vergi tarh "
                f"edilmiştir. Kesilecek vergi ziyaı cezası kaç TL'dir? (Tekerrür yoktur.)")
        wr = [V, V * 2, V * 3 // 2, V * 4, V * 9 // 2]
        ex = f"VUK 359'daki fiillerle vergi ziyaına sebebiyet verildiğinde ceza üç kat uygulanır: {fmt(ans)} TL."
    elif v == "izaha":
        ans = V // 5
        stem = (f"İzaha davet edilen ve şartları yerine getiren bir mükellef {tl(V)} vergiyi beyan etmiştir. Uygulanacak "
                f"vergi ziyaı cezası kaç TL'dir?")
        wr = [V, V // 2, V // 10, V * 3 // 10, 0]
        ex = f"İzaha davet üzerine şartları yerine getirenlere vergi ziyaı cezası %20 oranında kesilir: {fmt(ans)} TL."
    elif v == "376":
        ans = V // 2
        stem = (f"Bir mükellef adına ikmalen {tl(V)} vergi tarh edilmiş ve bir kat vergi ziyaı cezası kesilmiştir. "
                f"Mükellef VUK 376'dan yararlanırsa ödeyeceği vergi ziyaı cezası kaç TL'dir?")
        wr = [V, V // 4, V // 3, V * 2 // 3, V * 3 // 4]
        ex = f"VUK 376 uyarınca vergi ziyaı cezasının %50'si indirilir: ödenecek ceza {fmt(ans)} TL."
    else:
        ans = V + V // 2
        stem = (f"Bir mükellef adına ikmalen {tl(V)} vergi tarh edilmiş ve bir kat vergi ziyaı cezası kesilmiştir. "
                f"Mükellef VUK 376'dan yararlanırsa ödeyeceği toplam tutar (vergi + ceza) kaç TL'dir?")
        wr = [V * 2, V // 2, V + V // 4, V * 3 // 4, V + V * 3 // 4]
        ex = f"Vergi aslı ({fmt(V)} TL) indirime konu değildir; ceza %50 indirimle {fmt(V // 2)} TL. Toplam {fmt(ans)} TL."
    return soru("VUK", "Vergi cezaları", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "Vergi ziyaı cezası, tekerrür, VUK 376, izaha davet")


def g_vuk_pismanlik(rng, pos):
    V = r(rng, 100_000, 500_000, 100_000)
    ay = rng.randint(1, 5)
    gun = rng.choice([5, 10, 12, 18, 20])
    n = ay + 1
    ans = V * 37 * n // 1000
    stem = (f"Bir mükellef, ödeme süresi geçmiş {tl(V)} vergiyi şartlarına uygun olarak pişmanlıkla beyan etmiştir. "
            f"Verginin ödenmesi {ay} ay {gun} gün geciktirilmiştir. Aylık oran %3,7 olduğuna göre pişmanlık zammı kaç TL'dir?")
    wr = [V * 37 * ay // 1000, V * 37 * ay // 1000 + V * 37 * gun // 30000, V * 37 * (ay + 2) // 1000, V * 45 * n // 1000,
          V * 25 * n // 1000]
    ex = f"Pişmanlık zammı, geciken her ay ve kesri için uygulanır: {n} ay × %3,7 × {fmt(V)} = {fmt(ans)} TL."
    return soru("VUK", "Uzlaşma, izaha davet ve pişmanlık", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "2025/2: pişmanlık ve pişmanlık zammı")


def g_vuk_amortisman(rng, pos):
    M = r(rng, 500_000, 3_000_000, 500_000)
    n = rng.choice([4, 5, 10])
    yntm = rng.choice(["normal", "azalan1", "azalan2"])
    o = 100 // n
    if yntm == "normal":
        ans = M // n
        stem = (f"Bir işletme 2026 yılında {tl(M)}'ye bir makine satın almış ve aktifine kaydetmiştir. Faydalı ömrü {n} yıl "
                f"olan makine için normal amortisman yöntemine göre ayrılacak yıllık amortisman kaç TL'dir?")
        wr = [M * 2 // n, M // (n * 2), M * o * 3 // 200, M // 10]
        ex = f"Normal amortisman oranı 1/{n} = %{o}: {fmt(M)} × %{o} = {fmt(ans)} TL."
    else:
        az = min(2 * o, 50)
        ans = M * az // 100 if yntm == "azalan1" else (M - M * az // 100) * az // 100
        yil = "İlk yıl" if yntm == "azalan1" else "İkinci yıl"
        stem = (f"Bir işletme {tl(M)}'ye aldığı ve faydalı ömrü {n} yıl olan makine için azalan bakiyeler yöntemini "
                f"seçmiştir. {yil} ayrılacak amortisman kaç TL'dir?")
        wr = [M * o // 100, M * az // 100 if yntm == "azalan2" else (M - M * az // 100) * az // 100, M * 2 * o // 100,
              M // 2, (M - M * o // 100) * az // 100]
        ex = (f"Azalan bakiyeler oranı normal oranın iki katıdır ve %50'yi geçemez: %{az}." +
              (f" İlk yıl {fmt(M)} × %{az} = {fmt(ans)} TL." if yntm == "azalan1" else
               f" İkinci yıl kalan değer {fmt(M - M * az // 100)} × %{az} = {fmt(ans)} TL."))
    wr = [w for w in wr if w != ans]
    return soru("VUK", "Değerleme ve amortisman", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "Amortisman (VUK 313-315)")


def g_vuk_saklama(rng, pos):
    y = rng.choice([2023, 2024, 2025, 2026])
    son = dt.date(y + 5, 12, 31)
    stem = f"{y} yılına ait defter ve belgelerin en az hangi tarihe kadar saklanması gerekir?"
    wr = [dt.date(y + k, 12, 31) for k in (3, 4, 6, 10)] + [dt.date(y + 5, 1, 1)]
    ex = "Defter ve belgeler, ilgili oldukları yılı izleyen takvim yılından başlayarak 5 yıl saklanır (VUK 253)."
    return soru("VUK", "Defter, belge ve bildirimler", "Süre-oran", stem, tarih_options(rng, son, wr, pos), ex,
                "2024/1: saklama süresi")


# =================================================================== 6183
def g_s_gecikme(rng, pos):
    A = r(rng, 100_000, 1_000_000, 100_000)
    ay = rng.randint(1, 6)
    gun = rng.choice([0, 6, 9, 12, 15, 18, 24])
    ans = A * 37 * (ay * 30 + gun) // 30000
    sure = f"{ay} ay" + (f" {gun} gün" if gun else "")
    stem = (f"Vadesinde ödenmeyen {tl(A)} tutarındaki gelir vergisi borcu {sure} gecikmeyle ödenmiştir. Aylık gecikme zammı "
            f"oranı %3,7 olduğuna göre ödenecek gecikme zammı kaç TL'dir?")
    wr = [A * 37 * (ay + 1) // 1000, A * 37 * ay // 1000, A * 45 * (ay * 30 + gun) // 30000,
          A * 25 * (ay * 30 + gun) // 30000, A * 37 * (ay * 30 + gun) // 3000 // 12]
    ex = (f"Gecikme zammı her ay için ayrı ayrı uygulanır; ay kesirleri için gün hesabı yapılır: {fmt(A)} × %3,7 × "
          f"({ay}" + (f" + {gun}/30" if gun else "") + f") = {fmt(ans)} TL.")
    return soru("6183", "Ödeme ve gecikme zammı", "Hesaplama", stem,
                numeric_options(rng, ans, [w for w in wr if w != ans], pos), ex, "6183 md.51: gecikme zammı")


def g_s_odeme_emri(rng, pos):
    d = gun_tarih(rng)
    son = d + dt.timedelta(days=15)
    if not is_gunu(son):
        return None
    v = rng.choice(["odeme", "dava"])
    if v == "odeme":
        stem = (f"Bir amme borçlusuna {uzun_tarih(d)} tarihinde ödeme emri tebliğ edilmiştir. Borçlunun borcunu ödemesi "
                f"veya mal bildiriminde bulunması gereken son gün hangisidir?")
        ex = "Ödeme emri tebliğinden itibaren 15 gün içinde borç ödenmeli veya mal bildiriminde bulunulmalıdır (6183 md.55)."
    else:
        stem = (f"Bir amme borçlusuna {uzun_tarih(d)} tarihinde ödeme emri tebliğ edilmiştir. Borçlunun ödeme emrine karşı "
                f"vergi mahkemesinde dava açabileceği son gün hangisidir?")
        ex = "Ödeme emrine karşı tebliğden itibaren 15 gün içinde vergi mahkemesinde dava açılabilir (6183 md.58)."
    wr = [d + dt.timedelta(days=7), d + dt.timedelta(days=10), d + dt.timedelta(days=30), d + dt.timedelta(days=60),
          d + dt.timedelta(days=20)]
    return soru("6183", "Ödeme emri, haciz ve mal bildirimi", "Süre-oran", stem, tarih_options(rng, son, wr, pos), ex,
                "2026/2: ödeme emrine dava süresi")


def g_s_zamanasimi(rng, pos):
    y = rng.choice([2019, 2020, 2021, 2022])
    v = rng.choice(["duz", "kesme", "kesme"])
    if v == "duz":
        cevap = dt.date(y + 5, 12, 31)
        stem = (f"Vadesi {y} yılında olan bir amme alacağı için zamanaşımını kesen veya durduran bir işlem yapılmamıştır. "
                f"Bu alacak hangi tarihin sonunda tahsil zamanaşımına uğrar?")
        wr = [dt.date(y + k, 12, 31) for k in (3, 4, 6, 10)] + [dt.date(y + 5, 1, 1)]
        ex = "Amme alacağı, vadenin rastladığı takvim yılı sonundan başlayarak 5 yıl içinde tahsil edilmezse zamanaşımına uğrar."
    else:
        k = y + rng.choice([1, 2, 3])
        olay = rng.choice(["ödeme emri tebliğ edilmiştir", "borçlunun bankadaki hesabına haciz uygulanmıştır",
                           "borçlu mal bildiriminde bulunmuştur", "borçlu kısmi ödeme yapmıştır"])
        cevap = dt.date(k + 5, 12, 31)
        stem = (f"Vadesi {y} yılında olan bir amme alacağı için {k} yılında {olay}. Başka bir işlem yapılmadığına göre "
                f"alacak hangi tarihin sonunda tahsil zamanaşımına uğrar?")
        wr = [dt.date(y + 5, 12, 31), dt.date(k + 4, 12, 31), dt.date(k + 6, 12, 31), dt.date(y + 10, 12, 31),
              dt.date(k + 5, 1, 1)]
        ex = ("Bu işlem tahsil zamanaşımını keser; zamanaşımı, kesilmenin rastladığı yılı izleyen takvim yılı başından "
              f"itibaren yeniden 5 yıl işler: {uzun_tarih(cevap)}.")
    return soru("6183", "Zamanaşımı ve sorumluluk", "Süre-oran", stem, tarih_options(rng, cevap, wr, pos), ex,
                "2026/2: tahsil zamanaşımı ve kesme")


def g_s_zam10(rng, pos):
    A = r(rng, 100_000, 900_000, 100_000)
    ans = A // 10
    stem = (f"{tl(A)} tutarındaki amme alacağı için tebliğ edilen ödeme emrine karşı dava açan borçlu davayı "
            f"kaybetmiştir. Borçludan alınacak zam tutarı kaç TL'dir?")
    wr = [A // 20, A // 5, A * 15 // 100, A * 37 // 1000, A // 4]
    ex = f"Ödeme emrine karşı açılan davada haksız çıkan borçludan alacak %10 zamla tahsil edilir: {fmt(ans)} TL."
    return soru("6183", "Ödeme emri, haciz ve mal bildirimi", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "6183 md.58: %10 zam")


def g_s_ltd(rng, pos):
    S = rng.choice([1_000_000, 2_000_000, 5_000_000])
    p = rng.choice([10, 20, 25, 40, 50, 60])
    A = r(rng, 200_000, 1_000_000, 100_000)
    ans = A * p // 100
    stem = (f"Sermayesi {tl(S)} olan bir limited şirketin, şirket varlığından tahsil edilemeyen {tl(A)} amme borcu "
            f"bulunmaktadır. Şirketin %{p} hissesine sahip ortağı (kanuni temsilci değildir) bu borcun ne kadarından "
            f"sorumludur?")
    wr = [A, A // 2, A * (100 - p) // 100, S * p // 100 if S * p // 100 != ans else A // 4]
    ex = f"Limited şirket ortakları sermaye payları oranında sorumludur: {fmt(A)} × %{p} = {fmt(ans)} TL (6183 md.35)."
    return soru("6183", "Zamanaşımı ve sorumluluk", "Hesaplama", stem,
                numeric_options(rng, ans, [w for w in wr if w != ans], pos), ex, "2024/3: limited şirket ortaklarının sorumluluğu")


def g_s_ihtiyati(rng, pos):
    d = gun_tarih(rng)
    son = d + dt.timedelta(days=15)
    if not is_gunu(son):
        return None
    stem = (f"Bir borçlu hakkında {uzun_tarih(d)} tarihinde kendisi hazır bulunarak ihtiyati haciz uygulanmıştır. "
            f"Borçlunun ihtiyati haciz sebebine karşı dava açabileceği son gün hangisidir?")
    wr = [d + dt.timedelta(days=7), d + dt.timedelta(days=10), d + dt.timedelta(days=30), d + dt.timedelta(days=20),
          d + dt.timedelta(days=60)]
    ex = "İhtiyati haciz sebebine karşı haczin uygulandığı (gıyapta tebliğ edildiği) tarihten itibaren 15 gün içinde dava açılabilir."
    return soru("6183", "Teminat ve ihtiyati haciz", "Süre-oran", stem, tarih_options(rng, son, wr, pos), ex,
                "6183 md.15: ihtiyati hacze karşı dava")


def g_s_malartis(rng, pos):
    d = gun_tarih(rng)
    son = d + dt.timedelta(days=15)
    if not is_gunu(son):
        return None
    stem = (f"Daha önce mal bildiriminde bulunan bir amme borçlusu {uzun_tarih(d)} tarihinde bir taşınmaz edinmiştir. Bu "
            f"edinimi tahsil dairesine bildirmesi gereken son gün hangisidir?")
    wr = [d + dt.timedelta(days=7), d + dt.timedelta(days=10), d + dt.timedelta(days=30), ay_ekle(d, 3),
          d + dt.timedelta(days=20)]
    ex = "Mal bildiriminde bulunan borçlu, sonradan edindiği malları ve gelir artışlarını 15 gün içinde bildirir (6183 md.60)."
    return soru("6183", "Ödeme emri, haciz ve mal bildirimi", "Süre-oran", stem, tarih_options(rng, son, wr, pos), ex,
                "6183 md.60: mal bildirimi")


# =================================================================== ÖTV, Damga, VİVK, Emlak
def g_otv(rng, pos):
    B = r(rng, 1_000_000, 3_000_000, 500_000)
    o = rng.choice([40, 50, 60, 70, 80])
    otv = B * o // 100
    kdv = (B + otv) // 5
    v = rng.choice(["otv", "kdv", "top"])
    stem = (f"Motorlu taşıt ticareti yapan bir bayi, ÖTV ve KDV hariç satış bedeli {tl(B)} olan yeni bir otomobili ilk "
            f"iktisap eden müşterisine satmıştır (ÖTV oranının %{o}, KDV oranının %20 olduğu varsayılmaktadır). ")
    if v == "otv":
        ans = otv
        stem += "Hesaplanacak ÖTV kaç TL'dir?"
        wr = [(B + B // 5) * o // 100, B * (o - 10) // 100, B // 5, (B + otv) * o // 100 // 2]
        ex = f"ÖTV matrahı KDV hariç satış bedelidir: {fmt(B)} × %{o} = {fmt(otv)} TL."
    elif v == "kdv":
        ans = kdv
        stem += "Hesaplanacak KDV kaç TL'dir?"
        wr = [B // 5, otv // 5, (B + otv) // 10, kdv + otv // 10]
        ex = f"ÖTV, KDV matrahına dahildir: ({fmt(B)} + {fmt(otv)}) × %20 = {fmt(kdv)} TL."
    else:
        ans = B + otv + kdv
        stem += "Müşterinin ödeyeceği toplam tutar kaç TL'dir?"
        wr = [B + otv + B // 5, B + kdv, B + otv, B * (100 + o + 20) // 100]
        ex = f"ÖTV {fmt(otv)} TL, KDV ({fmt(B)} + {fmt(otv)}) × %20 = {fmt(kdv)} TL; toplam {fmt(ans)} TL."
    return soru("ÖTV", "Konu, listeler ve matrah", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "ÖTV (II) sayılı liste ve KDV matrahı")


def g_damga(rng, pos):
    v = rng.choice(["kira", "kira", "mukavele", "ucret"])
    if v == "kira":
        ay = rng.choice([12, 24, 36])
        K_ = rng.choice([25_000, 50_000, 75_000, 100_000]) if ay != 36 else rng.choice([25_000, 50_000, 100_000])
        top = K_ * ay
        if top % 100_000:
            return None
        ans = top * 189 // 100_000
        stem = (f"Aylık kira bedeli {tl(K_)} olan {ay // 12} yıllık bir işyeri kira sözleşmesi imzalanmıştır. Sözleşme "
                f"için ödenecek damga vergisi kaç TL'dir? (Oran binde 1,89'dur.)")
        wr = [K_ * 12 * 189 // 100_000, top * 948 // 100_000, top * 189 // 10_000, top * 759 // 100_000]
        ex = (f"Kira sözleşmelerinde vergi, sözleşme süresine ait toplam kira bedeli üzerinden alınır: {fmt(top)} × binde "
              f"1,89 = {fmt(ans)} TL.")
    elif v == "mukavele":
        B = r(rng, 1_000_000, 5_000_000, 500_000)
        ans = B * 948 // 100_000
        stem = (f"Bedeli {tl(B)} olan bir taahhüt sözleşmesi imzalanmıştır. Sözleşme için ödenecek damga vergisi kaç "
                f"TL'dir? (Belli parayı ihtiva eden mukavelenamelerde oran binde 9,48'dir.)")
        wr = [B * 189 // 100_000, B * 759 // 100_000, B * 948 // 10_000, B * 569 // 100_000]
        ex = f"{fmt(B)} × binde 9,48 = {fmt(ans)} TL."
    else:
        U = r(rng, 100_000, 500_000, 100_000)
        ans = U * 759 // 100_000
        stem = (f"Bir çalışana ödenen brüt ücret {tl(U)}'dir. Asgari ücret istisnası dikkate alınmadığında bu ödeme için "
                f"hesaplanacak damga vergisi kaç TL'dir?")
        wr = [U * 948 // 100_000, U * 189 // 100_000, U * 759 // 10_000, U * 569 // 100_000]
        ex = f"Maaş ve ücret ödemelerinde oran binde 7,59'dur: {fmt(U)} × binde 7,59 = {fmt(ans)} TL."
    return soru("Damga", "Konu, mükellef ve oranlar", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "Damga vergisi oranları")


def g_vivk(rng, pos):
    v = rng.choice(["tr", "tr", "yd_tr", "yd_yd", "ivazsiz", "taksit"])
    if v == "taksit":
        V = r(rng, 60_000, 600_000, 60_000)
        ans = V // 6
        stem = (f"Mirasçı {kim(rng)} adına {tl(V)} veraset ve intikal vergisi tahakkuk etmiştir. Her bir taksit tutarı "
                f"kaç TL'dir?")
        wr = [V // 2, V // 3, V // 4, V // 12]
        ex = f"Vergi 3 yılda, her yıl Mayıs ve Kasım aylarında olmak üzere 6 eşit taksitte ödenir: {fmt(ans)} TL."
        return soru("VİVK", "Beyan, mükellef ve ödeme", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                    "VİVK md.15: ödeme")
    d = gun_tarih(rng, 1, 8)
    ay, metin = {"tr": (4, "Türkiye'de vefat etmiş, mirasçıları Türkiye'de bulunmaktadır"),
                 "yd_tr": (6, "yurt dışında vefat etmiş, mirasçıları Türkiye'de bulunmaktadır"),
                 "yd_yd": (8, "yurt dışında vefat etmiş, mirasçıları ölenin bulunduğu ülkeden başka bir yabancı ülkede bulunmaktadır"),
                 "ivazsiz": (1, "")}[v]
    son = ay_ekle(d, ay)
    if not is_gunu(son) or son.year != 2026:
        return None
    if v == "ivazsiz":
        stem = (f"{kim(rng)}, {uzun_tarih(d)} tarihinde annesinden bağış yoluyla bir daire edinmiştir (tapu devri aynı "
                f"gün yapılmıştır). Veraset ve intikal vergisi beyannamesini vermesi gereken son gün hangisidir?")
        ex = "İvazsız intikallerde beyanname, malın hukuken iktisap edildiği tarihi izleyen günden itibaren 1 ay içinde verilir."
    else:
        stem = (f"Muris {uzun_tarih(d)} tarihinde {metin}. Veraset ve intikal vergisi beyannamesinin verilmesi gereken son "
                f"gün hangisidir?")
        ex = f"Bu durumda beyan süresi ölüm tarihini izleyen günden itibaren {ay} aydır (VİVK md.10)."
    wr = [ay_ekle(d, k) for k in (1, 2, 3, 4, 6, 8, 12) if k != ay]
    return soru("VİVK", "Beyan, mükellef ve ödeme", "Süre-oran", stem, tarih_options(rng, son, wr, pos), ex,
                "2026/1: veraset beyan süreleri")


def g_emlak(rng, pos):
    V = r(rng, 2_000_000, 8_000_000, 1_000_000)
    v = rng.choice(["konut_bs", "konut", "isyeri_bs", "arsa_bs", "taksit"])
    if v == "konut_bs":
        o, ad = 2, "büyükşehir belediyesi sınırları içindeki konut"
    elif v == "konut":
        o, ad = 1, "büyükşehir belediyesi sınırları dışındaki bir ilçede bulunan konut"
    elif v == "isyeri_bs":
        o, ad = 4, "büyükşehir belediyesi sınırları içindeki işyeri"
    elif v == "arsa_bs":
        o, ad = 6, "büyükşehir belediyesi sınırları içindeki arsa"
    else:
        o, ad = 2, "büyükşehir belediyesi sınırları içindeki konut"
    yillik = V * o // 1000
    if v == "taksit":
        ans = yillik // 2
        stem = (f"Vergi değeri {tl(V)} olan {ad} için ödenecek emlak vergisinin Kasım ayında ödenecek ikinci taksiti "
                f"kaç TL'dir?")
        wr = [yillik, V // 1000 // 2, V * 4 // 1000 // 2, V // 1000]
        ex = f"Büyükşehirde konutlarda oran binde 2'dir: yıllık {fmt(yillik)} TL, iki eşit taksitte ödenir: {fmt(ans)} TL."
    else:
        ans = yillik
        stem = f"Vergi değeri {tl(V)} olan {ad} için yıllık emlak vergisi kaç TL'dir?"
        wr = [V * k // 1000 for k in (1, 2, 3, 4, 6, 8) if k != o]
        ex = (f"Oranlar: mesken binde 1, diğer binalar binde 2, arsa binde 3, arazi binde 1; büyükşehirde %100 artırımlı. "
              f"Uygulanacak oran binde {o}: {fmt(ans)} TL.")
    return soru("Emlak", "Oran, mükellef ve ödeme", "Hesaplama", stem, numeric_options(rng, ans, wr, pos), ex,
                "Emlak vergisi oranları")


GENS = {"VUK": [(g_vuk_fatura, 5), (g_vuk_isebaslama, 4), (g_vuk_zamanasimi, 6), (g_vuk_ceza, 7),
                (g_vuk_pismanlik, 4), (g_vuk_amortisman, 5), (g_vuk_saklama, 3)],
        "6183": [(g_s_gecikme, 8), (g_s_odeme_emri, 6), (g_s_zamanasimi, 6), (g_s_zam10, 3), (g_s_ltd, 4),
                 (g_s_ihtiyati, 3), (g_s_malartis, 2)],
        "ÖTV": [(g_otv, 8)], "Damga": [(g_damga, 8)], "VİVK": [(g_vivk, 8)], "Emlak": [(g_emlak, 8)], "MTV": []}
