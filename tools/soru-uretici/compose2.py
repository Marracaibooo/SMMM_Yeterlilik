import random, json, re, collections, glob, itertools
from core import *
import c_gvk, c_kvk, c_kdv, c_diger, c_zor

SEED = 20261128
rng = random.Random(SEED)

QUOTA = {"GVK": 225, "KVK": 215, "KDV": 175, "VUK": 150, "6183": 100, "ÖTV": 45, "Damga": 25, "VİVK": 25,
         "Emlak": 22, "MTV": 18}
AD = {"KVK": "Kurumlar Vergisi Kanunu", "GVK": "Gelir Vergisi Kanunu", "KDV": "Katma Değer Vergisi Kanunu",
      "VUK": "Vergi Usul Kanunu", "6183": "6183 sayılı Amme Alacaklarının Tahsil Usulü Hakkında Kanun",
      "ÖTV": "Özel Tüketim Vergisi Kanunu", "Damga": "Damga Vergisi Kanunu", "VİVK": "Veraset ve İntikal Vergisi Kanunu",
      "Emlak": "Emlak Vergisi Kanunu", "MTV": "Motorlu Taşıtlar Vergisi Kanunu"}
SIRA = ["GVK", "KVK", "KDV", "ÖTV", "Damga", "VİVK", "Emlak", "MTV", "VUK", "6183"]
ROMAN = ["I", "II", "III", "IV"]
# Basit şablonların payı düşürüldü; zor şablonlar c_zor'da
CAPS = {("GVK", "g_karma"): 10, ("GVK", "g_ucret"): 3, ("GVK", "g_kira"): 4, ("GVK", "g_msi"): 4, ("GVK", "g_deger"): 3,
        ("GVK", "g_arizi"): 1, ("GVK", "g_ticari"): 6, ("GVK", "g_serbest"): 4, ("GVK", "g_gecici"): 3,
        ("GVK", "g_tarife"): 1, ("GVK", "g_ydmahsup"): 5, ("GVK", "g_zarar"): 2, ("GVK", "g_bagis"): 2, ("GVK", "g_egitim"): 2,
        ("KVK", "g_matrah"): 5, ("KVK", "g_akv"): 6, ("KVK", "g_ortulu"): 4, ("KVK", "g_fgk"): 4, ("KVK", "g_binek"): 2,
        ("KVK", "g_kkeg"): 3, ("KVK", "g_bagis"): 2, ("KVK", "g_stopaj"): 1, ("KVK", "g_tarih"): 3, ("KVK", "g_zarar"): 2,
        ("KVK", "g_ydistirak"): 4, ("KVK", "g_satis"): 3, ("KVK", "g_gecici"): 2,
        ("KDV", "g_odenecek"): 4, ("KDV", "g_tevkifat"): 5, ("KDV", "g_matrah"): 5, ("KDV", "g_ihrac"): 4, ("KDV", "g_iade"): 1,
        ("KDV", "g_vade"): 1, ("KDV", "g_ithalat"): 3, ("KDV", "g_beyan"): 1,
        ("VUK", "g_vuk_fatura"): 2, ("VUK", "g_vuk_isebaslama"): 2, ("VUK", "g_vuk_zamanasimi"): 5, ("VUK", "g_vuk_ceza"): 4,
        ("VUK", "g_vuk_pismanlik"): 4, ("VUK", "g_vuk_amortisman"): 5, ("VUK", "g_vuk_saklama"): 1,
        ("6183", "g_s_gecikme"): 2, ("6183", "g_s_odeme_emri"): 4, ("6183", "g_s_zamanasimi"): 6, ("6183", "g_s_zam10"): 1,
        ("6183", "g_s_ltd"): 1, ("6183", "g_s_ihtiyati"): 3, ("6183", "g_s_malartis"): 2,
        ("Damga", "g_damga"): 4, ("VİVK", "g_vivk"): 5, ("Emlak", "g_emlak"): 4}
# En kolay bilgi soruları çıkarıldı
DROP = ["Tarh edilen verginin ödenmesi gereken", "Verginin kanuna uygun surette ödenmesine", "Adresi hiç bilinmeyen",
        "Yevmiye defteri, defteri kebir", "ÖTV Kanunu'nun sayısı", "Emlak vergisini kim tarh", "MTV hangi aylarda",
        "Ödeme emrine karşı dava hangi yargı", "Amme alacağının ödenmesi gereken zamana", "MTV ödenmeden aşağıdaki",
        "Veraset ve intikal vergisinin mükellefi kimdir"]


def oncul4_options(hedef, rng):
    tum = [frozenset(c) for n in range(1, 5) for c in itertools.combinations(range(1, 5), n)]
    yakin = [c for c in tum if c != hedef and len(c ^ hedef) <= 2]
    uzak = [c for c in tum if c != hedef and len(c ^ hedef) > 2]
    rng.shuffle(yakin)
    rng.shuffle(uzak)
    sec = (yakin + uzak)[:4] + [hedef]
    sec.sort(key=lambda c: (len(c), sorted(c)))

    def ad(c):
        l = [ROMAN[i - 1] for i in sorted(c)]
        if len(l) == 1:
            return "Yalnız " + l[0]
        return ", ".join(l[:-1]) + " ve " + l[-1]
    return [ad(c) for c in sec], sec.index(hedef)
L = "ABCDE"

KONU = {
    "GVK": {"Ticari kazanç ve giderler": "Ticari kazanç", "Serbest meslek ve telif kazançları": "Serbest meslek kazancı",
            "Serbest meslek ve telif": "Serbest meslek kazancı", "Değer artışı ve arızi kazançlar": "Değer artışı, arızi kazanç ve istisnalar",
            "İstisnalar ve diğer kazançlar": "Değer artışı, arızi kazanç ve istisnalar",
            "Değer artışı kazancı": "Değer artışı, arızi kazanç ve istisnalar", "Arızi kazanç": "Değer artışı, arızi kazanç ve istisnalar",
            "Beyan ve indirimler": "Beyan, indirimler ve ödeme", "Zarar mahsubu": "Beyan, indirimler ve ödeme",
            "Tarife": "Tarife ve vergi hesabı", "Yurt dışı vergi mahsubu": "Tarife ve vergi hesabı"},
    "KVK": {"Kanunen kabul edilmeyen giderler": "Kurum kazancı ve KKEG", "Finansman gider kısıtlaması": "Kurum kazancı ve KKEG",
            "İstisnalar": "Diğer istisnalar",
            "Zarar mahsubu, indirimler ve asgari kurumlar vergisi": "Zarar mahsubu, indirimler ve AKV",
            "Zarar mahsubu ve asgari kurumlar vergisi": "Zarar mahsubu, indirimler ve AKV",
            "Zarar mahsubu ve indirimler": "Zarar mahsubu, indirimler ve AKV", "Asgari kurumlar vergisi": "Zarar mahsubu, indirimler ve AKV",
            "Örtülü sermaye": "Örtülü sermaye ve transfer fiyatlandırması",
            "Tasfiye, birleşme ve bölünme": "Tasfiye, birleşme, devir ve bölünme",
            "Oran, beyan ve stopaj": "Oran, beyan, geçici vergi ve stopaj"},
    "KDV": {"Teslim ve hizmet": "Konu ve vergiyi doğuran olay", "Beyan ve ödeme": "Mükellefiyet, beyan ve ödeme"},
    "VUK": {"Temel kavramlar": "Temel kavramlar ve tarh", "Tarh türleri": "Temel kavramlar ve tarh",
            "Bildirimler": "Defter, belge ve bildirimler", "Defterler": "Defter, belge ve bildirimler",
            "Değerleme": "Değerleme ve amortisman", "Amortisman": "Değerleme ve amortisman",
            "Pişmanlık ve izaha davet": "Uzlaşma, izaha davet ve pişmanlık"},
    "6183": {"Ödeme ve gecikme zammı": "Gecikme zammı ve tecil", "Tecil ve taksitlendirme": "Gecikme zammı ve tecil"},
}
TEK = {"ÖTV": "Konu, listeler ve matrah", "Damga": "Konu, mükellef ve oranlar", "VİVK": "Beyan, mükellef ve ödeme",
       "Emlak": "Oran, mükellef ve ödeme", "MTV": "Konu, mükellef ve istisnalar"}


def kanon(k, konu):
    if k in TEK:
        return TEK[k]
    return KONU.get(k, {}).get(konu, konu)


# ---------------------------------------------------------------- banka okuma
def parse_banks():
    secs, kumes, facts = {}, [], []
    for path in sorted(glob.glob("banks/*.txt")):
        cur = kume = fact = None
        for raw in open(path, encoding="utf-8"):
            line = raw.strip()
            if not line:
                continue
            tag, _, rest = line.partition(" ")
            if tag == "@":
                k, konu, phrase = [x.strip() for x in rest.split("|")]
                ck = kanon(k, konu)
                cur = secs.setdefault((k, ck), {"k": k, "konu": ck, "phrase": phrase, "T": [], "F": []})
                kume = None
            elif tag == "+":
                if rest not in cur["T"]:
                    cur["T"].append(rest)
            elif tag == "-":
                st, _, corr = rest.partition("=>")
                if st.strip() not in [f for f, _ in cur["F"]]:
                    cur["F"].append((st.strip(), corr.strip()))
            elif tag == "#":
                kume = {"k": cur["k"], "konu": cur["konu"], "stem": rest, "rstem": None, "in": [], "out": []}
                kumes.append(kume)
            elif tag == "#R":
                if kume is None or kume["rstem"] is not None or kume["in"]:
                    kume = {"k": cur["k"], "konu": cur["konu"], "stem": None, "rstem": rest, "in": [], "out": []}
                    kumes.append(kume)
                else:
                    kume["rstem"] = rest
            elif tag == "*":
                kume["in"].append(rest)
            elif tag == "x":
                st, _, ac = rest.partition("=>")
                kume["out"].append((st.strip(), ac.strip()))
            elif tag == "?":
                fact = {"k": cur["k"], "konu": cur["konu"], "q": rest, "a": None, "w": [], "e": ""}
                facts.append(fact)
            elif tag == "=":
                fact["a"] = rest
            elif tag == "~":
                fact["w"] = [w.strip() for w in rest.split("|")]
            elif tag == "!":
                fact["e"] = rest
            else:
                raise ValueError(f"{path}: tanınmayan satır: {line}")
    return list(secs.values()), kumes, facts


def toks(s):
    return set(re.findall(r"[0-9a-zçğıöşü%/,]+", s.lower()))


def benzer(a, b):
    ta, tb = toks(a), toks(b)
    return len(ta & tb) / max(1, len(ta | tb))


def bas3(s):
    return re.findall(r"[0-9a-zçğıöşü%/,]+", s.lower())[:3]


def uyumlu(stmts):
    for i in range(len(stmts)):
        for j in range(i + 1, len(stmts)):
            if benzer(stmts[i], stmts[j]) >= 0.34 or bas3(stmts[i]) == bas3(stmts[j]):
                return False
    return True


def yerlestir(dogru, digerleri, pos):
    d = list(digerleri)
    rng.shuffle(d)
    return d[:pos] + [dogru] + d[pos:], pos


def sayi_anahtari(s):
    m = re.search(r"(\d+)\s*/\s*(\d+)", s)
    if m and s.strip().startswith(m.group(0)):
        return int(m.group(1)) / int(m.group(2))
    m = re.search(r"\d[\d.]*(,\d+)?", s)
    if not m:
        return None
    t = m.group(0).replace(".", "").replace(",", ".")
    try:
        v = float(t)
    except ValueError:
        return None
    if "binde" in s.lower():
        v /= 10
    return v


def pos_cycle():
    while True:
        p = [0, 1, 2, 3, 4]
        rng.shuffle(p)
        yield from p


POS = pos_cycle()


# ---------------------------------------------------------------- banka soruları
class Banka:
    MAXUSE = 3

    def __init__(self, k, secs, kumes, facts):
        self.k = k
        self.secs = [s for s in secs if s["k"] == k]
        self.kumes = [x for x in kumes if x["k"] == k]
        self.facts = [f for f in facts if f["k"] == k]
        self.allT = [(t, s) for s in self.secs for t in s["T"]]
        self.allF = [(f, s) for s in self.secs for f in s["F"]]
        self.use = collections.Counter()
        self.key = set()
        self.combos = set()

    def fact_qs(self):
        out = []
        for i, f in enumerate(self.facts):
            if any(f["q"].startswith(d) for d in DROP):
                continue
            if len(f["w"]) < 4 or not f["a"]:
                raise ValueError("eksik bilgi sorusu: " + f["q"])
            allo = [f["a"]] + f["w"][:4]
            keys = [sayi_anahtari(o) for o in allo]
            if all(kv is not None for kv in keys) and len(set(keys)) == 5:
                opts = sorted(allo, key=sayi_anahtari)
                a, mv = opts.index(f["a"]), False
            else:
                opts, a = yerlestir(f["a"], f["w"][:4], next(POS))
                mv = True
            tip = "Süre-oran" if re.search(r"\d", f["a"]) else "Kavram"
            e = f"Doğru cevap: {f['a']}." + (f" {f['e']}" if f["e"] else "")
            q = soru(self.k, f["konu"], tip, f["q"], (opts, a), e, "Bilgi sorusu")
            if q:
                q["mv"] = mv
                q["_t"] = {"F:" + self.k + str(i)}
                out.append(q)
        return out

    def kume_qs(self, cap=6):
        out = []
        for bi, b in enumerate(self.kumes):
            qs = []
            if b["stem"] and len(b["in"]) >= 4:
                for x, ac in b["out"]:
                    ins = rng.sample(b["in"], 4)
                    opts, a = yerlestir(x, ins, next(POS))
                    e = f"«{x}» doğru cevaptır: {ac} Diğer şıklardaki unsurlar kapsam içindedir."
                    qs.append(soru(self.k, b["konu"], "Kavram", b["stem"], (opts, a), e, "Küme sorusu"))
            if b["rstem"] and len(b["out"]) >= 4:
                for m in rng.sample(b["in"], len(b["in"])):
                    outs = rng.sample(b["out"], 4)
                    opts, a = yerlestir(m, [o for o, _ in outs], next(POS))
                    e = f"Doğru cevap «{m}». Diğer şıklar: " + " ".join(f"«{o}»: {ac}" for o, ac in outs)
                    qs.append(soru(self.k, b["konu"], "Kavram", b["rstem"], (opts, a), e, "Küme sorusu"))
            qs = [q for q in qs if q]
            rng.shuffle(qs)
            for q in qs[:cap]:
                q["mv"] = True
                q["_t"] = {"K:" + self.k + str(bi)}
                out.append(q)
        return out

    def _az(self, havuz, n, haric=()):
        """En az kullanılmış n ifade (kullanım sınırı altında)."""
        c = [x for x in havuz if self.use[x] < self.MAXUSE and x not in haric]
        rng.shuffle(c)
        c.sort(key=lambda x: self.use[x])
        return c

    def yanlis_q(self, pos, genis=False):
        cands = [(f, s) for f, s in self.allF if f[0] not in self.key]
        rng.shuffle(cands)
        cands.sort(key=lambda x: self.use[x[0][0]])
        for (fst, corr), sec in cands[:25]:
            havuz = [t for t, s in self.allT if genis or s is sec]
            c = self._az(havuz, 4)
            if len(c) < 4:
                continue
            for _ in range(15):
                ts = rng.sample(c[:min(len(c), 9)], 4)
                if not uyumlu(ts + [fst]):
                    continue
                key = ("Y", frozenset(ts), fst)
                if key in self.combos:
                    continue
                self.combos.add(key)
                for t in ts + [fst]:
                    self.use[t] += 1
                self.key.add(fst)
                opts, a = yerlestir(fst, ts, pos)
                stem = (f"{AD[self.k]} ile ilgili aşağıdaki ifadelerden hangisi yanlıştır?" if genis else
                        f"{sec['phrase']} ilişkin aşağıdaki ifadelerden hangisi yanlıştır?")
                e = f"Yanlış olan ifade: «{fst}» Doğrusu: {corr} Diğer ifadeler doğrudur."
                q = soru(self.k, "Karma" if genis else sec["konu"], "Kavram", stem, (opts, a), e, "Kavram sorusu")
                if q:
                    q["mv"] = True
                    q["_t"] = {"S:" + x for x in ts + [fst]}
                return q
        return None

    def dogru_q(self, pos):
        cands = [(t, s) for t, s in self.allT if t not in self.key and len(s["F"]) >= 4]
        rng.shuffle(cands)
        cands.sort(key=lambda x: self.use[x[0]])
        for tst, sec in cands[:25]:
            fl = [f for f in sec["F"] if self.use[f[0]] < self.MAXUSE]
            if len(fl) < 4:
                continue
            fl.sort(key=lambda f: (self.use[f[0]], rng.random()))
            for _ in range(15):
                fs = rng.sample(fl[:min(len(fl), 8)], 4)
                if not uyumlu([f for f, _ in fs] + [tst]):
                    continue
                key = ("D", tst, frozenset(f for f, _ in fs))
                if key in self.combos:
                    continue
                self.combos.add(key)
                for x in [f for f, _ in fs] + [tst]:
                    self.use[x] += 1
                self.key.add(tst)
                opts, a = yerlestir(tst, [f for f, _ in fs], pos)
                q = soru(self.k, sec["konu"], "Kavram", f"{sec['phrase']} ilişkin aşağıdaki ifadelerden hangisi doğrudur?",
                         (opts, a), "", "Kavram sorusu")
                if q:
                    q["mv"] = True
                    q["_t"] = {"S:" + x for x in [f for f, _ in fs] + [tst]}
                    q["_fs"] = (tst, fs)
                return q
        return None

    def oncul_q(self, pos):
        for _ in range(80):
            sec = rng.choice(self.secs)
            n = 4 if rng.random() < 0.55 else 3
            genis = len(sec["T"]) < n or len(sec["F"]) < 2 or rng.random() < 0.3
            Tp = [(t, None) for t, s in self.allT if (genis or s is sec) and self.use[t] < self.MAXUSE]
            Fp = [(f, c) for (f, c), s in self.allF if (genis or s is sec) and self.use[f] < self.MAXUSE]
            ters = rng.random() < 0.35
            if n == 3:
                hedef = rng.choice(KOMB_SET)
            else:
                k = rng.choice([1, 2, 2, 3, 3, 4])
                hedef = frozenset(rng.sample([1, 2, 3, 4], k))
            stmts, ok = [], True
            for i in range(1, n + 1):
                dogru_mu = (i in hedef) != ters
                havuz = Tp if dogru_mu else Fp
                if not havuz:
                    ok = False
                    break
                havuz = sorted(havuz, key=lambda x: (self.use[x[0]], rng.random()))[:7]
                stmts.append((rng.choice(havuz), dogru_mu))
            if not ok:
                continue
            metinler = [st[0][0] for st in stmts]
            if len(set(metinler)) < n or not uyumlu(metinler):
                continue
            key = ("O", frozenset(metinler), ters)
            if key in self.combos:
                continue
            self.combos.add(key)
            for m in metinler:
                self.use[m] += 1
            if n == 3:
                opts, a = oncul_options(hedef, pos, rng)
            else:
                opts, a = oncul4_options(hedef, rng)
            phrase = AD[self.k] + " ile ilgili" if genis else sec["phrase"] + " ilişkin"
            kok = f"{phrase} aşağıdaki ifadelerden hangileri {'yanlıştır' if ters else 'doğrudur'}?"
            stem = kok + "\n\n" + "\n".join(f"{ROMAN[i]}. {metinler[i]}" for i in range(n))
            e = " ".join(f"{ROMAN[i]}: doğru." if dm else f"{ROMAN[i]}: yanlış — {corr}"
                         for i, ((txt, corr), dm) in enumerate(stmts))
            q = soru(self.k, "Karma" if genis else sec["konu"], "Kavram", stem, (opts, a), e, "Öncüllü soru")
            if q:
                q["_t"] = {"S:" + m for m in metinler}
            return q
        return None


# ---------------------------------------------------------------- hesaplama
def gens_for(k):
    base = {"GVK": c_gvk.GENS, "KVK": c_kvk.GENS, "KDV": c_kdv.GENS}.get(k) or c_diger.GENS[k]
    out = [(g, CAPS.get((k, g.__name__), cap)) for g, cap in base]
    return [(g, c) for g, c in out if c > 0] + c_zor.GENS.get(k, [])


def calc_qs(k):
    out = []
    for g, cap in gens_for(k):
        stems, got, tries = set(), 0, 0
        while got < cap and tries < cap * 80:
            tries += 1
            q = g(rng, next(POS))
            if not q or q["s"] in stems:
                continue
            stems.add(q["s"])
            q["konu"] = kanon(k, q["konu"])
            q["_t"] = {"T:" + g.__name__}
            q["_g"] = g.__name__
            out.append(q)
            got += 1
        if got < cap:
            print("  uyarı:", k, g.__name__, got, "/", cap)
    return out


def main():
    secs, kumes, facts = parse_banks()
    tum, rapor = [], {}
    for k, quota in QUOTA.items():
        cq = calc_qs(k)
        b = Banka(k, secs, kumes, facts)
        fq = b.fact_qs()
        kq = b.kume_qs()
        need = quota - len(cq) - len(fq)
        pay = 0.8 if k in ("ÖTV", "MTV") else 0.5
        if len(kq) > need * pay:
            rng.shuffle(kq)
            kq = kq[:int(need * pay)]
        bq = fq + kq
        kalan = quota - len(cq) - len(bq)
        sigs = set(q["s"] + "|" + "|".join(sorted(q["o"])) for q in cq + bq)
        plan = [("Y" if i % 7 in (0, 3) else "O" if i % 7 in (1, 4, 6) else "D") for i in range(kalan)]
        rng.shuffle(plan)
        sq = []
        for t in plan:
            q = None
            for attempt in range(8):
                pos = next(POS)
                tt = t if attempt < 3 else rng.choice("YOD")
                if tt == "Y":
                    q = b.yanlis_q(pos, genis=(attempt >= 2 or rng.random() < 0.3))
                elif tt == "D":
                    q = b.dogru_q(pos)
                else:
                    q = b.oncul_q(pos)
                if q is None:
                    if attempt == 5:
                        b.MAXUSE += 1
                    continue
                sig = q["s"] + "|" + "|".join(sorted(q["o"]))
                if sig in sigs:
                    q = None
                    continue
                sigs.add(sig)
                break
            if q:
                sq.append(q)
        qs = cq + bq + sq
        for q in qs:
            if q["tip"] != "Hesaplama":
                q["_t"] = set(q["_t"]) | {"O:" + o for o in q["o"] if len(o) > 25}
        if len(qs) < quota:
            print("  eksik:", k, len(qs), "/", quota)
        rapor[k] = dict(hesap=len(cq), bilgi=len(fq), kume=len(kq), ifade=len(sq), toplam=len(qs),
                        maxuse=max(b.use.values()) if b.use else 0,
                        ort_kullanim=round(sum(b.use.values()) / max(1, len(b.use)), 2),
                        ifade_sayisi=len(b.allT) + len(b.allF))
        tum += qs[:quota]
    return tum, rapor


def plan_dagilim():
    """Her deneme için kanun başına soru sayısı (toplam 20)."""
    D = [collections.Counter() for _ in range(50)]
    for k, n in QUOTA.items():
        for d in range(50):
            D[d][k] = (d + 1) * n // 50 - d * n // 50
    # 20'ye tamamla
    for _ in range(500):
        fazla = [d for d in range(50) if sum(D[d].values()) > 20]
        eksik = [d for d in range(50) if sum(D[d].values()) < 20]
        if not fazla:
            break
        a, b = fazla[0], eksik[0]
        k = max(D[a], key=lambda x: D[a][x] - D[b][x])
        D[a][k] -= 1
        D[b][k] += 1
    assert all(sum(x.values()) == 20 for x in D)
    return D


def karistir(lst):
    """Deneme içi sıra: kanunlar karışık, art arda aynı kanun yok, hesap ve kavram soruları serpiştirilmiş."""
    for _ in range(300):
        kalan = lst[:]
        sira = []
        while kalan:
            onceki = sira[-1] if sira else None
            say = collections.Counter(q["k"] for q in kalan)
            aday = [q for q in kalan if not onceki or q["k"] != onceki["k"]]
            if not aday:
                break
            def puan(q):
                p = say[q["k"]] * 0.6 + rng.random() * 2.0
                if onceki and (q["tip"] != "Kavram") == (onceki["tip"] != "Kavram") and q["tip"] != "Kavram":
                    p -= 1.5
                return p
            q = max(aday, key=puan)
            sira.append(q)
            kalan.remove(q)
        if len(sira) == len(lst):
            return sira
    return lst


def dagit(tum):
    D = plan_dagilim()
    byk = collections.defaultdict(list)
    for q in tum:
        byk[q["k"]].append(q)
    out = [[] for _ in range(50)]
    for k, qs in byk.items():
        calc = [q for q in qs if q["tip"] != "Kavram" and q.get("_g")]
        rest = [q for q in qs if q not in calc]
        rng.shuffle(calc)
        rng.shuffle(rest)
        # hesap ve kavram sorularını orantılı serpiştir
        pool = [q for _, q in sorted([((i + 0.5) / len(calc), q) for i, q in enumerate(calc)] +
                                     [((i + 0.5) / len(rest), q) for i, q in enumerate(rest)], key=lambda x: x[0])]
        for d in range(50):
            need = D[d][k]
            used = set().union(*[q["_t"] for q in out[d]]) if out[d] else set()
            for _ in range(need):
                j = next((j for j, q in enumerate(pool) if not (q["_t"] & used)), 0)
                q = pool.pop(j)
                used |= q["_t"]
                out[d].append(q)
    # denemeler arasında hesap sorusu sayısını dengele (aynı kanundan takasla)
    def hesap(d):
        return sum(1 for q in out[d] if q["tip"] != "Kavram")
    for _ in range(400):
        sirali = sorted(range(50), key=hesap)
        lo, hi = sirali[0], sirali[-1]
        if hesap(hi) - hesap(lo) <= 2:
            break
        takas = False
        for qh in [q for q in out[hi] if q["tip"] != "Kavram"]:
            for ql in [q for q in out[lo] if q["tip"] == "Kavram" and q["k"] == qh["k"]]:
                uh = set().union(*[q["_t"] for q in out[hi] if q is not qh])
                ul = set().union(*[q["_t"] for q in out[lo] if q is not ql])
                if qh["_t"] & ul or ql["_t"] & uh:
                    continue
                out[hi].remove(qh); out[lo].remove(ql)
                out[hi].append(ql); out[lo].append(qh)
                takas = True
                break
            if takas:
                break
        if not takas:
            break
    res = []
    for d in range(50):
        assert len(out[d]) == 20, (d, len(out[d]))
        out[d] = karistir(out[d])
        for n, q in enumerate(out[d]):
            q = dict(q)
            q["d"], q["n"], q["id"] = d + 1, n + 1, d * 20 + n + 1
            res.append(q)
    return res


def dengele(qs):
    cnt = collections.Counter(q["a"] for q in qs)
    movable = [q for q in qs if q.get("mv")]
    rng.shuffle(movable)
    for _ in range(3000):
        hi = max(range(5), key=lambda i: cnt[i])
        lo = min(range(5), key=lambda i: cnt[i])
        if cnt[hi] - cnt[lo] <= 3:
            break
        cand = next((q for q in movable if q["a"] == hi), None)
        if cand is None:
            break
        o = cand["o"]
        o[hi], o[lo] = o[lo], o[hi]
        cand["a"] = lo
        cnt[hi] -= 1
        cnt[lo] += 1
        movable.remove(cand)
    # "doğrudur" sorularının açıklaması harfler kesinleştikten sonra yazılır
    for q in qs:
        if q.get("_fs"):
            tst, fs = q["_fs"]
            q["e"] = (f"Doğru olan ifade: «{tst}» Diğer şıklardaki hatalar — " +
                      " ".join(f"{L[q['o'].index(f)]}) {c}" for f, c in sorted(fs, key=lambda x: q['o'].index(x[0]))))
    return qs


def harf_deneme(qs):
    """Her denemede cevap harflerini dengele (yalnızca yer değiştirebilen şıklar)."""
    byd = collections.defaultdict(list)
    for q in qs:
        byd[q["d"]].append(q)
    for d, l in byd.items():
        cnt = collections.Counter(q["a"] for q in l)
        mov = [q for q in l if q.get("mv")]
        rng.shuffle(mov)
        for _ in range(60):
            hi = max(range(5), key=lambda i: cnt[i])
            lo = min(range(5), key=lambda i: cnt[i])
            if cnt[hi] - cnt[lo] <= 2:
                break
            cand = next((q for q in mov if q["a"] == hi), None)
            if cand is None:
                break
            o = cand["o"]
            o[hi], o[lo] = o[lo], o[hi]
            cand["a"] = lo
            cnt[hi] -= 1
            cnt[lo] += 1
            mov.remove(cand)
    return qs


def dogrula(qs):
    hata = []
    sig = collections.Counter(q["s"] + "|" + "|".join(sorted(q["o"])) for q in qs)
    for q in qs:
        if len(q["o"]) != 5 or len(set(q["o"])) != 5:
            hata.append((q["id"], "şık"))
        if not (0 <= q["a"] <= 4):
            hata.append((q["id"], "cevap"))
        if any(not str(o).strip() for o in q["o"]):
            hata.append((q["id"], "boş şık"))
    hata += [("tekrar", s[:60]) for s, c in sig.items() if c > 1]
    return hata


if __name__ == "__main__":
    tum, rapor = main()
    for k, v in rapor.items():
        print(k, v)
    qs = dagit(tum)
    qs = harf_deneme(qs)
    qs = dengele(qs)
    for q in qs:
        for x in ("mv", "_t", "_g", "_fs"):
            q.pop(x, None)
    h = dogrula(qs)
    print("toplam", len(qs), "hata", h[:10])
    print("cevap harfleri", collections.Counter(L[q["a"]] for q in qs))
    print("tip", collections.Counter(q["tip"] for q in qs))
    print("ref", collections.Counter(q["ref"].split(":")[0] if re.match(r"^\d{4}/", q["ref"]) else q["ref"][:14] for q in qs).most_common(12))
    import os
    os.makedirs("out", exist_ok=True)
    json.dump(qs, open("out/questions.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
