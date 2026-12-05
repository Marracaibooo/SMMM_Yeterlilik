"""Maliyet Muhasebesi — hesaplama ve 7/A kayıt şablonları (2026/1–2026/2 test sorularının tarzında)."""
from motor import bas_buyuk
from muhasebe import K, S, tl, sayi, yuzde, hs
from fm_sablon import r, sir, AY

KDVT = '(KDV oranı %20)'


def oran(x):
    return yuzde(x)


def tlp(x):
    """Birim maliyetler için: kuruştan küçük basamak varsa en çok 4 ondalıkla (26,625 TL), ki sonraki çarpım tutsun."""
    if abs(x * 100 - round(x * 100)) < 1e-6:
        return sayi(x) + ' TL'
    t = f'{x:,.4f}'.rstrip('0')
    return t.replace(',', '#').replace('.', ',').replace('#', '.') + ' TL'


def _celler(dogru, xs):
    return [x for x in dict.fromkeys(round(v, 2) for v in xs) if x > 0 and abs(x - dogru) > 0.005]


# ============================================================== TEMEL KAVRAMLAR
def ilk_donusum(rng):
    a = r(rng, 60_000, 400_000, 250)
    b = r(rng, 20_000, 150_000, 500)
    c = r(rng, 20_000, 160_000, 500)
    ilk, don, top = a + b, b + c, a + b + c
    m = f'{sir(rng)}\'nin dönem içindeki üretim giderleri: direkt ilk madde ve malzeme {tl(a)}, direkt işçilik {tl(b)}, genel üretim giderleri {tl(c)}.'
    e = f'İlk (asal) maliyet = DİMM + Dİ = {tl(a)} + {tl(b)} = {tl(ilk)}. Dönüştürme (şekillendirme) maliyeti = Dİ + GÜG = {tl(b)} + {tl(c)} = {tl(don)}.'
    return S('ilk_donusum', 'Maliyet kavramları', m, acik=e, ref='Maliyet muhasebesi — maliyet unsurları', c='2026/1',
             secim=[('İlk maliyet ve dönüştürme maliyeti sırasıyla kaç TL\'dir?', f'{tl(ilk)} ve {tl(don)}',
                     [f'{tl(a + c)} ve {tl(b + c)}', f'{tl(ilk)} ve {tl(a + c)}', f'{tl(top)} ve {tl(don)}', f'{tl(don)} ve {tl(ilk)}', f'{tl(ilk)} ve {tl(top)}'], e)],
             hesap=[('Dönüştürme (şekillendirme) maliyeti kaç TL\'dir?', don, [ilk, a + c, top, c, b], e),
                    ('İlk (asal) maliyet kaç TL\'dir?', ilk, [don, a + c, top, a], e)], imza=(a, b, c), aile='kavram')


# ============================================================== MALİYET UNSURLARI
def birim_gug(rng):
    n = rng.choice([4_000, 5_000, 8_000, 10_000, 20_000])
    kal = [('endirekt malzeme (sarf malzemesi)', rng.choice([2, 3, 4, 5])), ('endirekt işçilik', rng.choice([3, 4, 5, 6])),
           ('fabrika enerji gideri', rng.choice([4, 6, 8, 10])), ('fabrika binası amortismanı', rng.choice([3, 5, 7, 15])),
           ('fabrika bakım-onarım gideri', rng.choice([1, 2, 3]))]
    sec = rng.sample(kal, 4)
    dis = [('direkt ilk madde ve malzeme', rng.choice([20, 25, 30])), ('direkt işçilik', rng.choice([8, 10, 12])),
           ('satış personeli ücretleri', rng.choice([2, 3, 4])), ('genel müdürlük binası kirası', rng.choice([2, 3, 5]))]
    dsec = rng.sample(dis, 2)
    tum = sec + dsec
    rng.shuffle(tum)
    liste = ', '.join(f'{ad} {tl(b * n)}' for ad, b in tum)
    gug = sum(b for _, b in sec)
    m = f'{sir(rng)} dönem içinde {sayi(n)} birim mamul üretmiştir. Dönemin giderleri: {liste}.'
    e = f'GÜG = ' + ' + '.join(tl(b * n) for _, b in sec) + f' = {tl(gug * n)}; birim GÜG = {tl(gug * n)} ÷ {sayi(n)} = {tlp(gug)}. ' \
        f'{bas_buyuk(dsec[0][0])} ve {dsec[1][0]} genel üretim gideri değildir.'
    cel = _celler(gug, [gug + dsec[0][1], gug + dsec[1][1], gug - sec[0][1], gug + dsec[0][1] + dsec[1][1], gug - sec[-1][1], gug * 2])
    return S('birim_gug', 'Genel üretim giderleri', m, acik=e, ref='Maliyet muhasebesi — GÜG', c='2026/2',
             hesap=[('Birim başına genel üretim gideri kaç TL\'dir?', gug, cel, e)], imza=tuple(tum), aile='gug')


def donusum_birim(rng):
    n = rng.choice([100, 200, 400, 500, 1_000])
    di = rng.choice([1_500, 2_000, 3_000, 4_000]) * n // 10 * 10
    sef = rng.choice([200, 300, 500]) * n
    amo = rng.choice([400, 500, 800]) * n
    ene = rng.choice([600, 1_000, 1_500]) * n
    imal = rng.choice([200, 300, 600]) * n
    dimm = rng.choice([1_000, 2_000, 2_500]) * n
    gm = rng.choice([300, 500, 1_000]) * n
    m = (f'{sir(rng)} dönem içinde {sayi(n)} adet mamul üretmiştir. Giderler: direkt ilk madde ve malzeme {tl(dimm)}, direkt işçilik {tl(di)}, '
         f'üretim bölümü şefinin ücreti {tl(sef)}, fabrika binası amortismanı {tl(amo)}, fabrika enerji gideri {tl(ene)}, işletme malzemesi {tl(imal)}, '
         f'genel müdürlük personelinin ücreti {tl(gm)}.')
    gug = sef + amo + ene + imal
    don = di + gug
    e = (f'Dönüştürme maliyeti = Dİ + GÜG = {tl(di)} + ({tl(sef)} + {tl(amo)} + {tl(ene)} + {tl(imal)}) = {tl(don)}; birim = {tl(don)} ÷ {sayi(n)} = {tlp(don / n)}. '
         f'Genel müdürlük personelinin ücreti dönem gideridir (genel yönetim gideri); DİMM ilk maliyete girer.')
    cel = _celler(don / n, [(don + gm) / n, (don + dimm) / n, gug / n, (dimm + di) / n, (don - imal) / n])
    return S('donusum_birim', 'Genel üretim giderleri', m, acik=e, ref='Maliyet muhasebesi — maliyet unsurları', c='2026/2',
             hesap=[('Birim dönüştürme (şekillendirme) maliyeti kaç TL\'dir?', don / n, cel, e)], imza=(n, di, sef, amo, ene, imal, dimm, gm), aile='gug')


def dimm_kullanim(rng):
    a = r(rng, 5_000, 200_000, 500)
    b = r(rng, 10_000, 600_000, 500)
    c = r(rng, 5_000, min(a + b - 1_000, 250_000), 500)
    k = a + b - c
    if rng.random() < 0.5:
        m = f'{sir(rng)}\'nin ilk madde ve malzeme stoku dönem başında {tl(a)}, dönem sonunda {tl(c)}\'dir. Dönem içinde {tl(b)} tutarında ilk madde ve malzeme satın alınmıştır.'
        e = f'Kullanılan DİMM = dönem başı stok + alışlar − dönem sonu stok = {tl(a)} + {tl(b)} − {tl(c)} = {tl(k)}.'
        return S('dimm_kullanim', 'Direkt ilk madde ve malzeme', m, acik=e, ref='Maliyet muhasebesi — DİMM', c='2026/1',
                 hesap=[('Dönemde üretimde kullanılan ilk madde ve malzeme kaç TL\'dir?', k, [a + b, b - c, b + c - a, k + c - a if c != a else k * 2, a + b + c], e)],
                 imza=(a, b, c), aile='dimm')
    di = r(rng, 20_000, 300_000, 5_000)
    gug = r(rng, 20_000, 300_000, 5_000)
    top = k + di + gug
    m = (f'{sir(rng)}\'nin dönem toplam üretim maliyeti (DİMM + Dİ + GÜG) {tl(top)}\'dir. Direkt işçilik {tl(di)}, genel üretim giderleri {tl(gug)}; '
         f'ilk madde ve malzeme stoku dönem başında {tl(a)}, dönem sonunda {tl(c)}\'dir.')
    e = f'Kullanılan DİMM = {tl(top)} − {tl(di)} − {tl(gug)} = {tl(k)}; alış = kullanılan + dönem sonu stok − dönem başı stok = {tl(k)} + {tl(c)} − {tl(a)} = {tl(b)}.'
    return S('dimm_alim', 'Direkt ilk madde ve malzeme', m, acik=e, ref='Maliyet muhasebesi — DİMM', c='2026/2',
             hesap=[('Dönemde satın alınan ilk madde ve malzeme kaç TL\'dir?', b, [k, k + a - c if a != c else k * 2, top - di, b + 2 * (c - a) if c != a else b * 2, k + c], e)],
             imza=(a, b, c, di, gug), aile='dimm')


def dimm_cikis(rng):
    for _ in range(60):
        q0 = rng.choice([200, 300, 400, 500])
        p0 = rng.choice([10, 20, 30, 40])
        a1 = rng.choice([200, 300, 500, 600])
        p1 = p0 + rng.choice([5, 10, 20])
        s1 = rng.randrange(100, q0 + a1, 100)
        a2 = rng.choice([200, 400, 500])
        p2 = p1 + rng.choice([5, 10])
        s2 = rng.randrange(100, q0 + a1 - s1 + a2 + 1, 100)
        yontem = rng.choice(['FIFO', 'hareketli', 'agirlikli'])
        if yontem == 'FIFO':
            lots = [[q0, p0], [a1, p1]]
            c = 0
            n = s1
            while n:
                al = min(n, lots[0][0]); c += al * lots[0][1]; lots[0][0] -= al; n -= al
                if lots[0][0] == 0:
                    lots.pop(0)
            lots.append([a2, p2])
            n = s2
            while n:
                al = min(n, lots[0][0]); c += al * lots[0][1]; lots[0][0] -= al; n -= al
                if lots[0][0] == 0:
                    lots.pop(0)
            ad = 'ilk giren ilk çıkar (FIFO)'
            ac = 'Çıkışlar önce en eski partiden karşılanır.'
            break
        if yontem == 'hareketli':
            o1 = (q0 * p0 + a1 * p1) / (q0 + a1)
            kal = q0 + a1 - s1
            o2 = (kal * o1 + a2 * p2) / (kal + a2)
            c = s1 * o1 + s2 * o2
            if abs(c - round(c)) < 1e-6 and abs(o1 * 100 - round(o1 * 100)) < 1e-6 and abs(o2 * 100 - round(o2 * 100)) < 1e-6:
                ad = 'hareketli ortalama'
                ac = f'Her girişten sonra yeni ortalama hesaplanır: 1. ortalama {sayi(o1)} TL, 2. ortalama {sayi(o2)} TL.'
                break
            continue
        ort = (q0 * p0 + a1 * p1 + a2 * p2) / (q0 + a1 + a2)
        c = (s1 + s2) * ort
        if abs(c - round(c)) < 1e-6 and abs(ort * 100 - round(ort * 100)) < 1e-6:
            ad = 'dönemsel ağırlıklı ortalama'
            ac = f'Dönem sonunda tüm girişlerin ağırlıklı ortalaması alınır: {sayi(ort)} TL/kg.'
            break
    else:
        return None
    m = (f'{sir(rng)}\'nin X ilk maddesine ait hareketler sırasıyla: dönem başı {sayi(q0)} kg × {tl(p0)}; alış {sayi(a1)} kg × {tl(p1)}; üretime çıkış {sayi(s1)} kg; '
         f'alış {sayi(a2)} kg × {tl(p2)}; üretime çıkış {sayi(s2)} kg. İşletme {ad} yöntemini kullanmaktadır.')
    e = f'{ac} Üretime verilen ilk maddenin maliyeti {tl(c)}.'
    top = q0 * p0 + a1 * p1 + a2 * p2
    cel = _celler(c, [(s1 + s2) * p1, s1 * p0 + s2 * p1, (s1 + s2) * p2, top - c, (s1 + s2) * (p0 + p1 + p2) / 3, s1 * p1 + s2 * p2, c + 1_000])
    return S('dimm_cikis', 'Direkt ilk madde ve malzeme', m, acik=e, ref='TMS 2; maliyet muhasebesi', c='2026/1' if yontem == 'hareketli' else '',
             hesap=[('Dönemde üretime verilen ilk maddenin maliyeti kaç TL\'dir?', c, cel, e)], imza=(q0, p0, a1, p1, s1, a2, p2, s2, yontem), aile='dimm_c')


def iscilik(rng):
    u = rng.choice([200, 240, 250, 300, 320, 400])
    T = rng.choice([1_200, 1_600, 1_800, 2_000, 2_400])
    f = rng.choice([100, 120, 150, 200, 240])
    b = rng.choice([40, 50, 60, 80, 100])
    zam = f * u * 0.5
    di = (T - b) * u
    gug = b * u + zam
    brut = T * u + zam
    m = (f'{sir(rng)}\'de üretim işçileri ay içinde toplam {sayi(T)} saat çalışmıştır. Bu sürenin {sayi(f)} saati fazla mesaidir (normal ücrete %50 zam uygulanır) ve '
         f'fazla mesai belirli bir siparişten değil genel iş yoğunluğundan kaynaklanmıştır. Makine arızası nedeniyle {sayi(b)} saat boş geçmiştir. Saat ücreti {tl(u)}\'dir '
         f'(işveren payları dikkate alınmayacaktır).')
    e = (f'Brüt ücret = {sayi(T)} × {tl(u)} + fazla mesai zammı {sayi(f)} × {tl(u)} × %50 = {tl(brut)}. Direkt işçilik = (çalışılan saat − boş geçen saat) × saat ücreti = '
         f'({sayi(T)} − {sayi(b)}) × {tl(u)} = {tl(di)}. Fazla mesai zammı ({tl(zam)}) ile boş geçen sürenin ücreti ({tl(b * u)}) genel üretim giderine yüklenir: {tl(gug)}.')
    return S('iscilik', 'Direkt işçilik', m, acik=e, ref='Maliyet muhasebesi — işçilik maliyetleri',
             hesap=[('Direkt işçilik maliyeti kaç TL\'dir?', di, [brut, T * u, di + zam, brut - zam, di - (f * u)], e),
                    ('Genel üretim giderlerine yüklenecek işçilik maliyeti kaç TL\'dir?', gug, [zam, b * u, f * u, gug + f * u, brut - di + f * u], e)],
             imza=(u, T, f, b), aile='iscilik')


# ============================================================== GİDER DAĞITIMI
def yukleme_orani(rng):
    for _ in range(50):
        q1 = rng.choice([200_000, 300_000, 400_000, 500_000, 800_000])
        o1 = rng.choice([12.5, 20, 25, 37.5, 42.5, 57.5, 60])
        q2 = rng.choice([100_000, 150_000, 200_000, 300_000])
        o2 = rng.choice([45, 80, 92.5, 110, 132.5, 150])
        g1, g2 = q1 * o1, q2 * o2
        if g1 == int(g1) and g2 == int(g2):
            break
    m = (f'{sir(rng)}\'nin iki esas üretim gider yerinde birincil ve ikincil dağıtımlardan sonra toplanan genel üretim giderleri: kesim bölümü {tl(g1)}, montaj bölümü {tl(g2)}. '
         f'Kesim bölümünde yükleme ölçüsü kullanılan ilk madde miktarıdır ({sayi(q1)} kg), montaj bölümünde direkt işçilik saatidir ({sayi(q2)} DİS).')
    e = f'Yükleme oranı = gider yerinin GÜG\'si ÷ dağıtım ölçüsü. Kesim: {tl(g1)} ÷ {sayi(q1)} kg = {sayi(o1)} TL/kg; montaj: {tl(g2)} ÷ {sayi(q2)} DİS = {sayi(o2)} TL/DİS.'
    dogru = f'{sayi(o1)} TL/kg ve {sayi(o2)} TL/DİS'
    cel = [f'{sayi(o2)} TL/kg ve {sayi(o1)} TL/DİS', f'{sayi(g1 / q2)} TL/kg ve {sayi(g2 / q1)} TL/DİS', f'{sayi((g1 + g2) / (q1 + q2))} TL/kg ve {sayi((g1 + g2) / (q1 + q2))} TL/DİS',
           f'{sayi(o1 * 2)} TL/kg ve {sayi(o2 / 2)} TL/DİS', f'{sayi(o1)} TL/kg ve {sayi(o2 * 1.25)} TL/DİS']
    x, y = rng.choice([200, 400, 500]), rng.choice([10, 20, 40])
    pay = x * o1 + y * o2
    e2 = e + f' Mamule yüklenen GÜG = {sayi(x)} kg × {sayi(o1)} + {sayi(y)} DİS × {sayi(o2)} = {tl(pay)}.'
    return S('yukleme_orani', 'Yükleme oranları', m, acik=e, ref='Maliyet muhasebesi — gider dağıtımı', c='2026/1',
             secim=[('Gider yerlerinin yükleme oranları (katsayıları) sırasıyla aşağıdakilerden hangisidir?', dogru, cel, e)],
             hesap=[(f'Bir mamul kesim bölümünde {sayi(x)} kg ilk madde, montaj bölümünde {sayi(y)} DİS kullanıyorsa bu mamule yüklenecek GÜG kaç TL\'dir?', pay,
                     [x * o2 + y * o1, x * o1, y * o2, pay * 2, x * (g1 + g2) / (q1 + q2)], e2)], imza=(q1, o1, q2, o2), aile='yukleme')


def _yuzdeler(rng, n):
    secenekler = {2: [(60, 40), (70, 30), (50, 50), (75, 25), (40, 60)], 3: [(20, 50, 30), (25, 50, 25), (10, 60, 30), (20, 40, 40), (30, 30, 40)]}
    return rng.choice(secenekler[n])


def ikincil_dogrudan(rng):
    y12, ye1, ye2 = _yuzdeler(rng, 3)
    b1 = r(rng, 40_000, 200_000, 10_000)
    b2 = r(rng, 30_000, 150_000, 10_000)
    u1, u2 = _yuzdeler(rng, 2)
    e1 = r(rng, 200_000, 800_000, 10_000)
    e2 = r(rng, 200_000, 800_000, 10_000)
    pay1 = b1 * ye1 / (ye1 + ye2)
    pay2 = b2 * u1 / 100
    E1 = e1 + pay1 + pay2
    if abs(E1 - round(E1)) > 1e-6:
        return None
    m = (f'{sir(rng)}\'nin birincil dağıtım sonrası gider yeri toplamları: bakım (yardımcı) {tl(b1)}, enerji (yardımcı) {tl(b2)}, üretim-1 (esas) {tl(e1)}, üretim-2 (esas) {tl(e2)}. '
         f'Bakım gider yeri hizmetlerinin %{y12}\'sini enerji, %{ye1}\'ini üretim-1, %{ye2}\'ini üretim-2 gider yerine; enerji gider yeri hizmetlerinin %{u1}\'ini üretim-1, '
         f'%{u2}\'sini üretim-2 gider yerine vermektedir. İkincil dağıtımda doğrudan dağıtım yöntemi uygulanacaktır.')
    e = (f'Doğrudan yöntemde yardımcı gider yerleri arasındaki hizmetler dikkate alınmaz; bakım gideri yalnızca esas gider yerlerine %{ye1}/%{ye1 + ye2} ve %{ye2}/%{ye1 + ye2} '
         f'oranında dağıtılır. Üretim-1 = {tl(e1)} + {tl(b1)} × {ye1}/{ye1 + ye2} + {tl(b2)} × %{u1} = {tl(E1)}.')
    yanlis1 = e1 + b1 * ye1 / 100 + b2 * u1 / 100
    return S('ikincil_dogrudan', 'İkincil dağıtım', m, acik=e, ref='Maliyet muhasebesi — gider dağıtımı',
             hesap=[('İkincil dağıtım sonrasında üretim-1 gider yerinin toplam gideri kaç TL\'dir?', E1,
                     _celler(E1, [yanlis1, e1 + b1 / 2 + b2 / 2, e1 + pay1, e1 + pay2, E1 + b2 * u2 / 100, e1 + b1 + b2]), e)],
             imza=(y12, ye1, b1, b2, u1, e1, e2), aile='ikincil')


def ikincil_kademeli(rng):
    y12, ye1, ye2 = _yuzdeler(rng, 3)
    b1 = r(rng, 40_000, 200_000, 10_000)
    b2 = r(rng, 30_000, 150_000, 10_000)
    u1, u2 = _yuzdeler(rng, 2)
    e1 = r(rng, 200_000, 800_000, 10_000)
    e2 = r(rng, 200_000, 800_000, 10_000)
    Y2 = b2 + b1 * y12 / 100
    E1 = e1 + b1 * ye1 / 100 + Y2 * u1 / 100
    if abs(E1 - round(E1)) > 1e-6 or abs(Y2 - round(Y2)) > 1e-6:
        return None
    m = (f'{sir(rng)}\'nin birincil dağıtım sonrası gider yeri toplamları: bakım (yardımcı) {tl(b1)}, enerji (yardımcı) {tl(b2)}, üretim-1 (esas) {tl(e1)}, üretim-2 (esas) {tl(e2)}. '
         f'Bakım gider yeri hizmetlerinin %{y12}\'sini enerji, %{ye1}\'ini üretim-1, %{ye2}\'ini üretim-2 gider yerine; enerji gider yeri hizmetlerinin %{u1}\'ini üretim-1, '
         f'%{u2}\'sini üretim-2 gider yerine vermektedir. İkincil dağıtımda kademeli (basamaklı) dağıtım yöntemi uygulanacak, önce bakım gider yeri dağıtılacaktır.')
    e = (f'Önce bakım dağıtılır: enerjiye {tl(b1 * y12 / 100)}, üretim-1\'e {tl(b1 * ye1 / 100)}. Enerjinin dağıtılacak toplamı = {tl(b2)} + {tl(b1 * y12 / 100)} = {tl(Y2)}; '
         f'üretim-1\'e %{u1} = {tl(Y2 * u1 / 100)}. Üretim-1 toplamı = {tl(e1)} + {tl(b1 * ye1 / 100)} + {tl(Y2 * u1 / 100)} = {tl(E1)}.')
    return S('ikincil_kademeli', 'İkincil dağıtım', m, acik=e, ref='Maliyet muhasebesi — gider dağıtımı',
             hesap=[('Kademeli dağıtım sonucunda üretim-1 gider yerinin toplam gideri kaç TL\'dir?', E1,
                     _celler(E1, [e1 + b1 * ye1 / 100 + b2 * u1 / 100, e1 + b1 * ye1 / (ye1 + ye2) + b2 * u1 / 100, E1 + b1 * y12 / 100 * u2 / 100, e1 + b1 * ye1 / 100, e1 + Y2 * u1 / 100]), e),
                    ('Enerji gider yerinin esas gider yerlerine dağıtacağı toplam tutar kaç TL\'dir?', Y2, [b2, b1 * y12 / 100, b1 + b2, Y2 + b1 * ye1 / 100, b2 * u1 / 100], e)],
             imza=(y12, ye1, b1, b2, u1, e1, e2), aile='ikincil')


def ikincil_karsilikli(rng):
    for _ in range(80):
        p = rng.choice([0.1, 0.2, 0.25])
        q = rng.choice([0.1, 0.2, 0.25])
        Y1 = r(rng, 50_000, 300_000, 10_000)
        Y2 = r(rng, 40_000, 250_000, 10_000)
        b1 = Y1 - q * Y2
        b2 = Y2 - p * Y1
        if b1 > 0 and b2 > 0 and abs(b1 - round(b1)) < 1e-6 and abs(b2 - round(b2)) < 1e-6:
            break
    else:
        return None
    m = (f'{sir(rng)}\'de iki yardımcı gider yeri (A ve B) birbirine karşılıklı hizmet vermektedir. Birincil dağıtım sonrası A\'nın gideri {tl(b1)}, B\'nin gideri {tl(b2)}\'dir. '
         f'A hizmetlerinin %{round(p * 100)}\'ini B\'ye, B hizmetlerinin %{round(q * 100)}\'ini A\'ya vermektedir; kalan hizmetler esas üretim gider yerlerine gitmektedir. '
         f'İkincil dağıtımda karşılıklı (cebirsel) dağıtım yöntemi uygulanacaktır.')
    e = (f'A = {tl(b1)} + %{round(q * 100)} × B; B = {tl(b2)} + %{round(p * 100)} × A. Denklemler çözülünce A = {tl(Y1)}, B = {tl(Y2)} bulunur. '
         f'Bu tutarlar, karşılıklı hizmetler dahil dağıtılacak toplam giderlerdir.')
    return S('ikincil_karsilikli', 'İkincil dağıtım', m, acik=e, ref='Maliyet muhasebesi — gider dağıtımı',
             hesap=[('Karşılıklı dağıtım yöntemine göre A gider yerinin dağıtılacak toplam gideri kaç TL\'dir?', Y1, [b1, b1 + q * b2, Y1 + Y2 * q, b1 + b2, Y2], e),
                    ('Karşılıklı dağıtım yöntemine göre B gider yerinin dağıtılacak toplam gideri kaç TL\'dir?', Y2, [b2, b2 + p * b1, Y2 + Y1 * p, b1 + b2, Y1], e)],
             imza=(p, q, Y1, Y2), aile='ikincil')


def abc(rng):
    faal = [('Makine ayarlama', 'ayarlama sayısı', rng.choice([500, 750, 900, 1_200]), rng.choice([2_000, 4_000, 5_000])),
            ('Kalite kontrol', 'kontrol saati', rng.choice([300, 400, 600]), rng.choice([5_000, 8_000, 10_000])),
            ('İş emri hazırlama', 'iş emri sayısı', rng.choice([2_500, 5_000, 8_250]), rng.choice([200, 400, 600])),
            ('Malzeme elleçleme', 'taşıma sayısı', rng.choice([1_200, 2_000, 5_200]), rng.choice([500, 750, 1_000]))]
    sec = rng.sample(faal, 3)
    havuz = [(ad, et, o * n, n, o) for ad, et, o, n in sec]
    kul = [rng.choice([2, 5, 10, 20, 40]) for _ in sec]
    pay = sum(k * o for k, (_, _, _, _, o) in zip(kul, havuz))
    m = (f'{sir(rng)} faaliyet tabanlı maliyetleme uygulamaktadır. Faaliyet maliyet havuzları ve maliyet etkenleri: ' +
         '; '.join(f'{ad} {tl(h)} ({sayi(n)} {et})' for ad, et, h, n, _ in havuz) + '.')
    e = 'Faaliyet maliyet oranı = havuz tutarı ÷ maliyet etkeni miktarı: ' + '; '.join(f'{ad} {tl(h)} ÷ {sayi(n)} = {tl(o)}' for ad, et, h, n, o in havuz) + '.'
    dogru = ' / '.join(tl(o) for *_, o in havuz)
    cel = [' / '.join(tl(o * f) for (*_, o), f in zip(havuz, fs)) for fs in [(2, 1, 1), (1, 0.5, 1), (1, 1, 2), (0.5, 1, 0.5), (1.5, 1, 1)]]
    urun = ', '.join(f'{k} {et}' for k, (ad, et, *_) in zip(kul, havuz))
    e2 = e + f' Ürüne yüklenen = ' + ' + '.join(f'{k} × {tl(o)}' for k, (*_, o) in zip(kul, havuz)) + f' = {tl(pay)}.'
    return S('abc', 'Faaliyet tabanlı maliyetleme', m, acik=e, ref='Maliyet muhasebesi — faaliyet tabanlı maliyetleme', c='2026/1',
             secim=[('Faaliyetlerin maliyet yükleme oranları sırasıyla aşağıdakilerden hangisidir?', dogru, cel, e)],
             hesap=[(f'Bir ürün partisi {urun} kullanıyorsa bu partiye yüklenecek faaliyet maliyeti kaç TL\'dir?', pay,
                     [pay * 2, sum(kul) * sum(o for *_, o in havuz) / 3, pay - kul[0] * havuz[0][4], pay + kul[-1] * havuz[-1][4], sum(h for _, _, h, _, _ in havuz) / 100], e2)],
             imza=tuple((ad, n, o) for ad, et, h, n, o in havuz) + tuple(kul), aile='abc')


# ============================================================== MALİYET SİSTEMLERİ
def siparis(rng):
    for _ in range(50):
        da, db = r(rng, 50_000, 400_000, 10_000), r(rng, 50_000, 400_000, 10_000)
        ia, ib = r(rng, 20_000, 400_000, 10_000), r(rng, 20_000, 400_000, 10_000)
        olc = rng.choice(['dimm', 'di'])
        baz_a, baz_b = (da, db) if olc == 'dimm' else (ia, ib)
        oran_ = rng.choice([0.5, 0.8, 1, 1.25, 1.5, 2, 2.5])
        G = (baz_a + baz_b) * oran_
        ga = baz_a * oran_
        if G == int(G) and ga == int(ga):
            break
    hed = rng.choice(['A', 'B'])
    dimm, di, baz = (da, ia, baz_a) if hed == 'A' else (db, ib, baz_b)
    gpay = baz * oran_
    top = dimm + di + gpay
    ad = 'direkt ilk madde ve malzeme' if olc == 'dimm' else 'direkt işçilik'
    m = (f'Sipariş maliyet sistemini uygulayan {sir(rng)}, dönemde A ve B siparişleri üzerinde çalışmıştır. A siparişi: DİMM {tl(da)}, Dİ {tl(ia)}; B siparişi: DİMM {tl(db)}, '
         f'Dİ {tl(ib)}. Dönemin genel üretim giderleri {tl(G)} olup siparişlere {ad} tutarına göre dağıtılmaktadır. Siparişlerin tamamı dönem içinde bitmiştir.')
    e = (f'GÜG dağıtım oranı = {tl(G)} ÷ ({tl(baz_a)} + {tl(baz_b)}) = {sayi(oran_)}. {hed} siparişinin GÜG payı = {tl(baz)} × {sayi(oran_)} = {tl(gpay)}; '
         f'toplam maliyet = {tl(dimm)} + {tl(di)} + {tl(gpay)} = {tl(top)}.')
    diger = ia + da if hed == 'A' else ib + db
    return S('siparis', 'Sipariş maliyeti', m, acik=e, ref='Maliyet muhasebesi — sipariş maliyet sistemi', c='2026/2',
             hesap=[(f'{hed} siparişinin toplam maliyeti kaç TL\'dir?', top, [dimm + di, dimm + di + G / 2, top + gpay, dimm + gpay, top - di + G - gpay if G != gpay else top * 2], e),
                    (f'{hed} siparişine dağıtılan genel üretim gideri kaç TL\'dir?', gpay, [G / 2, G - gpay, gpay * 2, (dimm + di) * oran_, G], e)],
             imza=(da, db, ia, ib, olc, oran_, hed), aile='siparis')


def siparis_onceden(rng):
    H = rng.choice([10_000, 20_000, 25_000, 40_000, 50_000])
    o = rng.choice([40, 50, 60, 75, 80, 120])
    E = H * o
    h = H + rng.choice([-1, 1]) * rng.choice([1_000, 2_000, 2_500, 4_000])
    F = E + rng.choice([-1, 1]) * r(rng, 10_000, 120_000, 5_000)
    Y = h * o
    fark = F - Y
    if fark == 0:
        return None
    m = (f'{sir(rng)} genel üretim giderlerini önceden belirlenmiş yükleme oranıyla siparişlere yüklemektedir. Dönem başında tahmini GÜG {tl(E)}, tahmini direkt işçilik saati '
         f'{sayi(H)} DİS olarak belirlenmiştir. Dönemde fiilen {sayi(h)} DİS çalışılmış ve fiilî GÜG {tl(F)} olarak gerçekleşmiştir.')
    yuk = 'eksik yükleme (olumsuz fark)' if fark > 0 else 'fazla yükleme (olumlu fark)'
    ters = 'fazla yükleme (olumlu fark)' if fark > 0 else 'eksik yükleme (olumsuz fark)'
    e = (f'Önceden belirlenmiş oran = {tl(E)} ÷ {sayi(H)} = {tl(o)}/DİS. Yüklenen GÜG = {sayi(h)} × {tl(o)} = {tl(Y)}. Fiilî GÜG {tl(F)} olduğundan '
         f'{tl(abs(fark))} {yuk} vardır.')
    dogru = f'{tl(abs(fark))} {yuk}'
    cel = [f'{tl(abs(fark))} {ters}', f'{tl(abs(F - E))} {yuk}' if F != E else f'{tl(abs(fark) * 2)} {yuk}', f'{tl(abs(E - Y))} {yuk}' if E != Y else f'{tl(abs(fark) / 2)} {yuk}',
           f'{tl(abs(F - E))} {ters}' if F != E else f'{tl(abs(fark) * 2)} {ters}', f'{tl(abs(fark) + abs(E - Y))} {yuk}']
    return S('siparis_onceden', 'Sipariş maliyeti', m, acik=e, ref='Maliyet muhasebesi — önceden belirlenmiş GÜG oranı',
             secim=[('Dönem sonunda genel üretim giderleri bakımından aşağıdakilerden hangisi doğrudur?', dogru, cel, e)],
             hesap=[('Siparişlere yüklenen genel üretim gideri kaç TL\'dir?', Y, [E, F, H * F / h, Y + abs(fark), h * F / H], e)],
             imza=(H, o, h, F), aile='siparis')


def _safha_ortalama(rng):
    for _ in range(80):
        q0 = rng.choice([1_000, 2_000, 4_000, 5_000])
        x0 = rng.choice([0.2, 0.4, 0.5, 0.6])
        s = rng.choice([8_000, 10_000, 12_000, 20_000])
        q1 = rng.choice([1_000, 2_000, 3_000, 4_000])
        x1 = rng.choice([0.25, 0.4, 0.5, 0.6, 0.75])
        t = q0 + s - q1
        uD = rng.choice([10, 12, 15, 20, 25])
        uK = rng.choice([6, 8, 9, 12, 15])
        eqD, eqK = t + q1, t + q1 * x1
        if eqK != int(eqK):
            continue
        TD, TK = eqD * uD, eqK * uK
        cD0 = round(q0 * uD * rng.choice([0.9, 1.0, 1.1]), -2)
        cK0 = round(q0 * x0 * uK * rng.choice([0.9, 1.0, 1.1]), -2)
        if cD0 >= TD or cK0 >= TK:
            continue
        return q0, x0, s, q1, x1, t, uD, uK, eqD, eqK, TD, TK, cD0, cK0
    return None


def safha_ortalama(rng):
    v = _safha_ortalama(rng)
    if not v:
        return None
    q0, x0, s, q1, x1, t, uD, uK, eqD, eqK, TD, TK, cD0, cK0 = v
    m = (f'Tek safhalı üretim yapan {sir(rng)}\'de dönem başında {sayi(q0)} birim yarı mamul vardır (DİMM tamam, dönüştürme %{round(x0 * 100)}; maliyeti: DİMM {tl(cD0)}, '
         f'dönüştürme {tl(cK0)}). Dönemde {sayi(s)} birim üretime başlanmış; DİMM {tl(TD - cD0)}, dönüştürme maliyeti {tl(TK - cK0)} harcanmıştır. Dönem sonunda {sayi(q1)} birim '
         f'yarı mamul kalmıştır (DİMM tamam, dönüştürme %{round(x1 * 100)}). İşletme ağırlıklı ortalama maliyet yöntemini kullanmaktadır.')
    tam = t * (uD + uK)
    ds = q1 * uD + q1 * x1 * uK
    e = (f'Tamamlanan = {sayi(q0)} + {sayi(s)} − {sayi(q1)} = {sayi(t)}. Eşdeğer: DİMM {sayi(t)} + {sayi(q1)} = {sayi(eqD)}; dönüştürme {sayi(t)} + {sayi(q1)} × %{round(x1 * 100)} = {sayi(eqK)}. '
         f'Birim maliyet: DİMM {tl(TD)} ÷ {sayi(eqD)} = {tl(uD)}, dönüştürme {tl(TK)} ÷ {sayi(eqK)} = {tl(uK)}. Tamamlanan mamul maliyeti = {sayi(t)} × {tl(uD + uK)} = {tl(tam)}; '
         f'dönem sonu yarı mamul = {sayi(q1)} × {tl(uD)} + {sayi(q1 * x1)} × {tl(uK)} = {tl(ds)}.')
    return S('safha_ortalama', 'Safha maliyeti', m, acik=e, ref='Maliyet muhasebesi — safha maliyet sistemi',
             hesap=[('Tamamlanan mamullerin maliyeti kaç TL\'dir?', tam, [TD + TK, tam + ds, (t - q0) * (uD + uK), t * uD + t * x1 * uK, tam - cD0 - cK0], e),
                    ('Dönem sonu yarı mamul stokunun maliyeti kaç TL\'dir?', ds, [q1 * (uD + uK), q1 * x1 * (uD + uK), ds + q1 * uK * (1 - x1) * 2, TD + TK - tam + cD0, q1 * uD], e),
                    ('Dönüştürme maliyetleri bakımından eşdeğer birim sayısı kaçtır?', eqK, [eqD, t, t + q1 * x1 - q0 * x0, t - q0 * x0, eqK + q1], e, 'birim')],
             imza=(q0, x0, s, q1, x1, uD, uK), aile='safha')


def safha_fifo_esdeger(rng):
    q0 = rng.choice([1_000, 2_000, 3_000, 4_000])
    d0, k0 = rng.choice([0.6, 0.7, 0.8]), rng.choice([0.25, 0.4, 0.5, 0.55])
    s = rng.choice([20_000, 30_000, 40_000, 50_000])
    q1 = rng.choice([2_000, 3_000, 4_000, 5_000])
    d1, k1 = rng.choice([0.2, 0.4, 0.5, 1.0]), rng.choice([0.2, 0.3, 0.4, 0.6])
    t = q0 + s - q1
    eD = q0 * (1 - d0) + (t - q0) + q1 * d1
    eK = q0 * (1 - k0) + (t - q0) + q1 * k1
    if eD != int(eD) or eK != int(eK):
        return None
    m = (f'Safha maliyet sistemini ve ilk giren ilk çıkar (FIFO) yöntemini uygulayan {sir(rng)}\'de dönem başında {sayi(q0)} birim yarı mamul vardır '
         f'(DİMM %{round(d0 * 100)}, dönüştürme %{round(k0 * 100)} tamamlanmış). Dönemde {sayi(s)} birim üretime başlanmış; dönem sonunda {sayi(q1)} birim yarı mamul kalmıştır '
         f'(DİMM %{round(d1 * 100)}, dönüştürme %{round(k1 * 100)} tamamlanmış).')
    e = (f'Tamamlanan = {sayi(q0)} + {sayi(s)} − {sayi(q1)} = {sayi(t)}; bunun {sayi(t - q0)} birimi dönem içinde başlayıp bitmiştir. FIFO eşdeğer: '
         f'DİMM = {sayi(q0)} × %{round((1 - d0) * 100)} + {sayi(t - q0)} + {sayi(q1)} × %{round(d1 * 100)} = {sayi(eD)}; '
         f'dönüştürme = {sayi(q0)} × %{round((1 - k0) * 100)} + {sayi(t - q0)} + {sayi(q1)} × %{round(k1 * 100)} = {sayi(eK)}.')
    oD, oK = t + q1 * d1, t + q1 * k1
    dogru = f'DİMM {sayi(eD)} birim, dönüştürme {sayi(eK)} birim'
    cel = [f'DİMM {sayi(oD)} birim, dönüştürme {sayi(oK)} birim', f'DİMM {sayi(eK)} birim, dönüştürme {sayi(eD)} birim',
           f'DİMM {sayi(q0 * d0 + t - q0 + q1 * d1)} birim, dönüştürme {sayi(q0 * k0 + t - q0 + q1 * k1)} birim', f'DİMM {sayi(t)} birim, dönüştürme {sayi(t)} birim',
           f'DİMM {sayi(eD)} birim, dönüştürme {sayi(oK)} birim']
    return S('safha_fifo_esdeger', 'Safha maliyeti', m, acik=e, ref='Maliyet muhasebesi — safha maliyet sistemi', c='2026/2',
             secim=[('FIFO yöntemine göre eşdeğer birim sayıları aşağıdakilerden hangisidir?', dogru, cel, e)], imza=(q0, d0, k0, s, q1, d1, k1), aile='safha')


def safha_akis(rng):
    q0 = rng.choice([5_000, 8_000, 10_000, 12_000])
    s = rng.choice([150_000, 200_000, 250_000])
    q1 = rng.choice([15_000, 20_000, 29_000, 30_000])
    f = rng.choice([1_000, 2_000, 2_500])
    t = q0 + s - q1 - f
    m = (f'{sir(rng)}\'de dönem başında {sayi(q0)} birim yarı mamul bulunmaktadır. Dönem içinde {sayi(s)} birim üretime başlanmış, dönem sonunda {sayi(q1)} birim yarı mamul '
         f'kalmış ve {sayi(f)} birim normal fire oluşmuştur. İşletme FIFO yöntemini kullanmaktadır.')
    e = (f'İşlem gören toplam birim = {sayi(q0)} + {sayi(s)} = {sayi(q0 + s)}. Tamamlanan = {sayi(q0 + s)} − {sayi(q1)} − {sayi(f)} = {sayi(t)}; '
         f'bunun {sayi(q0)} birimi dönem başı yarı mamullerden, {sayi(t - q0)} birimi dönem içinde başlayıp tamamlananlardır.')
    dogru = f'{sayi(q0)} birim dönem başı yarı mamulden, {sayi(t - q0)} birim dönem içinde başlanıp tamamlanan'
    cel = [f'{sayi(q0)} birim dönem başı yarı mamulden, {sayi(t)} birim dönem içinde başlanıp tamamlanan',
           f'{sayi(q0)} birim dönem başı yarı mamulden, {sayi(s - q1)} birim dönem içinde başlanıp tamamlanan',
           f'{sayi(q1)} birim dönem başı yarı mamulden, {sayi(t - q1)} birim dönem içinde başlanıp tamamlanan',
           f'{sayi(q0)} birim dönem başı yarı mamulden, {sayi(t - q0 + f)} birim dönem içinde başlanıp tamamlanan',
           f'{sayi(q0 + f)} birim dönem başı yarı mamulden, {sayi(t - q0 - f)} birim dönem içinde başlanıp tamamlanan']
    return S('safha_akis', 'Safha maliyeti', m, acik=e, ref='Maliyet muhasebesi — safha maliyet sistemi', c='2026/1',
             secim=[('Dönemde tamamlanan mamullerin dağılımı aşağıdakilerden hangisidir?', dogru, cel, e)],
             hesap=[('Dönemde tamamlanan mamul miktarı kaç birimdir?', t, [q0 + s - q1, s - q1, t - q0, t + f * 2, q0 + s], e, 'birim')],
             imza=(q0, s, q1, f), aile='safha')


def safha_tamamlanma(rng):
    for _ in range(60):
        q0 = rng.choice([2_000, 4_000, 5_000])
        s = rng.choice([8_000, 10_000, 12_000])
        q1 = rng.choice([1_000, 2_000, 3_000])
        k1 = rng.choice([0.2, 0.3, 0.4, 0.5])
        x = rng.choice([0.2, 0.25, 0.4, 0.5, 0.6, 0.75])
        u = rng.choice([20, 25, 40, 50])
        t = q0 + s - q1
        eK = q0 * (1 - x) + (t - q0) + q1 * k1
        if eK == int(eK):
            break
    else:
        return None
    G = eK * u
    m = (f'FIFO yöntemini uygulayan {sir(rng)}\'de dönem başında {sayi(q0)} birim yarı mamul vardır. Dönemde {sayi(s)} birim üretime başlanmış, {sayi(t)} birim tamamlanmış, '
         f'dönem sonunda {sayi(q1)} birim yarı mamul kalmıştır (GÜG bakımından %{round(k1 * 100)} tamamlanmış). Dönemin GÜG\'si {tl(G)}, GÜG bakımından eşdeğer birim maliyeti {tl(u)}\'dir.')
    e = (f'Eşdeğer birim = {tl(G)} ÷ {tl(u)} = {sayi(eK)}. FIFO: {sayi(q0)} × (1 − x) + {sayi(t - q0)} + {sayi(q1)} × %{round(k1 * 100)} = {sayi(eK)} → '
         f'{sayi(q0)} × (1 − x) = {sayi(eK - (t - q0) - q1 * k1)} → x = %{round(x * 100)}.')
    return S('safha_tamamlanma', 'Safha maliyeti', m, acik=e, ref='Maliyet muhasebesi — safha maliyet sistemi', c='2026/2',
             hesap=[('Dönem başı yarı mamullerin GÜG bakımından tamamlanma derecesi yüzde kaçtır?', x * 100, _celler(x * 100, [(1 - x) * 100, x * 100 + 10, x * 50, k1 * 100, 100 - k1 * 100]), e, '%')],
             imza=(q0, s, q1, k1, x, u), aile='safha')


def safha_fire(rng):
    for _ in range(40):
        s = rng.choice([10_000, 20_000, 25_000])
        n_f = rng.choice([200, 400, 500])
        a_f = rng.choice([100, 200, 300])
        u = rng.choice([30, 40, 45, 60])
        t = s - n_f - a_f
        break
    top = (t + a_f) * u
    m = (f'{sir(rng)}\'de dönem başı ve dönem sonu yarı mamul yoktur. Dönemde {sayi(s)} birim üretime başlanmış; safha sonundaki kontrolde {sayi(n_f)} birim normal, {sayi(a_f)} birim '
         f'normal dışı fire tespit edilmiş, kalan birimler tamamlanmıştır. Dönemin üretim maliyeti {tl(top)}\'dir.')
    e = (f'Normal fire eşdeğer birim hesabına katılmaz, maliyeti sağlam birimlere yüklenir; normal dışı fire eşdeğer birime katılır ve dönem gideri olarak ayrılır. '
         f'Eşdeğer = {sayi(t)} + {sayi(a_f)} = {sayi(t + a_f)}; birim maliyet = {tl(top)} ÷ {sayi(t + a_f)} = {tl(u)}. Normal dışı fire maliyeti = {sayi(a_f)} × {tl(u)} = {tl(a_f * u)}; '
         f'tamamlanan mamul maliyeti = {tl(t * u)}.')
    u2 = top / s
    return S('safha_fire', 'Üretim kayıpları', m, acik=e, ref='Maliyet muhasebesi — fireler',
             hesap=[('Normal dışı (anormal) fire maliyeti kaç TL\'dir?', a_f * u, [a_f * u2, (a_f + n_f) * u, n_f * u, a_f * top / t, a_f * u * 2], e),
                    ('Tamamlanan mamullerin maliyeti kaç TL\'dir?', t * u, [top, t * u2, (t + n_f) * u, top - n_f * u, t * u - a_f * u], e)],
             imza=(s, n_f, a_f, u), aile='fire')


# ============================================================== STANDART MALİYET
def _sapma(fark, olumsuz_pozitif=True):
    if fark == 0:
        return 'sapma yok'
    kotu = fark > 0 if olumsuz_pozitif else fark < 0
    return f'{tl(abs(fark))} {"olumsuz" if kotu else "olumlu"}'


def std_dimm(rng):
    n = rng.choice([1_000, 2_000, 2_500, 4_000])
    sm = rng.choice([2, 3, 4, 5])
    sf = rng.choice([20, 25, 40, 50])
    fm = n * sm + rng.choice([-1, 1]) * rng.choice([100, 200, 250, 400])
    ff = sf + rng.choice([-3, -2, 2, 3, 5])
    fiyat = (ff - sf) * fm
    miktar = (fm - n * sm) * sf
    m = (f'{sir(rng)}\'nin bir birim mamul için standart ilk madde kullanımı {sm} kg, standart fiyatı {tl(sf)}/kg\'dır. Dönemde {sayi(n)} birim üretilmiş, fiilen {sayi(fm)} kg ilk madde '
         f'kullanılmış ve kg başına {tl(ff)} ödenmiştir.')
    e = (f'Fiyat sapması = (fiilî fiyat − standart fiyat) × fiilî miktar = ({tl(ff)} − {tl(sf)}) × {sayi(fm)} = {_sapma(fiyat)}. Miktar sapması = (fiilî miktar − standart miktar) × standart fiyat '
         f'= ({sayi(fm)} − {sayi(n * sm)}) × {tl(sf)} = {_sapma(miktar)}.')
    dogru = f'Fiyat sapması {_sapma(fiyat)}, miktar sapması {_sapma(miktar)}'
    ters = lambda x: -x
    cel = [f'Fiyat sapması {_sapma(-fiyat)}, miktar sapması {_sapma(-miktar)}', f'Fiyat sapması {_sapma(fiyat)}, miktar sapması {_sapma(-miktar)}',
           f'Fiyat sapması {_sapma(-fiyat)}, miktar sapması {_sapma(miktar)}', f'Fiyat sapması {_sapma((ff - sf) * n * sm)}, miktar sapması {_sapma((fm - n * sm) * ff)}',
           f'Fiyat sapması {_sapma(miktar)}, miktar sapması {_sapma(fiyat)}']
    return S('std_dimm', 'Standart maliyet sapmaları', m, acik=e, ref='Maliyet muhasebesi — standart maliyet (TDHP 712-713)',
             secim=[('Direkt ilk madde ve malzeme sapmaları aşağıdakilerden hangisidir?', dogru, cel, e)],
             hesap=[('Toplam direkt ilk madde ve malzeme sapması (mutlak değer) kaç TL\'dir?', abs(fiyat + miktar), [abs(fiyat), abs(miktar), abs(fiyat) + abs(miktar) if fiyat * miktar < 0 else abs(fiyat - miktar), abs(ff * fm - sf * fm)], e)],
             imza=(n, sm, sf, fm, ff), aile='std')


def std_di(rng):
    fs = rng.choice([2_000, 2_400, 2_500, 3_000])
    ss = fs + rng.choice([-1, 1]) * rng.choice([100, 150, 200, 300])
    fu = rng.choice([180, 200, 220, 250])
    su = fu + rng.choice([-20, -10, 10, 20, 30])
    zaman = (fs - ss) * su
    ucret = (fu - su) * fs
    m = (f'{sir(rng)}\'de dönemin fiilî üretimi için standart direkt işçilik süresi {sayi(ss)} DİS, standart saat ücreti {tl(su)}\'dir. Fiilen {sayi(fs)} DİS çalışılmış ve saat başına '
         f'{tl(fu)} ödenmiştir.')
    e = (f'Zaman (süre) sapması = (fiilî süre − standart süre) × standart ücret = ({sayi(fs)} − {sayi(ss)}) × {tl(su)} = {_sapma(zaman)}. Ücret sapması = (fiilî ücret − standart ücret) × fiilî süre '
         f'= ({tl(fu)} − {tl(su)}) × {sayi(fs)} = {_sapma(ucret)}.')
    dogru = f'Zaman sapması {_sapma(zaman)}, ücret sapması {_sapma(ucret)}'
    cel = [f'Zaman sapması {_sapma(-zaman)}, ücret sapması {_sapma(-ucret)}', f'Zaman sapması {_sapma(zaman)}, ücret sapması {_sapma(-ucret)}',
           f'Zaman sapması {_sapma(-zaman)}, ücret sapması {_sapma(ucret)}', f'Zaman sapması {_sapma(ucret)}, ücret sapması {_sapma(zaman)}',
           f'Zaman sapması {_sapma((fs - ss) * fu)}, ücret sapması {_sapma((fu - su) * ss)}']
    return S('std_di', 'Standart maliyet sapmaları', m, acik=e, ref='Maliyet muhasebesi — standart maliyet (TDHP 722-723)', c='2026/2',
             secim=[('Direkt işçilik sapmaları aşağıdakilerden hangisidir?', dogru, cel, e)], imza=(fs, ss, fu, su), aile='std')


def std_gug_iki(rng):
    yd = r(rng, 300_000, 700_000, 1) + rng.choice([0, 368])
    ys = r(rng, 300_000, 700_000, 1) + rng.choice([0, 840])
    gd = yd + rng.choice([-1, 1]) * r(rng, 2_000, 40_000, 1)
    gs = ys + rng.choice([-1, 1]) * r(rng, 1_000, 30_000, 1)
    fd, fs = yd - gd, ys - gs
    top = fd + fs
    ifade = lambda x: f'{tl(abs(x))} {"fazla" if x > 0 else "eksik"}'
    m = (f'{sir(rng)}\'nin dönem içinde mamullere yüklediği genel üretim giderleri: değişken {tl(yd)}, sabit {tl(ys)}. Gerçekleşen genel üretim giderleri: değişken {tl(gd)}, sabit {tl(gs)}.')
    e = (f'Yüklenen − gerçekleşen: değişken {tl(yd)} − {tl(gd)} = {ifade(fd)} yükleme; sabit {tl(ys)} − {tl(gs)} = {ifade(fs)} yükleme; toplam {ifade(top)} yükleme. '
         f'Fazla yükleme olumlu, eksik yükleme olumsuz farktır.')
    dogru = f'Değişken GÜG {ifade(fd)}, sabit GÜG {ifade(fs)} yüklenmiştir; toplam fark {ifade(top)} yüklemedir.'
    cel = [f'Değişken GÜG {ifade(-fd)}, sabit GÜG {ifade(-fs)} yüklenmiştir; toplam fark {ifade(-top)} yüklemedir.',
           f'Değişken GÜG {ifade(fd)}, sabit GÜG {ifade(-fs)} yüklenmiştir; toplam fark {ifade(fd - fs)} yüklemedir.',
           f'Değişken GÜG {ifade(fs)}, sabit GÜG {ifade(fd)} yüklenmiştir; toplam fark {ifade(top)} yüklemedir.',
           f'Değişken GÜG {ifade(-fd)}, sabit GÜG {ifade(fs)} yüklenmiştir; toplam fark {ifade(fs - fd)} yüklemedir.',
           f'Değişken GÜG {ifade(fd)}, sabit GÜG {ifade(fs)} yüklenmiştir; toplam fark {ifade(-top)} yüklemedir.']
    return S('std_gug_iki', 'Standart maliyet sapmaları', m, acik=e, ref='Maliyet muhasebesi — GÜG farkları', c='2026/1',
             secim=[('Genel üretim giderleri farkları ile ilgili aşağıdakilerden hangisi doğrudur?', dogru, cel, e)], imza=(yd, ys, gd, gs), aile='std')


def std_gug_uc(rng):
    for _ in range(80):
        N = rng.choice([10_000, 12_000, 20_000, 25_000])
        vr = rng.choice([4, 5, 6, 8])
        fr = rng.choice([5, 6, 10, 12])
        sbt = N * fr
        n = rng.choice([4_000, 5_000, 8_000, 10_000])
        sh = rng.choice([2, 2.5])
        S_ = n * sh
        A = S_ + rng.choice([-1, 1]) * rng.choice([500, 1_000, 1_500])
        F = A * vr + sbt + rng.choice([-1, 1]) * r(rng, 2_000, 20_000, 500)
        if S_ == int(S_) and A > 0:
            break
    butce = F - (A * vr + sbt)
    verim = (A - S_) * (vr + fr)
    kap = (N - A) * fr
    m = (f'{sir(rng)}\'de standart değişken GÜG oranı {tl(vr)}/DİS, bütçelenen sabit GÜG {tl(sbt)}\'dir (normal kapasite {sayi(N)} DİS; sabit GÜG oranı {tl(fr)}/DİS). '
         f'Bir birim mamul için standart süre {sayi(sh)} DİS\'tir. Dönemde {sayi(n)} birim üretilmiş, fiilen {sayi(A)} DİS çalışılmış ve fiilî GÜG {tl(F)} olmuştur.')
    e = (f'Standart süre = {sayi(n)} × {sayi(sh)} = {sayi(S_)} DİS. Bütçe sapması = fiilî GÜG − (fiilî saat × değişken oran + bütçelenen sabit GÜG) = {tl(F)} − ({sayi(A)} × {tl(vr)} + {tl(sbt)}) = {_sapma(butce)}. '
         f'Verimlilik sapması = (fiilî saat − standart saat) × toplam oran = ({sayi(A)} − {sayi(S_)}) × {tl(vr + fr)} = {_sapma(verim)}. '
         f'Kapasite sapması = (normal kapasite − fiilî saat) × sabit oran = ({sayi(N)} − {sayi(A)}) × {tl(fr)} = {_sapma(kap)}.')
    sor = rng.choice(['butce', 'verim', 'kap'])
    ad = {'butce': 'bütçe (harcama)', 'verim': 'verimlilik', 'kap': 'kapasite'}[sor]
    deg = {'butce': butce, 'verim': verim, 'kap': kap}[sor]
    if deg == 0:
        return None
    digerleri = [x for x in (butce, verim, kap) if x != deg and x != 0]
    cel = [_sapma(-deg)] + [_sapma(x) for x in digerleri] + [_sapma(-x) for x in digerleri] + [_sapma(deg * 2), _sapma(deg + (fr if deg > 0 else -fr) * 100)]
    return S('std_gug_uc', 'Standart maliyet sapmaları', m, acik=e, ref='TDHP 732-734; standart maliyet',
             secim=[(f'Genel üretim giderleri {ad} sapması aşağıdakilerden hangisidir?', _sapma(deg), cel, e)], imza=(N, vr, fr, n, sh, A, F, sor), aile='std')


# ============================================================== 7/A VE MALİYET TABLOLARI
def uretim_maliyeti(rng):
    db = r(rng, 5_000, 80_000, 1_000)
    dimm = r(rng, 50_000, 500_000, 5_000)
    di = r(rng, 20_000, 300_000, 5_000)
    gug = r(rng, 20_000, 300_000, 5_000)
    ds = r(rng, 5_000, min(100_000, db + dimm + di + gug - 10_000), 1_000)
    um = db + dimm + di + gug - ds
    if rng.random() < 0.5:
        m = (f'{sir(rng)}\'nin dönem verileri: dönem başı yarı mamul {tl(db)}, direkt ilk madde ve malzeme {tl(dimm)}, direkt işçilik {tl(di)}, genel üretim giderleri {tl(gug)}, '
             f'dönem sonu yarı mamul {tl(ds)}.')
        e = f'Üretilen (tamamlanan) mamul maliyeti = DB yarı mamul + DİMM + Dİ + GÜG − DS yarı mamul = {tl(db)} + {tl(dimm)} + {tl(di)} + {tl(gug)} − {tl(ds)} = {tl(um)}.'
        return S('uretim_maliyeti', 'Üretim ve satış maliyeti tabloları', m, acik=e, ref='Maliyet muhasebesi — üretim maliyeti tablosu', c='2026/1',
                 hesap=[('Dönemde üretilen mamullerin maliyeti kaç TL\'dir?', um, [dimm + di + gug, um + ds * 2 - db * 2 if ds != db else um * 2, um + db, dimm + di + gug + ds - db, um - gug], e)],
                 imza=(db, dimm, di, gug, ds), aile='tablo')
    for _ in range(40):
        n = rng.choice([1_000, 2_000, 2_500, 5_000])
        if um % n == 0:
            break
    else:
        return None
    m = (f'{sir(rng)}\'nin dönem verileri: direkt ilk madde ve malzeme {tl(dimm)}, genel üretim giderleri {tl(gug)}, dönem başı yarı mamul {tl(db)}, dönem sonu yarı mamul {tl(ds)}. '
         f'Dönemde {sayi(n)} birim mamul tamamlanmış ve birim maliyeti {tl(um / n)} olarak hesaplanmıştır.')
    e = f'Üretilen mamul maliyeti = {sayi(n)} × {tl(um / n)} = {tl(um)}. {tl(um)} = {tl(db)} + {tl(dimm)} + Dİ + {tl(gug)} − {tl(ds)} → Dİ = {tl(di)}.'
    return S('uretim_maliyeti_ters', 'Üretim ve satış maliyeti tabloları', m, acik=e, ref='Maliyet muhasebesi — üretim maliyeti tablosu', c='2026/2',
             hesap=[('Dönemin direkt işçilik gideri kaç TL\'dir?', di, [um - dimm - gug, di + db, di + ds - db if ds != db else di * 2, um, dimm + gug - di if dimm + gug > di else di / 2], e)],
             imza=(db, dimm, di, gug, ds, n), aile='tablo')


def smm_tablosu(rng):
    v = rng.choice(['basit', 'birim'])
    if v == 'basit':
        db = r(rng, 5_000, 100_000, 1_000)
        um = r(rng, 50_000, 900_000, 5_000)
        ds = r(rng, 5_000, min(120_000, db + um - 1_000), 1_000)
        smm = db + um - ds
        m = f'{sir(rng)}\'nin dönem başı mamul stoku {tl(db)}, dönemde üretilen mamullerin maliyeti {tl(um)}, dönem sonu mamul stoku {tl(ds)}\'dir.'
        e = f'Satılan mamuller maliyeti = DB mamul + üretilen mamul maliyeti − DS mamul = {tl(db)} + {tl(um)} − {tl(ds)} = {tl(smm)}.'
        return S('smm_tablosu', 'Üretim ve satış maliyeti tabloları', m, acik=e, ref='Maliyet muhasebesi — satışların maliyeti tablosu', c='2026/1',
                 hesap=[('Satılan mamullerin maliyeti kaç TL\'dir?', smm, [um, db + um, um - ds, smm + 2 * (ds - db) if ds != db else smm * 2, um + ds - db], e)],
                 imza=(db, um, ds), aile='tablo')
    Q = rng.choice([50_000, 80_000, 100_000, 120_000])
    sat = int(Q * rng.choice([0.6, 0.75, 0.8, 0.9]))
    dimm = r(rng, 200_000, 1_500_000, 10_000)
    di = r(rng, 100_000, 600_000, 10_000)
    gug = r(rng, 100_000, 800_000, 10_000)
    dby = r(rng, 20_000, 200_000, 10_000)
    dsy = r(rng, 20_000, 400_000, 10_000)
    um = dimm + di + gug + dby - dsy
    if um <= 0 or (um * sat) % Q:
        return None
    smm = um * sat // Q
    m = (f'Dönem başında mamul stoku bulunmayan {sir(rng)} dönemde {sayi(Q)} birim mamul üretmiş, {sayi(sat)} birimini satmıştır. Dönem verileri: DİMM {tl(dimm)}, Dİ {tl(di)}, '
         f'GÜG {tl(gug)}, dönem başı yarı mamul {tl(dby)}, dönem sonu yarı mamul {tl(dsy)}.')
    e = f'Üretilen mamul maliyeti = {tl(dimm + di + gug)} + {tl(dby)} − {tl(dsy)} = {tl(um)}; birim maliyet = {tl(um)} ÷ {sayi(Q)} = {tlp(um / Q)}; SMM = {sayi(sat)} × {tlp(um / Q)} = {tl(smm)}.'
    return S('smm_birim', 'Üretim ve satış maliyeti tabloları', m, acik=e, ref='Maliyet muhasebesi — satışların maliyeti tablosu', c='2026/2',
             hesap=[('Satılan mamullerin maliyeti kaç TL\'dir?', smm, [um, (dimm + di + gug) * sat / Q, dimm + di + gug, um - smm, smm + dby], e)],
             imza=(Q, sat, dimm, di, gug, dby, dsy), aile='tablo')


def je_dimm(rng):
    t = r(rng, 10_000, 400_000, 1_000)
    v = rng.choice(['cekis', 'yansitma', 'kapanis'])
    s = sir(rng)
    if v == 'cekis':
        m = f'7/A seçeneğini uygulayan {s}, üretimde kullanılmak üzere depodan {tl(t)} tutarında direkt ilk madde ve malzeme çekmiştir.'
        k = K([(710, t)], [(150, t)])
        y = [k.ters(), K([(151, t)], [(150, t)]), K([(710, t)], [(153, t)]), K([(730, t)], [(150, t)]), K([(720, t)], [(150, t)]), K([(710, t)], [(711, t)])]
        a = 'Üretime verilen direkt ilk madde ve malzeme 710 Direkt İlk Madde ve Malzeme Giderleri hesabına borç, 150 İlk Madde ve Malzeme hesabına alacak yazılır.'
        return S('je_dimm_1', '7/A kayıtları', m, k, y, cel=[151, 153, 730, 711, 620], acik=a, ref='TDHP 7/A', imza=(t,), aile='je71',
                 islem='Üretim için depodan direkt ilk madde çekilmesi',
                 islem_cel=['Direkt ilk madde giderlerinin dönem sonunda yarı mamule yansıtılması', 'İlk madde satın alınması', 'Tamamlanan mamullerin ambara alınması',
                            'Endirekt malzemenin üretime verilmesi', 'Yansıtma hesabının gider hesabıyla kapatılması'])
    if v == 'yansitma':
        m = f'7/A seçeneğini uygulayan {s}\'nin 710 hesabında dönem içinde {tl(t)} direkt ilk madde ve malzeme gideri toplanmıştır. Fiilî maliyet sistemi uygulanmaktadır; gider yarı mamullere yansıtılacaktır.'
        k = K([(151, t)], [(711, t)])
        y = [k.ters(), K([(151, t)], [(710, t)]), K([(152, t)], [(711, t)]), K([(711, t)], [(710, t)]), K([(620, t)], [(711, t)])]
        a = 'Giderin maliyet hesabına aktarılması yansıtma hesabıyla yapılır: 151 Yarı Mamuller borç / 711 Direkt İlk Madde ve Malzeme Yansıtma alacak. Dönem sonunda 711 ile 710 karşılıklı kapatılır.'
        return S('je_dimm_2', '7/A kayıtları', m, k, y, cel=[710, 152, 620, 150], acik=a, ref='TDHP 7/A', imza=(t,), aile='je71')
    m = f'7/A seçeneğini uygulayan {s}\'de dönem sonunda 711 Direkt İlk Madde ve Malzeme Yansıtma hesabının {tl(t)} alacak kalanı, 710 hesabının aynı tutardaki borç kalanıyla kapatılacaktır.'
    k = K([(711, t)], [(710, t)])
    y = [k.ters(), K([(151, t)], [(710, t)]), K([(711, t)], [(151, t)]), K([(690, t)], [(710, t)]), K([(711, t)], [(150, t)])]
    a = 'Yansıtma hesabı ile gider hesabı dönem sonunda karşılıklı kapatılır: 711 borç / 710 alacak.'
    return S('je_dimm_3', '7/A kayıtları', m, k, y, cel=[151, 690, 150, 620], acik=a, ref='TDHP 7/A', imza=(t,), aile='je71')


def je_iscilik(rng):
    W = r(rng, 50_000, 400_000, 1_000)
    sg = round(W * 0.15)
    gv = r(rng, 3_000, int(W * 0.1), 100)
    dv = round(W * 0.00759, 2)
    net = W - sg - gv - dv
    m = (f'7/A seçeneğini uygulayan {sir(rng)}, üretim işçilerinin (direkt işçilik) aylık brüt ücretlerini {tl(W)} olarak tahakkuk ettirmiştir. Kesintiler: SGK ve işsizlik sigortası işçi payı '
         f'{tl(sg)}, gelir vergisi {tl(gv)}, damga vergisi {tl(dv)}. Ücretler henüz ödenmemiştir.')
    k = K([(720, W)], [(335, net), (360, gv + dv), (361, sg)])
    y = [K([(730, W)], [(335, net), (360, gv + dv), (361, sg)]), K([(770, W)], [(335, net), (360, gv + dv), (361, sg)]), K([(720, net)], [(335, net)]),
         K([(720, W)], [(335, net), (361, gv + dv + sg)]), K([(151, W)], [(335, net), (360, gv + dv), (361, sg)])]
    a = 'Üretim işçilerinin brüt ücreti 720 Direkt İşçilik Giderleri hesabına borç yazılır; net ücret 335, vergi kesintileri 360, SGK kesintileri 361 hesabına alacak kaydedilir.'
    return S('je_iscilik', '7/A kayıtları', m, k, y, cel=[730, 770, 721, 151, 196], acik=a, ref='TDHP 7/A', imza=(W, gv), aile='je72')


def je_gug(rng):
    t = r(rng, 5_000, 200_000, 500)
    v = rng.choice(['amortisman', 'elektrik', 'yansitma'])
    s = sir(rng)
    if v == 'amortisman':
        m = f'7/A seçeneğini uygulayan {s}, fabrika binası ve üretim makineleri için dönem sonunda {tl(t)} amortisman ayırmıştır.'
        k = K([(730, t)], [(257, t)])
        y = [K([(770, t)], [(257, t)]), K([(720, t)], [(257, t)]), K([(730, t)], [(253, t)]), k.ters(), K([(151, t)], [(257, t)])]
        a = 'Üretimde kullanılan varlıkların amortismanı endirekt bir üretim gideridir: 730 Genel Üretim Giderleri borç / 257 Birikmiş Amortismanlar alacak.'
        return S('je_gug_1', '7/A kayıtları', m, k, y, cel=[770, 720, 253, 151], acik=a, ref='TDHP 7/A', imza=(t,), aile='je73')
    if v == 'elektrik':
        m = f'7/A seçeneğini uygulayan {s}, fabrikanın üretim bölümüne ait {tl(t)} + KDV tutarındaki elektrik faturasını almış, bedeli henüz ödememiştir {KDVT}.'
        k = K([(730, t), (191, t * 0.2)], [(320, t * 1.2)])
        y = [K([(770, t), (191, t * 0.2)], [(320, t * 1.2)]), K([(710, t), (191, t * 0.2)], [(320, t * 1.2)]), K([(730, t * 1.2)], [(320, t * 1.2)]),
             K([(730, t), (391, t * 0.2)], [(320, t * 1.2)]), K([(151, t), (191, t * 0.2)], [(320, t * 1.2)])]
        a = 'Fabrika enerji gideri genel üretim gideridir (730); indirilebilir KDV 191 hesabına, borç 320 Satıcılar hesabına kaydedilir.'
        return S('je_gug_2', '7/A kayıtları', m, k, y, cel=[770, 710, 391, 151], acik=a, ref='TDHP 7/A', imza=(t,), aile='je73')
    m = f'Fiilî maliyet sistemini uygulayan {s}\'de dönem içinde 730 hesabında {tl(t)} genel üretim gideri toplanmıştır. Giderler dönem sonunda yarı mamullere yansıtılacaktır.'
    k = K([(151, t)], [(731, t)])
    y = [k.ters(), K([(151, t)], [(730, t)]), K([(152, t)], [(731, t)]), K([(731, t)], [(730, t)]), K([(632, t)], [(731, t)])]
    a = 'Fiilî maliyet sisteminde gider hesabındaki tutarın tamamı yansıtılır: 151 borç / 731 Genel Üretim Giderleri Yansıtma alacak.'
    return S('je_gug_3', '7/A kayıtları', m, k, y, cel=[730, 152, 632, 620], acik=a, ref='TDHP 7/A', imza=(t,), aile='je73')


def je_mamul(rng):
    t = r(rng, 50_000, 900_000, 1_000)
    s = sir(rng)
    if rng.random() < 0.5:
        m = f'{s}\'de dönem içinde üretimi tamamlanan ve maliyeti {tl(t)} olan mamuller ambara teslim edilmiştir.'
        k = K([(152, t)], [(151, t)])
        y = [k.ters(), K([(153, t)], [(151, t)]), K([(152, t)], [(711, t)]), K([(620, t)], [(151, t)]), K([(152, t)], [(150, t)])]
        a = 'Tamamlanan mamuller 151 Yarı Mamuller - Üretim hesabından 152 Mamuller hesabına aktarılır.'
        return S('je_mamul_1', '7/A kayıtları', m, k, y, cel=[153, 711, 620, 150], acik=a, ref='TDHP 7/A', imza=(t,), aile='je_m',
                 islem='Üretimi tamamlanan mamullerin ambara alınması',
                 islem_cel=['Satılan mamullerin maliyetinin kaydı', 'Üretime ilk madde verilmesi', 'Giderlerin yarı mamule yansıtılması',
                            'Mamullerin müşteriye satışı', 'Ticari malların depoya alınması'])
    m = f'Sürekli envanter yöntemini uygulayan {s}, maliyeti {tl(t)} olan mamulleri veresiye satmıştır. Satış kaydı yapılmış olup satılan mamullerin maliyeti kaydedilecektir.'
    k = K([(620, t)], [(152, t)])
    y = [K([(621, t)], [(153, t)]), k.ters(), K([(620, t)], [(151, t)]), K([(622, t)], [(152, t)]), K([(620, t)], [(600, t)])]
    a = 'Satılan mamullerin maliyeti 620 Satılan Mamuller Maliyeti hesabına borç, 152 Mamuller hesabına alacak yazılır.'
    return S('je_mamul_2', '7/A kayıtları', m, k, y, cel=[621, 151, 622, 153], acik=a, ref='TDHP 7/A', imza=(t,), aile='je_m')


def je_hizmet(rng):
    t = r(rng, 2_000, 300_000, 500)
    m = (f'Hizmet işletmesi olan {sir(rng)}\'nin 740 Hizmet Üretim Maliyeti hesabında dönem sonunda {tl(t)} borç kalanı bulunmaktadır. Hizmet maliyeti, satılan hizmet maliyetine aktarılacak '
         f've ilgili hesaplar kapatılacaktır.')
    k = K([(622, t)], [(741, t)])
    ek = [K([(741, t)], [(740, t)])]
    y = [K([(620, t)], [(741, t)]), K([(622, t)], [(740, t)]), K([(741, t)], [(622, t)]), K([(632, t)], [(741, t)]), K([(622, t)], [(152, t)])]
    a = 'Önce 622 Satılan Hizmet Maliyeti borç / 741 Hizmet Üretim Maliyeti Yansıtma alacak; ardından 741 borç / 740 alacak kaydıyla hesaplar kapatılır.'
    return S('je_hizmet', '7/A kayıtları', m, k, y, ek=ek, cel=[620, 632, 152, 151], acik=a, ref='TDHP 7/A', c='2026/1',
             soru_kayit='Hizmet maliyetinin satılan hizmet maliyetine aktarılmasına ilişkin kayıt aşağıdakilerden hangisidir?', imza=(t,), aile='je74')


def je_butce_farki(rng):
    Y = r(rng, 100_000, 900_000, 1_000)
    F = Y + rng.choice([-1, 1]) * r(rng, 2_000, 60_000, 500)
    m = (f'Önceden saptanmış (tahmini) maliyet sistemini uygulayan {sir(rng)}, dönem içinde mamullere {tl(Y)} genel üretim gideri yüklemiştir (151 / 731). Fiilî genel üretim giderleri '
         f'{tl(F)} olarak 730 hesabında toplanmıştır. Dönem sonunda 730 ve 731 hesapları kapatılacaktır.')
    if Y > F:
        k = K([(731, Y)], [(730, F), (732, Y - F)])
        y = [K([(731, Y), (732, Y - F)], [(730, F + 2 * (Y - F))]), K([(731, F)], [(730, F)]), K([(730, Y)], [(731, F), (732, Y - F)]), K([(731, Y)], [(730, F), (733, Y - F)]),
             K([(731, Y)], [(730, F), (620, Y - F)])]
        a = f'Yüklenen ({tl(Y)}) fiilî giderden ({tl(F)}) fazladır; {tl(Y - F)} olumlu fark 732 Genel Üretim Giderleri Bütçe Farkları hesabına alacak yazılır. Dönem sonunda fark stok ve satış maliyeti hesaplarına dağıtılarak kapatılır.'
    else:
        k = K([(731, Y), (732, F - Y)], [(730, F)])
        y = [K([(731, Y)], [(730, Y)]), K([(731, F)], [(730, F)]), K([(730, F)], [(731, Y), (732, F - Y)]), K([(731, Y), (733, F - Y)], [(730, F)]),
             K([(731, Y), (620, F - Y)], [(730, F)])]
        a = f'Fiilî gider ({tl(F)}) yüklenenden ({tl(Y)}) fazladır; {tl(F - Y)} olumsuz fark 732 Genel Üretim Giderleri Bütçe Farkları hesabına borç yazılır. Dönem sonunda fark stok ve satış maliyeti hesaplarına dağıtılarak kapatılır.'
    y = [x for x in y if x.dengeli()]
    return S('je_butce_farki', '7/A kayıtları', m, k, y, cel=[733, 734, 620, 151], acik=a, ref='TDHP 732', c='2026/2', imza=(Y, F), aile='je73')


# ============================================================== ORTAK VE YAN ÜRÜNLER, KAYIPLAR
def _urunler(rng, n=3):
    ad = rng.sample(['X', 'Y', 'Z', 'A', 'B', 'C', 'K', 'M'], n)
    return ad


def ortak_satis(rng):
    for _ in range(60):
        ad = _urunler(rng, 3)
        q = [rng.choice([200, 300, 400, 500, 800, 1_000]) for _ in ad]
        p = [rng.choice([16, 20, 30, 40, 50, 60, 70]) for _ in ad]
        sd = [a * b for a, b in zip(q, p)]
        T = sum(sd)
        C = T * rng.choice([1.5, 2, 2.5, 3, 0.75, 0.8])
        i = rng.randrange(3)
        pay = C * sd[i] / T
        if abs(pay - round(pay)) < 1e-6 and abs(pay / q[i] * 100 - round(pay / q[i] * 100)) < 1e-6:
            break
    else:
        return None
    m = (f'{sir(rng)} ortak bir üretim sürecinde {", ".join(f"{a} ürününden {sayi(x)} kg" for a, x in zip(ad, q))} elde etmiştir. Ortak maliyet {tl(C)}\'dir. '
         f'Ayrılma noktasındaki kg satış fiyatları: {", ".join(f"{a} {tl(x)}" for a, x in zip(ad, p))}. Ortak maliyet satış değeri yöntemiyle dağıtılacaktır.')
    e = (f'Satış değerleri: ' + ', '.join(f'{a} {sayi(x)} × {sayi(y)} = {sayi(s)}' for a, x, y, s in zip(ad, q, p, sd)) + f'; toplam {tl(T)}. '
         f'{ad[i]} payı = {tl(C)} × {sayi(sd[i])}/{sayi(T)} = {tl(pay)}; kg maliyeti = {tl(pay)} ÷ {sayi(q[i])} = {tlp(pay / q[i])}.')
    fiz = C * q[i] / sum(q)
    return S('ortak_satis', 'Ortak ve yan ürünler', m, acik=e, ref='Maliyet muhasebesi — ortak maliyet dağıtımı', c='2026/2',
             hesap=[(f'{ad[i]} ürününe dağıtılan ortak maliyet kaç TL\'dir?', pay, _celler(pay, [fiz, C / 3, C * sd[i] / T * 1.1, sd[i], C - pay]), e),
                    (f'{ad[i]} ürününün kilogram başına maliyeti kaç TL\'dir?', pay / q[i], _celler(pay / q[i], [fiz / q[i], C / sum(q), p[i], pay / q[i] * 1.5, C / T]), e)],
             imza=tuple(q) + tuple(p) + (C, i), aile='ortak')


def ortak_nsd(rng):
    for _ in range(60):
        ad = _urunler(rng, 2)
        q = [rng.choice([100, 200, 400, 500]) for _ in ad]
        p = [rng.choice([60, 80, 100, 150, 230, 620]) for _ in ad]
        ek = [rng.choice([10, 20, 30, 50]) for _ in ad]
        nsd = [x * (y - z) for x, y, z in zip(q, p, ek)]
        T = sum(nsd)
        C = rng.choice([5_000, 10_000, 20_000, 40_000, 60_000])
        i = rng.randrange(2)
        pay = C * nsd[i] / T
        if abs(pay - round(pay)) < 1e-6:
            break
    else:
        return None
    m = (f'{sir(rng)} ortak üretim sürecinde {", ".join(f"{a} ürününden {sayi(x)} birim" for a, x in zip(ad, q))} elde etmiştir; ortak maliyet {tl(C)}\'dir. '
         f'Ürünler ayrılma noktasından sonra ek işlemden geçirilerek satılmaktadır. Birim satış fiyatları: {", ".join(f"{a} {tl(x)}" for a, x in zip(ad, p))}; '
         f'ayrılma sonrası birim ek işlem maliyetleri: {", ".join(f"{a} {tl(x)}" for a, x in zip(ad, ek))}. Ortak maliyet net satış (gerçekleşebilir) değeri yöntemiyle dağıtılacaktır.')
    e = ('Net satış değeri = satış değeri − ayrılma sonrası ek maliyet: ' + ', '.join(f'{a} {sayi(x)} × ({sayi(y)} − {sayi(z)}) = {sayi(n)}' for a, x, y, z, n in zip(ad, q, p, ek, nsd)) +
         f'; toplam {tl(T)}. {ad[i]} payı = {tl(C)} × {sayi(nsd[i])}/{sayi(T)} = {tl(pay)}.')
    sd = [x * y for x, y in zip(q, p)]
    return S('ortak_nsd', 'Ortak ve yan ürünler', m, acik=e, ref='Maliyet muhasebesi — ortak maliyet dağıtımı', c='2026/1',
             hesap=[(f'{ad[i]} ürününe dağıtılan ortak maliyet kaç TL\'dir?', pay, _celler(pay, [C * sd[i] / sum(sd), C * q[i] / sum(q), C / 2, C - pay, pay + q[i] * ek[i]]), e)],
             imza=tuple(q) + tuple(p) + tuple(ek) + (C, i), aile='ortak')


def ortak_katsayi(rng):
    for _ in range(60):
        ad = _urunler(rng, 3)
        q = [rng.choice([1_000, 2_000, 2_500, 4_000, 5_000]) for _ in ad]
        k = [rng.choice([0.6, 0.8, 1, 1.2, 1.5, 2]) for _ in ad]
        w = [a * b for a, b in zip(q, k)]
        W = sum(w)
        u = rng.choice([20, 50, 80, 100, 125])
        C = W * u
        i = rng.randrange(3)
        if all(abs(x - round(x)) < 1e-6 for x in w):
            break
    m = (f'{sir(rng)} ortak üretimde {", ".join(f"{a} ürününden {sayi(x)} birim" for a, x in zip(ad, q))} elde etmiştir; ortak maliyet {tl(C)}\'dir. '
         f'Ortak maliyet eşdeğer katsayılar yöntemiyle dağıtılacak; katsayılar: {", ".join(f"{a} {sayi(x)}" for a, x in zip(ad, k))}.')
    e = ('Ağırlıklı birimler: ' + ', '.join(f'{a} {sayi(x)} × {sayi(y)} = {sayi(z)}' for a, x, y, z in zip(ad, q, k, w)) + f'; toplam {sayi(W)}. '
         f'Ağırlıklı birim maliyet = {tl(C)} ÷ {sayi(W)} = {tl(u)}. {ad[i]} payı = {sayi(w[i])} × {tl(u)} = {tl(w[i] * u)}.')
    return S('ortak_katsayi', 'Ortak ve yan ürünler', m, acik=e, ref='Maliyet muhasebesi — ortak maliyet dağıtımı', c='2026/1',
             hesap=[(f'{ad[i]} ürününe dağıtılan ortak maliyet kaç TL\'dir?', w[i] * u, _celler(w[i] * u, [C * q[i] / sum(q), C / 3, q[i] * u, w[i] * u * 1.2, C - w[i] * u]), e)],
             imza=tuple(q) + tuple(k) + (u, i), aile='ortak')


def yan_urun(rng):
    C = r(rng, 500_000, 5_000_000, 100_000)
    Sy = r(rng, 50_000, 300_000, 10_000)
    ekm = r(rng, 5_000, 40_000, 5_000)
    if rng.random() < 0.5:
        sg = r(rng, 2_000, 20_000, 1_000)
        nsd = Sy - ekm - sg
        ana = C - nsd
        m = (f'{sir(rng)}\'nin ortak üretim sürecinin toplam maliyeti {tl(C)}\'dir. Süreçte ana ürünün yanında bir yan ürün elde edilmiştir. Yan ürünün satış tutarı {tl(Sy)}, ayrılma '
             f'noktasından sonraki ek işlem maliyeti {tl(ekm)}, satış giderleri {tl(sg)}\'dir. Yan ürün net gerçekleşebilir değeri ana ürün maliyetinden düşülerek değerlenmektedir.')
        e = f'Yan ürünün net gerçekleşebilir değeri = {tl(Sy)} − {tl(ekm)} − {tl(sg)} = {tl(nsd)}. Ana ürün maliyeti = {tl(C)} − {tl(nsd)} = {tl(ana)}.'
        return S('yan_urun_1', 'Ortak ve yan ürünler', m, acik=e, ref='Maliyet muhasebesi — yan ürünler',
                 hesap=[('Ana ürünün maliyeti kaç TL\'dir?', ana, [C - Sy, C - Sy + ekm, C, C - ekm - sg, ana + sg], e)], imza=(C, Sy, ekm, sg), aile='yan')
    k = rng.choice([0.1, 0.2, 0.25])
    yuk = Sy * (1 - k) - ekm
    ana = C - yuk
    m = (f'{sir(rng)}\'nin ortak üretim maliyeti {tl(C)}\'dir. Elde edilen yan ürünün satış tutarı {tl(Sy)} olup yan ürün satışlarından %{round(k * 100)} normal kâr beklenmektedir; '
         f'yan ürün için ayrılma noktasından sonra {tl(ekm)} ek işlem maliyeti katlanılmıştır. Yan ürünün maliyeti satış tutarından geriye doğru hesaplanmaktadır.')
    e = (f'Yan ürüne düşen ortak maliyet = satış − normal kâr − ek işlem maliyeti = {tl(Sy)} − {tl(Sy * k)} − {tl(ekm)} = {tl(yuk)}. Ana ürün maliyeti = {tl(C)} − {tl(yuk)} = {tl(ana)}.')
    return S('yan_urun_2', 'Ortak ve yan ürünler', m, acik=e, ref='Maliyet muhasebesi — yan ürünler', c='2026/1',
             hesap=[('Ana ürüne kalan ortak maliyet kaç TL\'dir?', ana, [C - Sy, C - Sy * (1 - k), C - Sy + ekm, C - yuk - ekm, C], e)], imza=(C, Sy, ekm, k), aile='yan')


# ============================================================== MALİYET-HACİM-KÂR
def bep(rng):
    for _ in range(80):
        p = rng.choice([50, 80, 100, 120, 150, 200, 250])
        v = int(p * rng.choice([0.4, 0.5, 0.6, 0.75]))
        km = p - v
        F = km * rng.choice([2_000, 4_000, 5_000, 8_000, 10_000])
        if F % km == 0:
            break
    Q = F // km
    hk = km * rng.choice([500, 1_000, 2_000])
    Qh = (F + hk) // km
    sat = Q + rng.choice([1_000, 2_000, 4_000])
    gp = (sat - Q) / sat
    m = f'{sir(rng)}\'nin tek ürününün birim satış fiyatı {tl(p)}, birim değişken maliyeti {tl(v)}, dönemin toplam sabit giderleri {tl(F)}\'dir.'
    e = (f'Birim katkı payı = {tl(p)} − {tl(v)} = {tl(km)}; katkı payı oranı = {yuzde(km / p)}. Başabaş noktası = {tl(F)} ÷ {tl(km)} = {sayi(Q)} birim = {tl(Q * p)}. '
         f'Hedef kâr {tl(hk)} için gerekli satış = ({tl(F)} + {tl(hk)}) ÷ {tl(km)} = {sayi(Qh)} birim.')
    return S('bep', 'Maliyet-hacim-kâr', m, acik=e, ref='Maliyet muhasebesi — maliyet-hacim-kâr analizi',
             hesap=[('Başabaş noktasındaki satış miktarı kaç birimdir?', Q, [F / p, F / v, Q * 2, Qh, (F + v) / km], e, 'birim'),
                    ('Başabaş noktasındaki satış tutarı kaç TL\'dir?', Q * p, [F, Q * v, Q * km, F / (v / p), Qh * p], e),
                    (f'{tl(hk)} kâr elde etmek için kaç birim satılmalıdır?', Qh, [Q, hk / km, (F + hk) / p, Qh + Q, (hk - F) / km if hk > F else Qh * 2], e, 'birim'),
                    (f'İşletme {sayi(sat)} birim satarsa güvenlik payı oranı yüzde kaç olur?', round(gp * 100, 2), _celler(round(gp * 100, 2), [Q / sat * 100, (sat - Q) / Q * 100, gp * 50, 100 - Q / sat * 50]), e + f' Güvenlik payı = ({sayi(sat)} − {sayi(Q)}) ÷ {sayi(sat)} = {yuzde(gp)}.', '%')],
             imza=(p, v, F, hk, sat), aile='mhk')


def degisken_tam(rng):
    Q = rng.choice([10_000, 20_000, 25_000, 40_000])
    sat = int(Q * rng.choice([0.6, 0.75, 0.8, 0.9]))
    F = Q * rng.choice([5, 8, 10, 12, 15])
    fark = (Q - sat) * F / Q
    m = (f'Dönem başı stoku bulunmayan {sir(rng)} dönemde {sayi(Q)} birim üretmiş ve {sayi(sat)} birim satmıştır. Dönemin sabit genel üretim giderleri {tl(F)}\'dir. '
         f'Diğer maliyet unsurları her iki yöntemde aynıdır.')
    e = (f'Tam maliyet yönteminde sabit GÜG mamul maliyetine girer; birim sabit GÜG = {tl(F)} ÷ {sayi(Q)} = {tl(F / Q)}. Satılmayan {sayi(Q - sat)} birimin stokta taşıdığı sabit GÜG '
         f'= {tl(fark)} kadar tam maliyet yöntemine göre kâr, değişken maliyet yöntemine göre kârdan yüksektir.')
    dogru = f'Tam maliyet yöntemine göre kâr {tl(fark)} daha yüksektir.'
    cel = [f'Değişken maliyet yöntemine göre kâr {tl(fark)} daha yüksektir.', f'Tam maliyet yöntemine göre kâr {tl(F)} daha yüksektir.',
           f'Tam maliyet yöntemine göre kâr {tl(sat * F / Q)} daha yüksektir.', 'İki yöntemin kârı birbirine eşittir.', f'Değişken maliyet yöntemine göre kâr {tl(F)} daha yüksektir.']
    return S('degisken_tam', 'Değişken maliyetleme', m, acik=e, ref='Maliyet muhasebesi — değişken ve tam maliyet yöntemleri',
             secim=[('İki yöntemin dönem kârı ile ilgili aşağıdakilerden hangisi doğrudur?', dogru, cel, e)], imza=(Q, sat, F), aile='mhk')


TEMEL = [('ilk_donusum', ilk_donusum, 1.0)]
UNSUR = [('birim_gug', birim_gug, 1.1), ('donusum_birim', donusum_birim, 1.0), ('dimm_kullanim', dimm_kullanim, 1.2), ('dimm_cikis', dimm_cikis, 1.2), ('iscilik', iscilik, 1.0)]
DAGITIM = [('yukleme_orani', yukleme_orani, 1.2), ('ikincil_dogrudan', ikincil_dogrudan, 1.0), ('ikincil_kademeli', ikincil_kademeli, 1.1),
           ('ikincil_karsilikli', ikincil_karsilikli, 0.9), ('abc', abc, 1.2)]
SISTEM = [('siparis', siparis, 1.2), ('siparis_onceden', siparis_onceden, 1.0), ('safha_ortalama', safha_ortalama, 1.2), ('safha_fifo_esdeger', safha_fifo_esdeger, 1.1),
          ('safha_akis', safha_akis, 1.0), ('safha_tamamlanma', safha_tamamlanma, 0.9)]
STANDART = [('std_dimm', std_dimm, 1.1), ('std_di', std_di, 1.1), ('std_gug_iki', std_gug_iki, 1.0), ('std_gug_uc', std_gug_uc, 1.0)]
TABLO = [('uretim_maliyeti', uretim_maliyeti, 1.4), ('smm_tablosu', smm_tablosu, 1.4), ('je_dimm', je_dimm, 1.0), ('je_iscilik', je_iscilik, 0.8), ('je_gug', je_gug, 1.0),
         ('je_mamul', je_mamul, 0.8), ('je_hizmet', je_hizmet, 0.9), ('je_butce_farki', je_butce_farki, 0.9)]
ORTAK = [('ortak_satis', ortak_satis, 1.3), ('ortak_nsd', ortak_nsd, 1.1), ('ortak_katsayi', ortak_katsayi, 1.0), ('yan_urun', yan_urun, 1.0), ('safha_fire', safha_fire, 0.9)]
MHK = [('bep', bep, 1.5), ('degisken_tam', degisken_tam, 1.0)]
