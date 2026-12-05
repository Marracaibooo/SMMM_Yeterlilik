"""Baştan anlatım üretici: her soru için "hiç bilmeyen birine anlatır gibi" çözüm + "Akılda tut" kuralı.

Anlatımlar bir kez, Claude Message Batches API ile (yarı fiyat) üretilir, doğrulanır ve src/basit/<kod>.json
dosyasına yazılır. Uygulama bu dosyaları içinde taşır; çalışırken internete bağlanmaz, API anahtarı uygulamaya
girmez. Anahtar yalnız bu betiğe ortam değişkeniyle verilir (GitHub'da ANTHROPIC_API_KEY sırrı).

Komutlar
  tahmin    eksik anlatım sayısı ve yaklaşık maliyet (API çağrısı yok)
  calistir  eksikleri gönderir, bitmesini bekler, doğrular, kaydeder; reddedilenleri bir kez düzeltme notuyla
            yeniden ister. --bekle süresi dolarsa iş tools/ai/bekleyen.json'a yazılır, sonraki çalıştırma kaldığı
            yerden devam eder.
  durum     bekleyen işin durumu          iptal   bekleyen işi iptal eder
  kontrol   mevcut anlatımları çevrimdışı sayar ve yeniden doğrular

Örnek
  ANTHROPIC_API_KEY=... python3 tools/ai/basit_uret.py calistir --sinir 20          # pilot: 20 soru
  ANTHROPIC_API_KEY=... python3 tools/ai/basit_uret.py calistir --sinir 0 --bekle 19800   # hepsi

Yalnız Python standart kitaplığı kullanır."""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import random
import re
import sys
import time
import urllib.error
import urllib.request

KOK = pathlib.Path(__file__).resolve().parents[2]
DERS = KOK / 'src' / 'dersler'
BASIT = KOK / 'src' / 'basit'
AI = pathlib.Path(__file__).resolve().parent
BEKLEYEN = AI / 'bekleyen.json'
REDDEDILEN = AI / 'reddedilen.json'
RAPOR = AI / 'rapor.md'
SIRA = ['finansal', 'maliyet', 'hukuk', 'spk', 'fta', 'denetim', 'vergi', 'meslek']
TABAN = os.environ.get('ANTHROPIC_BASE_URL', 'https://api.anthropic.com').rstrip('/')
SURUM = os.environ.get('ANTHROPIC_VERSION', '2026-10-21')
ESKI_SURUM = '2023-06-01'
DENEME_HAKKI = 2          # bir soru en fazla kaç kez istenir (ilk istek + bir düzeltme)

# Standart fiyat, $ / milyon token (Aralık 2026). Toplu iş (batch) bunun yarısıdır.
FIYAT = {
    'claude-sonnet-5-5': (2.00, 10.00),
    'claude-haiku-5-5': (0.10, 0.50),
    'claude-opus-5-5': (4.00, 20.00),
}
TOPLU = 0.5

SISTEM = """Sen SMMM yeterlilik sınavına hazırlanan adaylara özel ders veren, sabırlı ve konusuna hâkim bir öğretmensin. Sana çoktan seçmeli bir soru, doğru cevabı ve kısa bir çözüm veriliyor. Öğrenci bu soruyu yanlış yaptı ya da boş bıraktı; kısa çözümü okuyunca da anlamadı. Görevin, aynı çözümü konuyu hiç bilmeyen birine anlatır gibi baştan ve sade bir dille anlatmak.

Nasıl anlatacaksın:
- Önce sorunun aslında ne istediğini bir iki cümleyle günlük dille söyle.
- Gereken kavramı gündelik hayattan kısa bir benzetmeyle aç. Teknik bir terimi ilk kullandığında ne demek olduğunu hemen yanında söyle.
- Sonra doğru cevaba nasıl varıldığını adım adım anlat. Hesap varsa önce formülü sözle yaz, sonra rakamları yerine koyup her işlemi ayrı ayrı göster.
- Öğrencilerin en sık düştüğü tuzağı bir cümleyle göster: en çok karıştırılan yanlış şık neden yanlış?
- "Sen" diye hitap et. Sıcak ama ciddi ol; övgüyle ya da "Harika soru" gibi girişlerle başlama.

Kurallar:
- Mevzuat ve hesap bilgisi olarak yalnızca soruda, şıklarda ve kısa çözümde verilenleri kullan; kavramları genel, yerleşik anlamlarıyla açıklayabilirsin. Kısa çözüm doğrudur; onunla çelişme, ona ya da bu talimatlara atıf yapma.
- Kaynakta geçmeyen yeni bir oran, tutar, süre, tarih, sınır ya da madde numarası yazma. Rakamla yazdığın her sayı ya kaynakta geçmeli ya da kaynaktaki sayılarla yaptığın bir işlemin sonucu olmalı. Tutarları kaynaktaki yazımla yaz ("1.500.000 TL" gibi; "1,5 milyon" deme). Benzetmelerde rakam kullanma; bir şey sayman gerekirse yazıyla yaz (iki, üç).
- Şıklara harfle (A, B, C, D, E) atıf yapma, çünkü şıkların yeri değişebilir; şıkları içerikleriyle an ("Bankalar hesabını borçlandıran şık" gibi). Öncüllere I, II, III diye atıf yapabilirsin.
- Başlık, madde işareti, numaralı liste, tablo, kalın yazı ve emoji kullanma. Düz paragraflar yaz: en fazla dört kısa paragraf, toplam 90–180 kelime.
- En sona ayrı bir satır olarak "AKILDA TUT: " ile başlayan, sınavda işine yarayacak tek cümlelik bir kural yaz."""
ISTEM_SURUM = hashlib.sha1(SISTEM.encode('utf-8')).hexdigest()[:8]


# ---------------------------------------------------------------- veri

def dersler_oku(kodlar):
    out = {}
    for kod in kodlar:
        paket = json.loads((DERS / f'{kod}.json').read_text(encoding='utf-8'))
        for q in paket['q']:
            if 'h' not in q:
                sys.exit(f'{kod}: sorularda içerik özeti (h) yok; önce python3 tools/smmm/duzen.py {kod} çalıştır.')
        out[kod] = paket
    return out


def basit_oku(kod):
    yol = BASIT / f'{kod}.json'
    if not yol.exists():
        return {'bilgi': {}, 'a': {}}
    x = json.loads(yol.read_text(encoding='utf-8'))
    x.setdefault('a', {})
    x.setdefault('bilgi', {})
    return x


def basit_yaz(kod, veri):
    """Her anlatım ayrı satırda: GitHub'da okunur, değişiklikler satır satır görünür."""
    BASIT.mkdir(parents=True, exist_ok=True)
    satirlar = [f'{json.dumps(h)}:{json.dumps(v, ensure_ascii=False)}' for h, v in sorted(veri['a'].items())]
    metin = ('{"bilgi":' + json.dumps(veri['bilgi'], ensure_ascii=False, sort_keys=True) + ',"a":{\n'
             + ',\n'.join(satirlar) + '\n}}\n')
    (BASIT / f'{kod}.json').write_text(metin, encoding='utf-8')


def json_oku(yol, bos):
    return json.loads(yol.read_text(encoding='utf-8')) if yol.exists() else bos


def json_yaz(yol, veri):
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=1, sort_keys=True) + '\n', encoding='utf-8')


def istek_metni(meta, q, duzeltme=None):
    satir = [f"Ders: {meta['ad']}", f"Bölüm: {q['k']} · Konu: {q['konu']} · Soru tipi: {q['tip']}", '',
             'SORU:', q['s'], '', 'ŞIKLAR:']
    satir += [f'- {o}' for o in q['o']]
    satir += ['', f"DOĞRU CEVAP: {q['o'][q['a']]}", '', 'KISA ÇÖZÜM (doğrudur):', q['e']]
    if q.get('ref'):
        satir += ['', f"Etiket: {q['ref']}"]
    if duzeltme:
        satir += ['', 'DİKKAT, önceki anlatımında şu sorunlar vardı; bu kez bunları yapma:', duzeltme]
    return '\n'.join(satir)


def kaynak_metin(meta, q):
    return '\n'.join([q['s'], *q['o'], q['e'], q.get('ref') or '', q['k'], q['konu']])


# ---------------------------------------------------------------- doğrulama

def kucuk(s):
    return s.replace('I', 'ı').replace('İ', 'i').lower()


SAYI_RE = re.compile(r'(?<![\d.,])\d{1,3}(?:\.\d{3})+(?:,\d+)?(?!\d)|(?<![\d.,])\d+(?:,\d+)?(?!\d)')
DEGER = {'sıfır': 0, 'bir': 1, 'iki': 2, 'üç': 3, 'dört': 4, 'beş': 5, 'altı': 6, 'yedi': 7, 'sekiz': 8,
         'dokuz': 9, 'on': 10, 'yirmi': 20, 'otuz': 30, 'kırk': 40, 'elli': 50, 'altmış': 60, 'yetmiş': 70,
         'seksen': 80, 'doksan': 90}
CARPAN = {'yüz': 100, 'bin': 1000, 'milyon': 10 ** 6, 'milyar': 10 ** 9}
SOZ = '(?:' + '|'.join(sorted(list(DEGER) + list(CARPAN), key=len, reverse=True)) + ')'
SOZ_DIZI = rf'(?<![\wçğıöşü]){SOZ}(?:\s+{SOZ})*(?![\wçğıöşü])'
BIRIM = r'(?:yıl|ay|gün|iş\s+günü|hafta|saat|dakika|kat|katı|puan|kişi|üye|ortak|pay)'
SOZ_BIRIM_RE = re.compile(rf'(?P<s>{SOZ_DIZI})\s+{BIRIM}(?![\wçğıöşü])|yüzde\s+(?P<y>{SOZ_DIZI})')
SOZ_TUM_RE = re.compile(SOZ_DIZI)


def soz_deger(s):
    top = cur = 0
    for w in s.split():
        if w in DEGER:
            cur += DEGER[w]
        elif w == 'yüz':
            cur = (cur or 1) * 100
        else:
            top += (cur or 1) * CARPAN[w]
            cur = 0
    return top + cur


def sayi_deger(t):
    return float(t.replace('.', '').replace(',', '.')), (len(t.split(',')[1]) if ',' in t else 0)


def sayilar(metin, tum_sozler=False, konumlu=False):
    """(değer, ondalık hane[, konum]) listesi, metindeki sırayla. Rakamlar Türkçe yazımla (1.500.000,25);
    yazıyla sayılar (on yıl, yüzde yirmi) birimle birlikte; tum_sozler ile birimsiz olanlar da."""
    out = []
    for m in SAYI_RE.finditer(metin):
        out.append((*sayi_deger(m.group(0)), m.start()))
    k = kucuk(metin)
    if tum_sozler:
        out += [(float(soz_deger(m.group(0))), 0, m.start()) for m in SOZ_TUM_RE.finditer(k)]
    else:
        for m in SOZ_BIRIM_RE.finditer(k):
            g = 's' if m.group('s') else 'y'
            out.append((float(soz_deger(m.group(g))), 0, m.start(g)))
    out.sort(key=lambda x: x[2])
    return out if konumlu else [(v, d) for v, d, _ in out]


NUM = r'\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?'
BIRIM_SOZ = r'(?:TL|₺|ay|gün|yıl|adet|birim|kg|saat|kişi)(?![\wçğıöşü])'
TERIM = rf'(?:%\s*)?(?:{NUM})(?:\s*{BIRIM_SOZ})?'
ISLEM = r'(?:\s*[+\-−–×x*÷/·]\s*|\s+:\s+)'
AY = r'(?:Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık)'
ONCE_RE = re.compile(rf'(?:[+\-−–×x*÷/·(]|\d\s+:|{AY})\s*$')
SONRA_RE = re.compile(rf'^\s*{AY}')
IFADE_RE = re.compile(rf'(?<![\d.,])(?P<sol>\(?\s*{TERIM}(?:\s*\)?{ISLEM}\(?\s*{TERIM}\s*\)?)+)\s*=\s*'
                      rf'(?P<isaret>[−\-–])?\s*(?P<sag>(?:%\s*)?(?P<sagsayi>{NUM}))(?!\d)')
PARCA_RE = re.compile(rf'%|{NUM}|[+\-−–×x*÷/:·()]')
BIRIM_SIL = re.compile(rf'\s*{BIRIM_SOZ}')


def hesapla(sol):
    """'(11.000.000 + 500.000 − 4.600.000) × %25' gibi bir ifadeyi hesaplar → (değer, yuvarlama payı) ya da None.
    Ondalıklı yazılmış terimler (26,625 · 19,4167) yuvarlanmış olabilir; pay, onların yarım basamak oynamasından
    gelir. Tam sayılar ve tam yüzdeler kesin kabul edilir."""
    parca, terim, yuzde = [], [], False
    for t in PARCA_RE.findall(BIRIM_SIL.sub('', sol)):
        if t == '%':
            yuzde = True
            continue
        if t[0].isdigit():
            v, dec = sayi_deger(t)
            terim.append((len(parca), v, dec, yuzde))
            parca.append(None)
            yuzde = False
        else:
            parca.append({'×': '*', 'x': '*', '·': '*', '÷': '/', ':': '/', '−': '-', '–': '-'}.get(t, t))
    if sum(p == '(' for p in parca) != sum(p == ')' for p in parca):
        parca = [p for p in parca if p not in ('(', ')')]          # dengesiz parantez: yok say
        konumlar = [k for k, p in enumerate(parca) if p is None]
        terim = [(k, *x[1:]) for k, x in zip(konumlar, terim)]

    def deger(degisen=None):
        py = list(parca)
        for n, (k, v, dec, yz) in enumerate(terim):
            if degisen and degisen[0] == n:
                v += degisen[1]
            py[k] = f'({v!r}/100)' if yz else repr(v)
        try:
            return float(eval(''.join(py), {'__builtins__': {}}, {}))      # yalnız sayı, işlem ve parantez
        except Exception:
            return None

    v0 = deger()
    if v0 is None:
        return None
    pay = 0.0
    for n, (_, v, dec, _) in enumerate(terim):
        if dec:
            oynama = [deger((n, d)) for d in (0.5 * 10 ** -dec, -0.5 * 10 ** -dec)]
            pay += max(abs(x - v0) for x in oynama if x is not None) if any(x is not None for x in oynama) else 0
    return v0, pay


def ifadeler(metin):
    """Metindeki 'a op b … = c' işlemleri: (doğru sonuçların konumları, yanlış işlemler)."""
    dogru, yanlis = set(), []
    for m in IFADE_RE.finditer(metin):
        once = metin[:m.start()]
        cumle = re.split(r'[.;:=]\s|[=;]', once)[-1] if once else ''
        if ONCE_RE.search(once[-12:]) or SONRA_RE.match(metin[m.end():m.end() + 12]) or re.search(r'[+−×÷·]', cumle):
            continue           # işlemin başı görünmüyor (araya söz girmiş) ya da tarih hesabı (1 Nisan 2026 + 3 ay …)
        r = hesapla(m.group('sol'))
        if r is None:
            continue
        v, pay = r
        sag, dec = sayi_deger(m.group('sagsayi'))
        if m.group('isaret'):
            sag = -sag
        adaylar = [v, abs(v)] + ([v * 100, v / 100] if '%' in m.group('sag') or '%' in m.group('sol') else [])
        tol = pay + 0.5 * 10 ** (-dec) + 1e-9 * max(1.0, abs(v))
        if any(abs(sag - a) <= tol or abs(abs(sag) - a) <= tol for a in adaylar):
            dogru.add(m.start('sagsayi'))
        else:
            yanlis.append((m.group(0).strip(), v))
    return dogru, yanlis


def yakin(x, dec, v):
    return abs(x - v) <= 0.5 * 10 ** (-dec) + 1e-9 * max(1.0, abs(v))


SABIT = [100.0, 12.0, 2.0, 1.0, 360.0, 365.0]


def turetilir(x, dec, havuz):
    """Hesap sorularında: x, bilinen iki sayıyla tek bir işlemin sonucu mu (a+b, a−b, a×b, a÷b, yüzdeler)?"""
    if x in SABIT:
        return True           # yüzde, ay, yarı, gün sayısı: hesaplarda kaynakta yazmasa da kullanılır
    if x <= 12 and float(x).is_integer():
        return False          # küçük tam sayılar (süre, adet) kaynakta doğrudan geçmeli
    ops = list(havuz) + SABIT
    for a in ops:
        for b in ops:
            aday = [a + b, a - b, a * b, a * b / 100, a * (1 + b / 100), a * (1 - b / 100)]
            if b:
                aday += [a / b, a / b * 100, a / (1 + b / 100)]
            if any(yakin(x, dec, v) for v in aday):
                return True
    return False


def sayi_denetle(metin, kaynak, hesapli):
    bilinen = {v for v, _ in sayilar(kaynak, tum_sozler=True)}
    havuz = sorted(bilinen)
    yabanci = []
    dogru_sonuc, _ = ifadeler(metin)
    for x, dec, yer in sayilar(metin, konumlu=True):
        if x == 0 or any(yakin(x, dec, v) for v in bilinen):
            continue
        if yer in dogru_sonuc:                 # doğrulanmış bir işlemin sonucu
            havuz.append(x)
            bilinen.add(x)
            continue
        if hesapli and turetilir(x, dec, havuz):
            havuz.append(x)
            bilinen.add(x)
            continue
        yabanci.append(x)
    return yabanci


HARF_RE = [
    re.compile(r'(?<![\wÇĞİÖŞÜçğıöşü/])[A-E][\)\'’]?\s*(?:[şŞ][ıI][kK]|[sS]eçene|[cC]evab|[cC]evap|[yY]anıt)'),
    re.compile(r'(?:[şŞ]ık|[sS]eçenek|[cC]evap|[yY]anıt)\w*\s+[A-E](?![\wÇĞİÖŞÜçğıöşü])'),
    re.compile(r'(?m)^\s*[A-E]\)\s'),
]
ATIF_RE = re.compile(r'kısa çözüm|bu talimat|talimatlar(?:a|da|ım)|yapay zek|dil modeli|prompt', re.I)
DURAK = {'olarak', 'ancak', 'veya', 'için', 'gibi', 'daha', 'olan', 'olur', 'eder', 'edilir', 'yapılır',
         'hesabı', 'tutarı', 'şeklinde', 'tarafından', 'göre', 'kadar', 'ilgili', 'aşağıdaki', 'hangisi'}


def cevap_geciyor(metin, cevap):
    ns = sayilar(cevap)
    if ns:
        ms = sayilar(metin)
        return all(any(yakin(x, d, v) or yakin(v, dd, x) for v, dd in ms) for x, d in ns)
    kel = [w for w in re.findall(r'[a-zçğıöşüâîû]+', kucuk(cevap)) if len(w) >= 4 and w not in DURAK]
    if len(kel) < 2:
        return True
    mk = kucuk(metin)
    return sum(1 for w in kel if w[:5] in mk) / len(kel) >= 0.5


def ayikla(metin):
    """Model çıktısını gövde paragrafları + kural olarak ayırır; biçim işaretlerini temizler."""
    t = metin.replace('\r', '').replace('**', '').replace('__', '').strip()
    m = re.search(r'(?im)^[\s>*_#-]*akılda\s+tut\s*:\s*', t) or re.search(r'(?i)akılda\s+tut\s*:\s*', t)
    if not m:
        return None, None
    govde, kural = t[:m.start()], t[m.end():].strip()
    kural = re.sub(r'\s+', ' ', kural.split('\n\n')[0]).strip()
    paras = []
    for p in re.split(r'\n\s*\n', govde):
        satirlar = [re.sub(r'^\s*(?:#+\s*|[-*•]\s+|\d+[.)]\s+)', '', s).strip() for s in p.split('\n')]
        p = ' '.join(s for s in satirlar if s)
        if p:
            paras.append(p)
    return paras, kural


def tr_sayi(v):
    t = f'{v:,.2f}'.replace(',', ' ').replace('.', ',').replace(' ', '.')
    return t[:-3] if t.endswith(',00') else t.rstrip('0')


def dogrula(meta, q, metin, kesik=False):
    sorun = []
    if kesik:
        sorun.append(('kesik', 'Anlatım yarıda kesildi; daha kısa yaz.'))
    paras, kural = ayikla(metin or '')
    if paras is None:
        return None, sorun + [('bicim', 'En sona "AKILDA TUT: " ile başlayan tek cümlelik kural satırını yazmadın.')]
    govde = '\n\n'.join(paras)
    kelime = len(govde.split())
    if kelime < 60:
        sorun.append(('bicim', f'Anlatım çok kısa ({kelime} kelime); 90–180 kelime yaz.'))
    if kelime > 260:
        sorun.append(('bicim', f'Anlatım çok uzun ({kelime} kelime); en fazla 180 kelime yaz.'))
    if len(paras) > 6:
        sorun.append(('bicim', 'Çok fazla paragraf var; en fazla dört kısa paragraf yaz.'))
    if not 15 <= len(kural) <= 260:
        sorun.append(('bicim', 'AKILDA TUT satırı tek ve kısa bir cümle olmalı.'))
    tum = govde + '\n' + kural
    if any(r.search(tum) for r in HARF_RE):
        sorun.append(('harf', 'Şıklara harfle (A, B, C…) atıf yaptın; şıkları içerikleriyle an.'))
    if ATIF_RE.search(tum):
        sorun.append(('atif', '"Kısa çözüm"e, talimatlara ya da kendine atıf yaptın; doğrudan konuyu anlat.'))
    yab = sayi_denetle(tum, kaynak_metin(meta, q), q['tip'] in ('Hesaplama', 'Yevmiye kaydı'))
    if yab:
        liste = ', '.join(tr_sayi(v) for v in sorted(set(yab)))
        sorun.append(('sayi', f'Kaynakta olmayan sayılar kullandın: {liste}. Yalnız soruda, şıklarda ve kısa '
                              f'çözümde geçen sayıları ya da onlarla yaptığın işlemlerin sonuçlarını yaz; '
                              f'benzetmelerde rakam kullanma.'))
    _, yanlis = ifadeler(tum)
    if yanlis:
        ifade, v = yanlis[0]
        sorun.append(('hesap', f'Şu işlemin sonucu yanlış: "{ifade}" (doğrusu yaklaşık {tr_sayi(v)}). '
                               f'Her işlemi yeniden kontrol et.'))
    if not cevap_geciyor(govde, q['o'][q['a']]):
        sorun.append(('cevap', 'Doğru cevabı (doğru şıkkın içeriğini) anlatımda açıkça söylemedin.'))
    if sorun:
        return None, sorun
    return [govde, kural], []


# ---------------------------------------------------------------- API

class ApiHata(Exception):
    def __init__(self, kod, govde):
        super().__init__(f'HTTP {kod}: {govde[:600]}')
        self.kod, self.govde = kod, govde


class Api:
    def __init__(self, anahtar, surum=SURUM, yetki='bearer'):
        self.anahtar, self.surum, self.yetki = anahtar, surum, yetki

    def basliklar(self):
        b = {'anthropic-version': self.surum, 'content-type': 'application/json'}
        if self.yetki == 'bearer':
            b['authorization'] = f'Bearer {self.anahtar}'
        else:
            b['x-api-key'] = self.anahtar
        return b

    def cagir(self, yontem, yol, veri=None, ham=False, deneme=6):
        url = yol if yol.startswith('http') else TABAN + yol
        govde = json.dumps(veri, ensure_ascii=False).encode('utf-8') if veri is not None else None
        for i in range(deneme):
            istek = urllib.request.Request(url, data=govde, method=yontem, headers=self.basliklar())
            try:
                with urllib.request.urlopen(istek, timeout=300) as y:
                    icerik = y.read()
                    return icerik.decode('utf-8') if ham else json.loads(icerik)
            except urllib.error.HTTPError as e:
                metin = e.read().decode('utf-8', 'replace')
                if e.code in (429, 500, 502, 503, 504, 529) and i < deneme - 1:
                    bekle = min(120, 5 * 2 ** i)
                    print(f'  API meşgul ({e.code}), {bekle} sn sonra yeniden denenecek')
                    time.sleep(bekle)
                    continue
                raise ApiHata(e.code, metin)
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                if i < deneme - 1:
                    time.sleep(min(120, 5 * 2 ** i))
                    continue
                raise ApiHata(0, str(e))


def ayar_varsayilan(model, effort):
    if 'haiku' in model:
        return {'max_tokens': 1200, 'thinking': {'type': 'disabled'}, 'effort': effort}
    return {'max_tokens': 1200, 'thinking': {'type': 'between_tools'}, 'effort': effort}


def parametre(model, ayar, metin):
    p = {'model': model, 'max_tokens': ayar['max_tokens'], 'system': SISTEM,
         'messages': [{'role': 'user', 'content': metin}]}
    if ayar.get('thinking'):
        p['thinking'] = ayar['thinking']
    if ayar.get('effort'):
        p['output_config'] = {'effort': ayar['effort']}
    return p


def mesaj_metni(mesaj):
    return ''.join(b.get('text', '') for b in mesaj.get('content', []) if b.get('type') == 'text')


def on_deneme(api, model, ayar, metin):
    """Toplu işten önce tek bir eşzamanlı istek: anahtar, model ve parametreler doğru mu? Uyumsuz parametreyi
    (düşünme, effort, API sürümü, yetki başlığı) ayıklar; sonucu boşa gitmez, ilk soru olarak kullanılır."""
    for _ in range(6):
        try:
            return api.cagir('POST', '/v1/messages', parametre(model, ayar, metin)), ayar
        except ApiHata as e:
            g = e.govde.lower()
            if e.kod == 401 and api.yetki == 'bearer':
                print('  Bearer yetkisi reddedildi; x-api-key başlığı deneniyor.')
                api.yetki = 'x-api-key'
            elif e.kod == 400 and 'version' in g and api.surum != ESKI_SURUM:
                print(f'  API sürümü {api.surum} kabul edilmedi; {ESKI_SURUM} deneniyor.')
                api.surum = ESKI_SURUM
            elif e.kod == 400 and 'thinking' in g and ayar.get('thinking'):
                print(f"  thinking={ayar['thinking']} kabul edilmedi; varsayılan kullanılacak.")
                ayar = dict(ayar, thinking=None, max_tokens=4000)
            elif e.kod == 400 and ('output_config' in g or 'effort' in g) and ayar.get('effort'):
                print('  effort ayarı kabul edilmedi; varsayılan kullanılacak.')
                ayar = dict(ayar, effort=None)
            else:
                raise
    raise SystemExit('Ön deneme başarısız oldu.')


# ---------------------------------------------------------------- iş akışı

def secim(paketler, sinir, reddedilen, zorla):
    """Eksik (ya da soru değiştiği için eskimiş) anlatımlar. Pilotta dersler arasında sırayla, ders içinde
    karışık sırayla seçilir ki her dersten ve her soru tipinden örnek çıksın."""
    kuyruk = {}
    for kod, paket in paketler.items():
        var = basit_oku(kod)['a']
        qs = [q for q in paket['q'] if q['h'] not in var
              and (zorla or reddedilen.get(f"{kod}-{q['h']}", {}).get('n', 0) < DENEME_HAKKI)]
        qs.sort(key=lambda q: q['id'])
        random.Random(f'pilot-{kod}').shuffle(qs)
        kuyruk[kod] = qs
    out = []
    while any(kuyruk.values()) and (not sinir or len(out) < sinir):
        for kod in paketler:
            if kuyruk[kod] and (not sinir or len(out) < sinir):
                out.append((kod, kuyruk[kod].pop(0)))
    return out


def tahmini_token(metin):
    return len(metin) / 2.6       # Türkçe için kaba oran; pilot gerçek değeri verir


def maliyet(model, giris, cikis, toplu=True):
    fi, fo = FIYAT.get(model, FIYAT['claude-sonnet-5-5'])
    k = TOPLU if toplu else 1.0
    return (giris * fi + cikis * fo) / 1e6 * k


def usd(x):
    return f'${x:,.2f}' if x >= 0.1 else f'${x:,.4f}'


def cmd_tahmin(a):
    kodlar = ders_listesi(a.dersler)
    paketler = dersler_oku(kodlar)
    sec = secim(paketler, a.sinir, json_oku(REDDEDILEN, {}), a.zorla)
    toplam_q = sum(len(p['q']) for p in paketler.values())
    var = sum(len(basit_oku(k)['a']) for k in kodlar)
    sistem_t = tahmini_token(SISTEM)
    giris = sum(sistem_t + tahmini_token(istek_metni(paketler[k]['meta'], q)) for k, q in sec)
    cikis = 560 * len(sec)
    print(f'Dersler: {", ".join(kodlar)} · soru: {toplam_q} · mevcut anlatım: {var} · bu çalıştırmada: {len(sec)}')
    for model in FIYAT:
        m = maliyet(model, giris * 1.08, cikis * 1.08)      # %8 pay: düzeltme turu
        print(f'  {model:18} ≈ {usd(m)} (toplu iş fiyatı; giriş ≈ {giris / 1e6:.2f} M, çıkış ≈ {cikis / 1e6:.2f} M token)')
    print('Not: Türkçe için token sayısı kaba tahmindir; pilot çalıştırması gerçek maliyeti ölçer.')


def ders_listesi(s):
    if not s:
        return list(SIRA)
    kodlar = [x.strip() for x in s.split(',') if x.strip()]
    for k in kodlar:
        if k not in SIRA:
            sys.exit(f'Bilinmeyen ders: {k} (geçerli: {", ".join(SIRA)})')
    return kodlar


class Oturum:
    """Bir çalıştırmanın sayaçları ve raporu."""

    def __init__(self, model):
        self.model = model
        self.giris = self.cikis = 0
        self.ucret = 0.0
        self.kabul = {}
        self.duzeltme = {}
        self.kalici = {}
        self.ornek = []
        self.notlar = []

    def kullanim(self, u, toplu):
        if not u:
            return
        g = u.get('input_tokens', 0) + u.get('cache_creation_input_tokens', 0) + u.get('cache_read_input_tokens', 0)
        c = u.get('output_tokens', 0)
        self.giris += g
        self.cikis += c
        self.ucret += maliyet(self.model, g, c, toplu)


def kaydet_sonuc(oturum, paketler, veriler, reddedilen, kod, h, metin, kesik, hata=None):
    """Bir sonucu doğrular; kabul edilirse veriye ekler, edilmezse düzeltme notunu döndürür."""
    paket = paketler[kod]
    q = next((x for x in paket['q'] if x['h'] == h), None)
    if q is None:
        return None
    anahtar = f'{kod}-{h}'
    kayit = reddedilen.get(anahtar, {'n': 0})
    kayit['n'] = kayit.get('n', 0) + 1
    if hata:
        sorun = [('hata', hata)]
        deger = None
    else:
        deger, sorun = dogrula(paket['meta'], q, metin, kesik)
    if deger:
        veriler[kod]['a'][h] = deger
        reddedilen.pop(anahtar, None)
        oturum.kabul[kod] = oturum.kabul.get(kod, 0) + 1
        if len(oturum.ornek) < 6 and not any(o[0] == kod for o in oturum.ornek):
            oturum.ornek.append((kod, q, deger))
        return None
    kayit['neden'] = [s[0] for s in sorun]
    kayit['ayrinti'] = [s[1] for s in sorun][:3]
    reddedilen[anahtar] = kayit
    if kayit['n'] >= DENEME_HAKKI:
        oturum.kalici[kod] = oturum.kalici.get(kod, 0) + 1
        return None
    oturum.duzeltme[kod] = oturum.duzeltme.get(kod, 0) + 1
    return '\n'.join('- ' + s[1] for s in sorun if s[0] != 'hata')


def toplu_gonder(api, model, ayar, istekler):
    govde = {'requests': [{'custom_id': cid, 'params': parametre(model, ayar, metin)} for cid, metin in istekler]}
    boyut = len(json.dumps(govde, ensure_ascii=False).encode('utf-8'))
    if len(istekler) > 100000 or boyut > 250 * 1024 * 1024:
        raise SystemExit('Toplu iş sınırı aşıldı (100.000 istek / 256 MB); --sinir ile böl.')
    x = api.cagir('POST', '/v1/messages/batches', govde)
    print(f"  Toplu iş gönderildi: {x['id']} ({len(istekler)} istek, {boyut / 1e6:.1f} MB)")
    return x['id']


def bekle_bitir(api, is_id, bitis, aralik):
    while True:
        x = api.cagir('GET', f'/v1/messages/batches/{is_id}')
        sayac = x.get('request_counts', {})
        if x.get('processing_status') == 'ended':
            print(f'  Toplu iş bitti: {json.dumps(sayac)}')
            return x
        kalan = bitis - time.time()
        print(f"  {datetime.datetime.now():%H:%M} işleniyor: {json.dumps(sayac)}")
        if kalan <= 0:
            return None
        time.sleep(min(aralik, max(5, kalan)))


def sonuclari_isle(api, oturum, paketler, veriler, reddedilen, x):
    """Sonuç dosyasını okur, doğrular; düzeltme gerekenleri [(custom_id, metin)] olarak döndürür."""
    url = x.get('results_url') or f"/v1/messages/batches/{x['id']}/results"
    ham = api.cagir('GET', url, ham=True)
    tekrar = []
    for satir in ham.splitlines():
        if not satir.strip():
            continue
        r = json.loads(satir)
        cid = r.get('custom_id', '')
        if '-' not in cid:
            continue
        kod, h = cid.split('-', 1)
        if kod not in paketler:
            continue
        sonuc = r.get('result') or {}
        tur = sonuc.get('type')
        if tur == 'succeeded':
            m = sonuc.get('message') or {}
            oturum.kullanim(m.get('usage'), True)
            notu = kaydet_sonuc(oturum, paketler, veriler, reddedilen, kod, h, mesaj_metni(m),
                                m.get('stop_reason') == 'max_tokens')
        else:
            hata = json.dumps(sonuc.get('error') or tur, ensure_ascii=False)[:300]
            if tur == 'errored' and len(oturum.notlar) < 5:
                oturum.notlar.append(f'API hatası ({cid}): {hata}')
            notu = kaydet_sonuc(oturum, paketler, veriler, reddedilen, kod, h, '', False, hata=hata)
        if notu is not None:
            q = next(z for z in paketler[kod]['q'] if z['h'] == h)
            tekrar.append((cid, istek_metni(paketler[kod]['meta'], q, notu or None)))
    return tekrar


def verileri_yaz(veriler, model):
    for kod, v in veriler.items():
        v['bilgi'] = {'model': model, 'istem': ISTEM_SURUM, 'tarih': datetime.date.today().isoformat(),
                      'sayi': len(v['a'])}
        basit_yaz(kod, v)


def rapor_yaz(oturum, paketler, veriler, reddedilen, durum):
    sat = [f'# Baştan anlatım üretimi — {datetime.datetime.now():%Y-%m-%d %H:%M}', '',
           f'Model: `{oturum.model}` · istem sürümü `{ISTEM_SURUM}` · durum: **{durum}**', '',
           '| Ders | Soru | Anlatım var | Bu çalıştırmada eklenen | Düzeltme istenen | Geçmeyen |',
           '|---|---:|---:|---:|---:|---:|']
    for kod, p in paketler.items():
        hs = {q['h'] for q in p['q']}
        var = sum(1 for h in veriler[kod]['a'] if h in hs)
        sat.append(f"| {p['meta']['ad']} | {len(hs)} | {var} | {oturum.kabul.get(kod, 0)} | "
                   f"{oturum.duzeltme.get(kod, 0)} | {oturum.kalici.get(kod, 0)} |")
    n = sum(oturum.kabul.values())
    sat += ['', f'Token: giriş {oturum.giris:,} · çıkış {oturum.cikis:,} · bu çalıştırmanın maliyeti ≈ **{usd(oturum.ucret)}**']
    eksik = sum(1 for kod, p in paketler.items() for q in p['q'] if q['h'] not in veriler[kod]['a'])
    if n and eksik:
        tahmin = oturum.ucret / max(1, n) * eksik * 1.05
        sat.append(f'Kalan {eksik} anlatım için bu ortalamayla tahmini maliyet ≈ **{usd(tahmin)}**')
    kalici = [k for k, v in reddedilen.items() if v.get('n', 0) >= DENEME_HAKKI]
    if kalici:
        sat.append(f'İki denemede de doğrulamadan geçmeyen {len(kalici)} soru var; uygulama bunlarda hap bilgileri '
                   f'gösterir (liste: tools/ai/reddedilen.json, yeniden denemek için --zorla).')
        sayac = {}
        for k in kalici:
            for nd in reddedilen[k].get('neden', []):
                sayac[nd] = sayac.get(nd, 0) + 1
        sat.append('Ret nedenleri: ' + ', '.join(f'{k} {v}' for k, v in sorted(sayac.items(), key=lambda x: -x[1])))
    ornek_ret = [(k, v) for k, v in reddedilen.items() if v.get('n', 0) >= DENEME_HAKKI][:5]
    if ornek_ret:
        sat += ['', 'Geçmeyenlerden örnekler:']
        sat += [f"- `{k}`: {' / '.join(v.get('ayrinti', []))}" for k, v in ornek_ret]
    for nt in oturum.notlar:
        sat.append(f'- {nt}')
    if oturum.ornek:
        sat += ['', '## Örnekler', '']
        for kod, q, (govde, kural) in oturum.ornek:
            sat += [f"### {paketler[kod]['meta']['ad']} · {q['konu']} (Test {q['d']}, soru {q['n']})", '',
                    '> ' + q['s'].replace('\n', '\n> '), '',
                    f"**Doğru cevap:** {q['o'][q['a']]}", '', govde.replace('\n\n', '\n\n'), '',
                    f'**Akılda tut:** {kural}', '']
    metin = '\n'.join(sat) + '\n'
    RAPOR.write_text(metin, encoding='utf-8')
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write(metin)
    print('\n' + metin)


def anahtar_al():
    k = os.environ.get('ANTHROPIC_API_KEY', '').strip()
    if not k:
        sys.exit('ANTHROPIC_API_KEY tanımlı değil. GitHub: Settings → Secrets and variables → Actions → '
                 'New repository secret (ad: ANTHROPIC_API_KEY).')
    return k


def cmd_calistir(a):
    api = Api(anahtar_al())
    bitis = time.time() + a.bekle
    reddedilen = json_oku(REDDEDILEN, {})
    bek = json_oku(BEKLEYEN, None)
    if bek:
        kodlar = sorted({cid.split('-', 1)[0] for cid in bek['istekler']}, key=SIRA.index)
        model, ayar, tur = bek['model'], bek['ayar'], bek['tur']
        api.surum, api.yetki = bek.get('surum', SURUM), bek.get('yetki', 'bearer')
        print(f"Bekleyen toplu iş bulundu: {bek['id']} (tur {tur}, {len(bek['istekler'])} istek). Ondan devam ediliyor.")
    else:
        kodlar = ders_listesi(a.dersler)
        model = a.model
        ayar = ayar_varsayilan(model, a.effort)
        tur = 1
    paketler = dersler_oku(kodlar)
    veriler = {k: basit_oku(k) for k in kodlar}
    oturum = Oturum(model)

    if not bek:
        sec = secim(paketler, a.sinir, reddedilen, a.zorla)
        if not sec:
            print('Eksik anlatım yok.')
            rapor_yaz(oturum, paketler, veriler, reddedilen, 'eksik yok')
            return
        print(f'{len(sec)} soru için anlatım istenecek (model {model}).')
        if a.zorla:
            for kod, q in sec:
                reddedilen.pop(f"{kod}-{q['h']}", None)
        istekler = [(f"{kod}-{q['h']}", istek_metni(paketler[kod]['meta'], q)) for kod, q in sec]
        cid, metin = istekler.pop(0)
        print('Ön deneme (tek istek)…')
        m, ayar = on_deneme(api, model, ayar, metin)
        oturum.kullanim(m.get('usage'), False)
        kod, h = cid.split('-', 1)
        notu = kaydet_sonuc(oturum, paketler, veriler, reddedilen, kod, h, mesaj_metni(m), m.get('stop_reason') == 'max_tokens')
        print(f"  ön deneme {'kabul edildi' if h in veriler[kod]['a'] else 'reddedildi: ' + ', '.join(reddedilen[cid]['neden'])}"
              f" · ayar {json.dumps(ayar, ensure_ascii=False)} · API sürümü {api.surum}")
        if notu is not None:
            q = next(z for z in paketler[kod]['q'] if z['h'] == h)
            istekler.append((cid, istek_metni(paketler[kod]['meta'], q, notu or None)))
        verileri_yaz(veriler, model)
        json_yaz(REDDEDILEN, reddedilen)
        if not istekler:
            rapor_yaz(oturum, paketler, veriler, reddedilen, 'tamamlandı')
            return
        bek = {'id': toplu_gonder(api, model, ayar, istekler), 'model': model, 'ayar': ayar, 'tur': 1,
               'surum': api.surum, 'yetki': api.yetki, 'gonderim': datetime.datetime.now().isoformat(timespec='seconds'),
               'istekler': {cid: 1 for cid, _ in istekler}}
        json_yaz(BEKLEYEN, bek)

    while bek:
        x = bekle_bitir(api, bek['id'], bitis, a.aralik)
        if x is None:
            json_yaz(BEKLEYEN, bek)
            rapor_yaz(oturum, paketler, veriler, reddedilen,
                      f"toplu iş {bek['id']} sürüyor; aynı komutu yeniden çalıştırınca kaldığı yerden devam eder")
            return
        tekrar = sonuclari_isle(api, oturum, paketler, veriler, reddedilen, x)
        verileri_yaz(veriler, model)
        json_yaz(REDDEDILEN, reddedilen)
        if tekrar and bek['tur'] < DENEME_HAKKI:
            print(f'{len(tekrar)} anlatım doğrulamadan geçmedi; düzeltme notuyla yeniden isteniyor.')
            bek = dict(bek, id=toplu_gonder(api, model, ayar, tekrar), tur=bek['tur'] + 1,
                       gonderim=datetime.datetime.now().isoformat(timespec='seconds'),
                       istekler={cid: bek['tur'] + 1 for cid, _ in tekrar})
            json_yaz(BEKLEYEN, bek)
            continue
        bek = None
        if BEKLEYEN.exists():
            BEKLEYEN.unlink()
    rapor_yaz(oturum, paketler, veriler, reddedilen, 'tamamlandı')


def cmd_durum(a):
    bek = json_oku(BEKLEYEN, None)
    if not bek:
        print('Bekleyen toplu iş yok.')
        return
    api = Api(anahtar_al(), bek.get('surum', SURUM), bek.get('yetki', 'bearer'))
    x = api.cagir('GET', f"/v1/messages/batches/{bek['id']}")
    print(json.dumps({k: x.get(k) for k in ('id', 'processing_status', 'request_counts', 'created_at', 'expires_at')},
                     ensure_ascii=False, indent=1))


def cmd_iptal(a):
    bek = json_oku(BEKLEYEN, None)
    if not bek:
        print('Bekleyen toplu iş yok.')
        return
    api = Api(anahtar_al(), bek.get('surum', SURUM), bek.get('yetki', 'bearer'))
    api.cagir('POST', f"/v1/messages/batches/{bek['id']}/cancel", {})
    BEKLEYEN.unlink()
    print(f"{bek['id']} iptal edildi; tamamlanmış istekler için ücret alınır, sonuçları kaydedilmedi.")


def cmd_kontrol(a):
    kodlar = ders_listesi(a.dersler)
    paketler = dersler_oku(kodlar)
    reddedilen = json_oku(REDDEDILEN, {})
    for kod in kodlar:
        v = basit_oku(kod)
        qs = {q['h']: q for q in paketler[kod]['q']}
        guncel = [h for h in v['a'] if h in qs]
        eski = len(v['a']) - len(guncel)
        bozuk = [h for h in guncel if dogrula(paketler[kod]['meta'], qs[h], v['a'][h][0] + '\n\nAKILDA TUT: ' + v['a'][h][1])[0] is None]
        kalici = sum(1 for k, r in reddedilen.items() if k.startswith(kod + '-') and r.get('n', 0) >= DENEME_HAKKI)
        print(f'{kod:9} soru {len(qs)} · anlatım {len(guncel)} · eksik {len(qs) - len(guncel)} · eskimiş {eski} · '
              f'yeniden doğrulamada kalan {len(bozuk)} · kalıcı ret {kalici}')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    alt = ap.add_subparsers(dest='komut', required=True)
    for ad in ('tahmin', 'calistir', 'durum', 'iptal', 'kontrol'):
        p = alt.add_parser(ad)
        p.add_argument('--dersler', default='', help='virgülle: vergi,denetim (boş = hepsi)')
        p.add_argument('--sinir', type=int, default=20, help='en çok kaç yeni soru (0 = hepsi); varsayılan 20 (pilot)')
        p.add_argument('--model', default='claude-sonnet-5-5', choices=sorted(FIYAT))
        p.add_argument('--effort', default='medium', choices=['low', 'medium', 'high'])
        p.add_argument('--bekle', type=int, default=7200, help='toplu işin bitmesini en çok kaç saniye bekle')
        p.add_argument('--aralik', type=int, default=60, help='durum sorgulama aralığı (sn)')
        p.add_argument('--zorla', action='store_true', help='iki kez reddedilenleri de yeniden iste')
    a = ap.parse_args()
    try:
        {'tahmin': cmd_tahmin, 'calistir': cmd_calistir, 'durum': cmd_durum, 'iptal': cmd_iptal,
         'kontrol': cmd_kontrol}[a.komut](a)
    except ApiHata as e:
        g = e.govde.lower()
        ipucu = ('API anahtarı geçersiz ya da silinmiş: Console → API keys bölümünden yeni anahtar oluşturup '
                 'ANTHROPIC_API_KEY sırrını güncelle.' if e.kod in (401, 403) else
                 'Hesapta kredi yok: Console → Billing bölümünden kredi yükle.' if 'credit' in g or 'billing' in g else
                 'Model adı bulunamadı; --model seçeneğini kontrol et.' if e.kod == 404 and 'model' in g else '')
        sys.exit(f'API hatası: {e}' + (f'\n{ipucu}' if ipucu else ''))


if __name__ == '__main__':
    main()
