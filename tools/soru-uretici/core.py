import random, datetime as dt, math

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]

# 2026 resmi tatiller (kaba liste; tarih sorularında bu günlere denk gelen son gün seçilmez)
TATIL_2026 = {dt.date(2026, 1, 1), dt.date(2026, 4, 23), dt.date(2026, 5, 1), dt.date(2026, 5, 19),
              dt.date(2026, 7, 15), dt.date(2026, 8, 30), dt.date(2026, 10, 29)}
for d in range(19, 23):
    TATIL_2026.add(dt.date(2026, 3, d))   # Ramazan Bayramı civarı
for d in range(26, 31):
    TATIL_2026.add(dt.date(2026, 5, d))   # Kurban Bayramı civarı


def fmt(n, dec=0):
    if dec == 0:
        n = int(round(n))
        s = f"{abs(n):,}".replace(",", ".")
        return ("-" if n < 0 else "") + s
    s = f"{abs(n):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-" if n < 0 else "") + s


def tl(n):
    return fmt(n) + " TL"


def tarih(d):
    return f"{d.day:02d}.{d.month:02d}.{d.year}"


def uzun_tarih(d):
    return f"{d.day} {AYLAR[d.month-1]} {d.year}"


def is_gunu(d):
    return d.weekday() < 5 and d not in TATIL_2026


def ay_ekle(d, n):
    y = d.year + (d.month - 1 + n) // 12
    m = (d.month - 1 + n) % 12 + 1
    import calendar
    last = calendar.monthrange(y, m)[1]
    return dt.date(y, m, min(d.day, last))


def yuvarla(v, step):
    return int(round(v / step) * step)


def nice_step(v):
    v = abs(v)
    if v >= 10_000_000: return 100_000
    if v >= 1_000_000: return 10_000
    if v >= 100_000: return 1_000
    if v >= 10_000: return 500
    if v >= 1_000: return 100
    return 10


def numeric_options(rng, correct, wrongs, pos, min_val=0, fmtf=fmt):
    """5 sayısal şık: küçükten büyüğe sıralı, doğru cevap mümkünse 'pos' sırasında."""
    correct = int(round(correct))
    real_pos = sorted(int(round(w)) for w in wrongs if w and w > 0)
    base = correct if correct else (real_pos[len(real_pos) // 2] if real_pos else 10_000)
    step = nice_step(base)
    cands = set()
    for w in wrongs:
        if w is None:
            continue
        w = int(round(w))
        if w != correct and w >= min_val:
            cands.add(w)
    # sentetik çeldiriciler
    for m in [0.5, 0.6, 0.75, 0.8, 0.9, 1.1, 1.2, 1.25, 1.5, 2.0, 0.4, 1.75, 2.5, 0.3]:
        v = yuvarla(base * m, step)
        if v != correct and v >= min_val:
            cands.add(v)
    lower = sorted([c for c in cands if c < correct], reverse=True)
    higher = sorted([c for c in cands if c > correct])
    # gerçek hata modellerinden gelenleri öne al
    real = set(int(round(w)) for w in wrongs if w is not None)
    lower.sort(key=lambda c: (c not in real, correct - c))
    higher.sort(key=lambda c: (c not in real, c - correct))
    p = max(0, min(pos, len(lower), 4))
    if 4 - p > len(higher):
        p = 4 - len(higher)
    p = max(0, min(p, len(lower)))
    chosen = lower[:p] + higher[:4 - p]
    if len(chosen) < 4:
        return None
    vals = sorted(chosen + [correct])
    return [fmtf(v) for v in vals], vals.index(correct)


def text_options(rng, correct, wrongs, pos):
    wrongs = [w for w in dict.fromkeys(wrongs) if w != correct]
    if len(wrongs) < 4:
        return None
    pick = rng.sample(wrongs, 4)
    pos = max(0, min(4, pos))
    opts = pick[:pos] + [correct] + pick[pos:]
    return opts, pos


def ordered_options(correct, ordered_pool, pos):
    """Doğal sırası olan şıklar (tarih, ay vb.): pool sıralı liste; doğru cevap pos'a yakın yerleşir."""
    if correct not in ordered_pool:
        return None
    i = ordered_pool.index(correct)
    lo = max(0, i - pos)
    lo = min(lo, len(ordered_pool) - 5)
    lo = max(0, lo)
    window = ordered_pool[lo:lo + 5]
    if len(window) < 5 or correct not in window:
        return None
    return window, window.index(correct)


ONCUL_KOMB = ["Yalnız I", "Yalnız II", "Yalnız III", "I ve II", "I ve III", "II ve III", "I, II ve III"]
KOMB_SET = [{1}, {2}, {3}, {1, 2}, {1, 3}, {2, 3}, {1, 2, 3}]


def oncul_options(true_set, pos, rng):
    ci = KOMB_SET.index(true_set)
    others = [i for i in range(7) if i != ci]
    best = None
    for _ in range(200):
        pick = sorted(rng.sample(others, 4) + [ci])
        if pick.index(ci) == pos:
            best = pick
            break
        if best is None:
            best = pick
    return [ONCUL_KOMB[i] for i in best], best.index(ci)


def soru(kanun, konu, tip, stem, opts_pos, aciklama, ref=""):
    if opts_pos is None:
        return None
    opts, a = opts_pos
    if len(opts) != 5 or len(set(opts)) != 5:
        return None
    return {"k": kanun, "konu": konu, "tip": tip, "s": stem, "o": opts, "a": a, "e": aciklama, "ref": ref}


def tarife(m, yil=2026, ucret=False):
    """GVK 103: ücret ve ücret dışı gelirler için ayrı tarifeler (3. dilim farklı)."""
    if yil == 2026:
        b3 = 1_500_000 if ucret else 1_000_000
        b = [(190_000, .15), (400_000, .20), (b3, .27), (5_300_000, .35), (math.inf, .40)]
    else:
        b3 = 1_200_000 if ucret else 800_000
        b = [(158_000, .15), (330_000, .20), (b3, .27), (4_300_000, .35), (math.inf, .40)]
    vergi, alt = 0.0, 0
    for ust, oran in b:
        if m > alt:
            vergi += (min(m, ust) - alt) * oran
        alt = ust
    return int(round(vergi))


def r(rng, a, b, step):
    return rng.randrange(a // step, b // step + 1) * step
