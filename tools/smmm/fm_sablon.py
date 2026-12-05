"""Finansal Muhasebe — yevmiye kaydı ve hesaplama şablonları (2026/1–2026/2 test sorularının tarzında).
Her şablon fonksiyonu rng alır ve muhasebe.S döndürür. Kayıtlar Tekdüzen Hesap Planı (7/A) ile yapılır; KDV oranı soruda verilir."""
import datetime as dt
from muhasebe import K, S, tl, sayi, yuzde, hs, HESAP

SIRKET = ['(A) AŞ', '(B) AŞ', '(K) AŞ', '(M) AŞ', '(T) AŞ', '(Y) AŞ', '(Z) AŞ', '(S) Ltd. Şti.', '(D) Ltd. Şti.']
AY = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık']
KDV = 0.20
KDVT = '(KDV oranı %20)'


def r(rng, a, b, adim=1000):
    return rng.randrange(a // adim, b // adim + 1) * adim


def sir(rng):
    return rng.choice(SIRKET)


def benzersiz(xs):
    return list(dict.fromkeys(xs))


# ============================================================== HAZIR DEĞERLER VE MENKUL KIYMETLER
def kasa_noksan(rng):
    kayitli = r(rng, 20_000, 90_000) + rng.choice([0, 500])
    d = rng.choice([500, 750, 1_000, 1_200, 1_500, 2_000, 2_500, 3_000, 4_000])
    say = kayitli - d
    v = rng.choice(['arastir', 'satici', 'donemsonu'])
    s = sir(rng)
    if v == 'arastir':
        m = f'{s}, kasa sayımında kasada {tl(say)} bulunduğunu tespit etmiştir. Kasa hesabının borç kalanı {tl(kayitli)} olup farkın nedeni araştırılmaktadır.'
        k = K([(197, d)], [(100, d)])
        y = [k.ters(), K([(100, d)], [(397, d)]), K([(689, d)], [(100, d)]), K([(659, d)], [(100, d)]), K([(397, d)], [(100, d)]), K([(197, kayitli)], [(100, kayitli)])]
        a = 'Sayılan tutar kayıtlı tutardan azsa kasa noksanı vardır. Nedeni araştırılırken fark geçici olarak 197 Sayım ve Tesellüm Noksanları hesabında izlenir.'
        return S('kasa_noksan_a', 'Kasa ve sayım farkları', m, k, y, cel=[397, 689, 659, 320, 102], acik=a,
                 hesap=[('Kasa sayım farkının tutarı ve niteliği dikkate alındığında 197 hesabına kaç TL borç kaydedilir?', d, [kayitli, say, d * 2, d / 2], a)],
                 islem='Kasa sayımında nedeni henüz belirlenemeyen noksanlık tespit edilmesi',
                 islem_cel=['Kasa sayımında nedeni henüz belirlenemeyen fazlalık tespit edilmesi', 'Nedeni dönem sonuna kadar bulunamayan kasa noksanının gider yazılması',
                            'Personele kasadan iş avansı verilmesi', 'Kasadan bankaya para yatırılması', 'Satıcıya kasadan ödeme yapılması'],
                 imza=(kayitli, d), aile='kasa')
    if v == 'satici':
        m = (f'{s}, kasa sayımında kasada {tl(say)} bulunduğunu tespit etmiştir. Kasa hesabının borç kalanı {tl(kayitli)} olup '
             f'farkın satıcıya yapılan ancak kayıtlara alınmayan bir ödemeden kaynaklandığı anlaşılmıştır.')
        k = K([(320, d)], [(100, d)])
        y = [k.ters(), K([(197, d)], [(100, d)]), K([(100, d)], [(397, d)]), K([(689, d)], [(100, d)]), K([(320, d)], [(102, d)]), K([(120, d)], [(100, d)])]
        a = 'Fark aynı anda nedeniyle birlikte belirlendiği için geçici hesap kullanılmaz; kaydedilmeyen ödeme doğrudan yapılır: satıcıya olan borç azalır, kasa azalır.'
        return S('kasa_noksan_s', 'Kasa ve sayım farkları', m, k, y, cel=[197, 397, 689, 120], acik=a, c='2026/1', imza=(kayitli, d), aile='kasa')
    m = (f'{s}, dönem içinde nedeni araştırılmak üzere 197 Sayım ve Tesellüm Noksanları hesabına alınan {tl(d)} tutarındaki kasa noksanının '
         f'nedenini dönem sonuna kadar bulamamıştır.')
    k = K([(689, d)], [(197, d)])
    y = [k.ters(), K([(770, d)], [(197, d)]), K([(689, d)], [(100, d)]), K([(654, d)], [(197, d)]), K([(197, d)], [(679, d)])]
    a = 'Nedeni dönem sonuna kadar bulunamayan sayım noksanları 689 Diğer Olağandışı Gider ve Zararlar hesabına aktarılır (vergi açısından kanunen kabul edilmeyen gider).'
    return S('kasa_noksan_d', 'Kasa ve sayım farkları', m, k, y, cel=[679, 770, 100, 654], acik=a,
             islem='Nedeni dönem sonuna kadar bulunamayan sayım noksanının gider yazılması',
             islem_cel=['Kasa sayımında nedeni henüz belirlenemeyen noksanlık tespit edilmesi', 'Nedeni bulunamayan sayım fazlasının gelir yazılması',
                        'Sayım noksanının personelden tahsil edilmesine karar verilmesi', 'Stoklarda normal fire tespit edilmesi'],
             imza=(d,), aile='kasa')


def kasa_fazla(rng):
    kayitli = r(rng, 15_000, 80_000)
    d = rng.choice([400, 600, 800, 1_000, 1_500, 2_000, 2_500])
    say = kayitli + d
    v = rng.choice(['arastir', 'alici', 'donemsonu'])
    s = sir(rng)
    if v == 'arastir':
        m = f'{s}, kasa sayımında kasada {tl(say)} bulunduğunu tespit etmiştir. Kasa hesabının borç kalanı {tl(kayitli)} olup farkın nedeni araştırılmaktadır.'
        k = K([(100, d)], [(397, d)])
        y = [k.ters(), K([(197, d)], [(100, d)]), K([(100, d)], [(679, d)]), K([(100, d)], [(649, d)]), K([(100, say)], [(397, say)])]
        a = 'Sayılan tutar kayıtlı tutardan fazlaysa kasa fazlası vardır; nedeni araştırılırken fark 397 Sayım ve Tesellüm Fazlaları hesabında izlenir.'
        return S('kasa_fazla_a', 'Kasa ve sayım farkları', m, k, y, cel=[197, 679, 649, 120], acik=a, imza=(kayitli, d), aile='kasa')
    if v == 'alici':
        m = (f'{s}, kasa sayımında kasada {tl(say)} bulunduğunu tespit etmiştir. Kasa hesabının borç kalanı {tl(kayitli)} olup '
             f'farkın bir müşteriden nakit tahsil edilen ancak kaydedilmeyen alacaktan kaynaklandığı anlaşılmıştır.')
        k = K([(100, d)], [(120, d)])
        y = [k.ters(), K([(100, d)], [(397, d)]), K([(100, d)], [(600, d)]), K([(100, d)], [(320, d)]), K([(101, d)], [(120, d)])]
        a = 'Fazlanın nedeni sayım sırasında belirlendiği için kayıt doğrudan yapılır: kasa artar, alıcıdan alacak azalır.'
        return S('kasa_fazla_m', 'Kasa ve sayım farkları', m, k, y, cel=[397, 600, 320, 679], acik=a, imza=(kayitli, d), aile='kasa')
    m = f'{s}, nedeni araştırılmak üzere 397 Sayım ve Tesellüm Fazlaları hesabına alınan {tl(d)} tutarındaki kasa fazlasının nedenini dönem sonuna kadar bulamamıştır.'
    k = K([(397, d)], [(679, d)])
    y = [k.ters(), K([(397, d)], [(100, d)]), K([(100, d)], [(679, d)]), K([(397, d)], [(642, d)]), K([(397, d)], [(644, d)])]
    a = 'Nedeni dönem sonuna kadar bulunamayan sayım fazlaları 679 Diğer Olağandışı Gelir ve Kârlar hesabına aktarılır.'
    return S('kasa_fazla_d', 'Kasa ve sayım farkları', m, k, y, cel=[689, 649, 100, 644], acik=a, imza=(d,), aile='kasa')


def cek_alinan(rng):
    t = r(rng, 10_000, 120_000)
    v = t * KDV
    s = sir(rng)
    m = f'{s}, {tl(t)} + KDV tutarındaki ticari mal satışının bedeli karşılığında müşterisinden aynı tutarlı bir çek almıştır {KDVT}.'
    k = K([(101, t + v)], [(600, t), (391, v)])
    y = [k.degis(101, 121), k.degis(101, 103), k.degis(391, 191), K([(101, t)], [(600, t)]), k.degis(101, 102), K([(101, t + v)], [(600, t + v)])]
    a = 'Müşteriden alınan çekler 101 Alınan Çekler hesabının borcuna kaydedilir; satış 600 Yurtiçi Satışlar, KDV 391 Hesaplanan KDV hesabına alacak yazılır.'
    return S('cek_alinan', 'Çekler', m, k, y, cel=[121, 103, 191, 120, 102], acik=a,
             hesap=[('Alınan Çekler hesabına kaç TL borç kaydedilir?', t + v, [t, v, t - v, t + 2 * v], a)], imza=(t,), aile='cek')


def cek_ciro(rng):
    t = r(rng, 5_000, 90_000)
    s = sir(rng)
    m = f'{s}, portföyündeki {tl(t)} tutarındaki müşteri çekini, satıcıya olan borcuna karşılık ciro ederek vermiştir.'
    k = K([(320, t)], [(101, t)])
    y = [K([(320, t)], [(103, t)]), k.ters(), K([(320, t)], [(121, t)]), K([(321, t)], [(101, t)]), K([(103, t)], [(101, t)])]
    a = 'Ciro edilen müşteri çeki portföyden çıkar (101 alacak), satıcıya olan borç kapanır (320 borç). 103 hesabı yalnızca işletmenin kendi düzenlediği çekler için kullanılır.'
    return S('cek_ciro', 'Çekler', m, k, y, cel=[103, 121, 102, 321], acik=a,
             islem='Müşteri çekinin satıcıya borca karşılık ciro edilmesi',
             islem_cel=['İşletmenin kendi çekinin satıcıya verilmesi', 'Müşteri çekinin bankaca tahsil edilmesi', 'Satıcıdan çek alınması',
                        'Satıcıya olan borcun bankadan havale ile ödenmesi', 'Alacak senedinin satıcıya ciro edilmesi'], imza=(t,), aile='cek')


def cek_tahsil(rng):
    t = r(rng, 5_000, 90_000)
    m = f'{sir(rng)}, tahsil için bankaya verdiği {tl(t)} tutarındaki müşteri çekinin tahsil edilerek banka hesabına aktarıldığına dair dekontu almıştır.'
    k = K([(102, t)], [(101, t)])
    y = [k.ters(), K([(102, t)], [(103, t)]), K([(102, t)], [(121, t)]), K([(103, t)], [(101, t)]), K([(100, t)], [(101, t)])]
    a = 'Tahsil edilen müşteri çeki 101 hesabından çıkar ve banka mevduatı artar.'
    return S('cek_tahsil', 'Çekler', m, k, y, cel=[103, 121, 120, 100], acik=a,
             islem='Müşteri çekinin bankaca tahsil edilerek hesaba geçirilmesi',
             islem_cel=['Müşteri çekinin satıcıya ciro edilmesi', 'İşletmenin kendi çekinin bankaca ödenmesi', 'Kasadan bankaya para yatırılması',
                        'Alacak senedinin bankaca tahsil edilmesi', 'Müşteriden çek alınması'], imza=(t,), aile='cek')


def cek_verilen(rng):
    t = r(rng, 5_000, 90_000)
    s = sir(rng)
    if rng.random() < 0.5:
        m = f'{s}, satıcıya olan {tl(t)} tutarındaki borcuna karşılık kendi banka hesabına ait bir çek düzenleyip vermiştir.'
        k = K([(320, t)], [(103, t)])
        y = [K([(320, t)], [(101, t)]), k.ters(), K([(320, t)], [(102, t)]), K([(321, t)], [(103, t)]), K([(103, t)], [(102, t)])]
        a = 'İşletmenin kendi düzenlediği çekler, bankadan ödenene kadar 103 Verilen Çekler ve Ödeme Emirleri (−) hesabının alacağında izlenir.'
        return S('cek_verilen_1', 'Çekler', m, k, y, cel=[101, 102, 321, 100], acik=a, imza=(t,), aile='cek',
                 islem='İşletmenin kendi çekinin satıcıya verilmesi',
                 islem_cel=['Müşteri çekinin satıcıya ciro edilmesi', 'Verilen çekin bankaca ödenmesi', 'Satıcıya borç senedi verilmesi',
                            'Satıcıya olan borcun havale ile ödenmesi', 'Müşteri çekinin bankaca tahsil edilmesi'])
    m = f'{s}, daha önce satıcısına verdiği {tl(t)} tutarındaki kendi çekinin bankaya ibraz edilerek işletmenin hesabından ödendiğini öğrenmiştir.'
    k = K([(103, t)], [(102, t)])
    y = [k.ters(), K([(320, t)], [(102, t)]), K([(101, t)], [(102, t)]), K([(103, t)], [(101, t)]), K([(320, t)], [(103, t)])]
    a = 'Çek ödendiğinde 103 hesabı borçlandırılarak kapatılır ve banka mevduatı azalır.'
    return S('cek_verilen_2', 'Çekler', m, k, y, cel=[101, 320, 100, 121], acik=a, imza=(t,), aile='cek')


def cek_ileri(rng):
    t = r(rng, 10_000, 150_000)
    m = (f'{sir(rng)}, ticari mal satışı karşılığında aldığı {tl(t)} tutarındaki ileri tarihli müşteri çekini 101 Alınan Çekler hesabına kaydetmiştir. '
         f'Bilanço tarihi itibarıyla çekin vadesi gelmemiştir.')
    k = K([(121, t)], [(101, t)])
    y = [k.ters(), K([(103, t)], [(101, t)]), K([(101, t)], [(103, t)]), K([(120, t)], [(101, t)]), K([(121, t)], [(120, t)])]
    a = 'Alacak niteliğindeki ileri tarihli çekler bilanço tarihinde senet hükmünde değerlendirilir ve 121 Alacak Senetleri hesabına aktarılır.'
    return S('cek_ileri', 'Çekler', m, k, y, cel=[103, 120, 102, 122], acik=a, c='2026/1', imza=(t,), aile='cek',
             soru_kayit='Bilanço tarihinde bu çekle ilgili yapılması gereken kayıt aşağıdakilerden hangisidir?')


def mevduat_faiz(rng):
    F = r(rng, 4_000, 60_000, 1_000)
    st = rng.choice([0.10, 0.15, 0.20])
    vg = F * st
    net = F - vg
    m = (f'{sir(rng)}, vadeli mevduat hesabının vadesi dolmuş; {tl(F)} brüt faiz tahakkuk etmiş ve bu tutardan {yuzde(st)} oranında '
         f'gelir vergisi kesintisi (stopaj) yapılarak kalan tutar vadesiz hesaba aktarılmıştır. İşlem tek kayıtla muhasebeleştirilecektir.')
    k = K([(102, net), (193, vg)], [(642, F)])
    y = [K([(102, F)], [(642, F)]), K([(102, net), (360, vg)], [(642, F)]), K([(102, net), (770, vg)], [(642, F)]),
         K([(102, net), (193, vg)], [(649, F)]), K([(102, net), (191, vg)], [(642, F)]), K([(102, net)], [(642, net)])]
    a = 'Faiz geliri brüt tutar üzerinden 642 Faiz Gelirleri hesabına alacak yazılır; kesilen stopaj, mahsup edilecek bir vergi olduğundan 193 Peşin Ödenen Vergiler ve Fonlar hesabına borç kaydedilir.'
    return S('mevduat_faiz', 'Bankalar ve mevduat', m, k, y, cel=[360, 649, 191, 181, 770], acik=a, c='2026/2',
             hesap=[('Bankalar hesabına kaç TL borç kaydedilir?', net, [F, vg, F + vg, net - vg], f'Net tutar = {tl(F)} − {tl(F)} × {yuzde(st)} = {tl(net)}. ' + a),
                    ('Peşin Ödenen Vergiler ve Fonlar hesabına kaç TL borç kaydedilir?', vg, [F, net, vg * 2, F * 0.2 if st != 0.2 else F * 0.1], a)],
             imza=(F, st), aile='mevduat')


def mevduat_tahakkuk(rng):
    for _ in range(50):
        P = r(rng, 100_000, 900_000, 50_000)
        o = rng.choice([0.36, 0.40, 0.45, 0.48, 0.50, 0.42])
        n = rng.choice([30, 36, 40, 45, 60, 72, 75, 90])
        T = P * o * n / 360
        if abs(T - round(T)) < 1e-6 and T % 10 == 0:
            break
    else:
        return None
    vade = rng.choice([n + 30, n + 60, n + 92])
    m = (f'{sir(rng)}, {tl(P)} tutarındaki {vade} gün vadeli mevduat hesabı için yıllık {yuzde(o)} faiz almaktadır. '
         f'31 Aralık itibarıyla mevduat hesabı açılalı {n} gün olmuş; vadeye kalan süre izleyen yıla sarkmaktadır. '
         f'Dönem sonunda bu döneme ait faiz geliri kayıtlara alınacaktır (yıl 360 gün kabul edilecektir).')
    k = K([(181, T)], [(642, T)])
    y = [K([(102, T)], [(642, T)]), K([(180, T)], [(642, T)]), k.ters(), K([(181, T)], [(649, T)]), K([(181, T)], [(647, T)]), K([(181, P * o)], [(642, P * o)])]
    a = f'Tahakkuk eden faiz = {tl(P)} × {yuzde(o)} × {n}/360 = {tl(T)}. Henüz tahsil edilmeyen ancak döneme ait faiz 181 Gelir Tahakkukları hesabına borç, 642 Faiz Gelirleri hesabına alacak yazılır.'
    return S('mevduat_tahakkuk', 'Bankalar ve mevduat', m, k, y, cel=[102, 180, 649, 647, 380], acik=a, c='2026/1',
             hesap=[('Dönem sonunda kaydedilecek faiz geliri kaç TL\'dir?', T, [P * o, P * o * n / 365, T * 2, P * o / 12, P * o * vade / 360], a)],
             imza=(P, o, n), aile='mevduat')


def hisse_alim(rng):
    N = rng.choice([1_000, 2_000, 2_500, 4_000, 5_000, 8_000, 10_000])
    p = rng.choice([1, 2, 3, 5])
    f = p + rng.choice([1, 2, 3, 4, 6])
    tut, nom = N * f, N * p
    m = (f'{sir(rng)}, kısa vadede alım satım amacıyla nominal değeri {tl(p)} olan {sayi(N)} adet hisse senedini, banka aracılığıyla '
         f'adet başına {tl(f)} ödeyerek satın almıştır (alım masrafı yoktur).')
    k = K([(110, tut)], [(102, tut)])
    y = [K([(110, nom)], [(102, nom)]), K([(110, nom), (655, tut - nom)], [(102, tut)]), K([(242, tut)], [(102, tut)]), K([(110, tut)], [(500, tut)]), k.ters(),
         K([(110, tut)], [(102, nom), (520, tut - nom)])]
    a = f'Hisse senetleri alış (maliyet) bedeli ile kaydedilir: {sayi(N)} × {tl(f)} = {tl(tut)}. Nominal değer ile alış bedeli arasındaki fark ayrıca kaydedilmez.'
    return S('hisse_alim', 'Menkul kıymetler', m, k, y, cel=[242, 520, 500, 645, 240], acik=a, c='2026/1',
             hesap=[('Hisse Senetleri hesabına kaç TL borç kaydedilir?', tut, [nom, tut - nom, tut + nom, N * (f + 1)], a)],
             yasak_bicim=('kullanilmaz',), imza=(N, p, f), aile='hisse')


def hisse_satis(rng):
    N = rng.choice([1_000, 2_000, 3_000, 4_000, 5_000])
    c = rng.choice([8, 10, 12, 15, 20])
    sf = c + rng.choice([-4, -3, -2, 2, 3, 5])
    C, Sv = N * c, N * sf
    m = (f'{sir(rng)}, alış bedeli {tl(C)} olan {sayi(N)} adet hisse senedini borsada adedi {tl(sf)} fiyatla satmış ve bedeli banka hesabına geçmiştir. '
         f'Hisse senetleri için daha önce değer düşüklüğü karşılığı ayrılmamıştır (satış masrafı yoktur).')
    if Sv > C:
        k = K([(102, Sv)], [(110, C), (645, Sv - C)])
        y = [K([(102, Sv)], [(110, Sv)]), K([(102, Sv)], [(110, C), (649, Sv - C)]), K([(102, Sv)], [(110, C), (642, Sv - C)]),
             K([(102, Sv), (655, Sv - C)], [(110, Sv + (Sv - C) * 2 - (Sv - C))]), K([(102, Sv)], [(110, C), (646, Sv - C)])]
        a = f'Satış kârı = {tl(Sv)} − {tl(C)} = {tl(Sv - C)}; 645 Menkul Kıymet Satış Kârları hesabına alacak yazılır.'
    else:
        k = K([(102, Sv), (655, C - Sv)], [(110, C)])
        y = [K([(102, Sv)], [(110, Sv)]), K([(102, Sv), (659, C - Sv)], [(110, C)]), K([(102, Sv), (654, C - Sv)], [(110, C)]),
             K([(102, Sv)], [(110, C - (C - Sv) * 2), (645, (C - Sv))]) if C - 2 * (C - Sv) > 0 else K([(102, Sv), (689, C - Sv)], [(110, C)]),
             K([(102, Sv), (656, C - Sv)], [(110, C)])]
        a = f'Satış zararı = {tl(C)} − {tl(Sv)} = {tl(C - Sv)}; 655 Menkul Kıymet Satış Zararları hesabına borç yazılır.'
    y = [x for x in y if x.dengeli()]
    return S('hisse_satis', 'Menkul kıymetler', m, k, y, cel=[119, 644, 649, 642, 654], acik=a,
             hesap=[('Bu satıştan doğan kâr ya da zarar tutarı kaç TL\'dir?', abs(Sv - C), [Sv, C, abs(Sv - C) * 2, abs(Sv - C) / 2], a)],
             imza=(N, c, sf), aile='hisse')


def hisse_karsilik_satis(rng):
    for _ in range(40):
        N = rng.choice([1_000, 2_000, 2_500, 4_000, 5_000])
        c = rng.choice([12, 15, 20, 24, 30])
        dus = rng.choice([2, 3, 4, 5, 6])
        C, Kr = N * c, N * dus
        sf = c - dus + rng.choice([-2, -1, 0, 1, 2, 3])
        Sv = N * sf
        if sf > 0 and Sv != C:
            break
    dd = C - Kr
    m = (f'{sir(rng)}, alış bedeli {tl(C)} olan ve önceki dönemde {tl(Kr)} değer düşüklüğü karşılığı ayrılan hisse senetlerinin tamamını {tl(Sv)} '
         f'bedelle satmış, tutar banka hesabına geçmiştir.')
    yi = [(644, 'A', Kr)]
    if Sv > dd:
        k = K([(102, Sv), (119, Kr)], [(110, C), (645, Sv - dd)])
        a = f'Kayıtlı değer = {tl(C)} − {tl(Kr)} = {tl(dd)}; satış kârı = {tl(Sv)} − {tl(dd)} = {tl(Sv - dd)}. Karşılık hesabı (119) borçlandırılarak kapatılır.'
        y = [K([(102, Sv)], [(110, Sv)]), K([(102, Sv), (119, Kr)], [(110, Sv + Kr)]), K([(102, Sv), (654, Kr)], [(110, C), (645, Sv - dd)]),
             K([(102, Sv)], [(110, dd), (645, Sv - dd)]), K([(102, Sv), (119, Kr)], [(110, C), (649, Sv - dd)])]
        if Sv > C:
            yi.append((645, 'A', Sv - C))
        else:
            yi.append((655, 'B', C - Sv))
    elif Sv < dd:
        k = K([(102, Sv), (119, Kr), (655, dd - Sv)], [(110, C)])
        a = f'Kayıtlı değer = {tl(C)} − {tl(Kr)} = {tl(dd)}; satış zararı = {tl(dd)} − {tl(Sv)} = {tl(dd - Sv)}. Karşılık hesabı (119) borçlandırılarak kapatılır.'
        y = [K([(102, Sv), (655, C - Sv)], [(110, C)]), K([(102, Sv), (119, Kr), (654, dd - Sv)], [(110, C)]), K([(102, Sv), (119, Kr), (659, dd - Sv)], [(110, C)]),
             K([(102, Sv), (655, dd - Sv)], [(110, dd)]), K([(102, Sv), (119, Kr)], [(110, Sv + Kr)])]
        yi.append((655, 'B', C - Sv))
    else:
        k = K([(102, Sv), (119, Kr)], [(110, C)])
        a = f'Satış bedeli, kayıtlı değere ({tl(C)} − {tl(Kr)} = {tl(dd)}) eşittir; kâr ya da zarar doğmaz ve karşılık hesabı kapatılır.'
        y = [K([(102, Sv), (655, Kr)], [(110, C)]), K([(102, Sv)], [(110, Sv)]), K([(102, Sv), (654, Kr)], [(110, C)]), K([(102, C)], [(110, C)]),
             K([(102, Sv), (119, Kr)], [(110, Sv), (645, Kr)])]
    y = [x for x in y if x.dengeli()]
    return S('hisse_karsilik_satis', 'Menkul kıymetler', m, k, y, cel=[644, 654, 649, 659, 242], acik=a, c='2026/1',
             hesap=[('Bu satışın kâr veya zarara etkisi kaç TL\'dir?', abs(Sv - dd), [abs(Sv - C), Kr, abs(Sv - C) + Kr, Sv], a)] if Sv != dd else [],
             yasak_ifade=yi, imza=(N, c, dus, sf), aile='hisse')


def hisse_karsilik_ayir(rng):
    N = rng.choice([1_000, 2_000, 3_000, 5_000])
    c = rng.choice([10, 12, 15, 18, 20, 25])
    p = c - rng.choice([2, 3, 4, 5])
    C, P = N * c, N * p
    m = (f'{sir(rng)}, alış bedeli {tl(C)} olan {sayi(N)} adet hisse senedinin dönem sonundaki borsa değeri adet başına {tl(p)} olarak belirlenmiş '
         f've değer düşüklüğü için karşılık ayrılmasına karar verilmiştir.')
    k = K([(654, C - P)], [(119, C - P)])
    y = [K([(655, C - P)], [(110, C - P)]), K([(654, C - P)], [(110, C - P)]), k.ters(), K([(657, C - P)], [(119, C - P)]), K([(689, C - P)], [(119, C - P)]),
         K([(654, P)], [(119, P)])]
    a = f'Karşılık = {tl(C)} − {sayi(N)} × {tl(p)} = {tl(C - P)}. 654 Karşılık Giderleri borç, 119 Menkul Kıymetler Değer Düşüklüğü Karşılığı (−) alacak.'
    return S('hisse_karsilik_ayir', 'Menkul kıymetler', m, k, y, cel=[655, 110, 657, 644], acik=a,
             hesap=[('Ayrılacak karşılık tutarı kaç TL\'dir?', C - P, [P, C, (C - P) * 2, N * (c - p - 1)], a)], imza=(N, c, p), aile='hisse')


def bono_vade(rng):
    N = r(rng, 50_000, 400_000, 10_000)
    A = N - r(rng, 3_000, 30_000, 1_000)
    m = (f'{sir(rng)}, {tl(A)} ödeyerek satın aldığı nominal değeri {tl(N)} olan Hazine bonosunu vadesinde tahsil etmiş, tutar banka hesabına geçmiştir '
         f'(dönem sonu faiz tahakkuku yapılmamıştır; stopaj dikkate alınmayacaktır).')
    k = K([(102, N)], [(112, A), (642, N - A)])
    y = [K([(102, N)], [(112, N)]), K([(102, N)], [(112, A), (645, N - A)]), K([(102, N)], [(111, A), (642, N - A)]),
         K([(102, A)], [(112, A)]), K([(102, N)], [(112, A), (647, N - A)])]
    a = f'Bononun alış bedeli ({tl(A)}) ile nominal değeri arasındaki fark ({tl(N - A)}) faiz geliridir; 642 Faiz Gelirleri hesabına alacak yazılır. Kamu kesimi bonoları 112 hesabında izlenir.'
    return S('bono_vade', 'Menkul kıymetler', m, k, y, cel=[111, 645, 647, 181], acik=a,
             hesap=[('Bu işlemden doğan faiz geliri kaç TL\'dir?', N - A, [N, A, (N - A) * 2, (N - A) / 2], a)], imza=(N, A), aile='bono')


def doviz_degerleme(rng):
    X = rng.choice([2_000, 4_000, 5_000, 8_000, 10_000, 20_000])
    r0 = rng.choice([38, 40, 41, 42, 43])
    d = rng.choice([-2, -1, 1, 2, 3])
    r1 = r0 + d
    hes = rng.choice([100, 102])
    yer = 'kasasında' if hes == 100 else 'döviz tevdiat hesabında'
    m = (f'{sir(rng)}\'nin {yer} kayıtlı değeri {tl(X * r0)} olan {sayi(X)} ABD doları bulunmaktadır (kayıtlı kur {tl(r0)}). '
         f'Dönem sonu değerlemesinde esas alınacak kur {tl(r1)} olarak belirlenmiştir.')
    f = abs(d) * X
    if d > 0:
        k = K([(hes, f)], [(646, f)])
        y = [k.ters(), K([(hes, f)], [(649, f)]), K([(hes, X * r1)], [(646, X * r1)]), K([(hes, f)], [(642, f)]), K([(656, f)], [(hes, f)])]
        a = f'Kur farkı = {sayi(X)} × ({tl(r1)} − {tl(r0)}) = {tl(f)} artış; 646 Kambiyo Kârları hesabına alacak yazılır.'
    else:
        k = K([(656, f)], [(hes, f)])
        y = [k.ters(), K([(659, f)], [(hes, f)]), K([(656, X * r1)], [(hes, X * r1)]), K([(780, f)], [(hes, f)]), K([(hes, f)], [(646, f)])]
        a = f'Kur farkı = {sayi(X)} × ({tl(r0)} − {tl(r1)}) = {tl(f)} azalış; 656 Kambiyo Zararları hesabına borç yazılır.'
    return S('doviz_degerleme', 'Yabancı paralar', m, k, y, cel=[649, 659, 642, 780], acik=a,
             hesap=[('Değerleme sonucu kaydedilecek kur farkı kaç TL\'dir?', f, [X * r1, X * r0, f * 2, X], a)], imza=(X, r0, r1, hes))


def pos_satis(rng):
    t = r(rng, 5_000, 80_000)
    v = t * KDV
    if rng.random() < 0.6:
        m = f'{sir(rng)}, {tl(t)} + KDV tutarındaki ticari mal satışının bedelini müşterinin kredi kartıyla tahsil etmiştir; tutar banka tarafından 30 gün sonra hesaba aktarılacaktır {KDVT}.'
        k = K([(108, t + v)], [(600, t), (391, v)])
        y = [k.degis(108, 102), k.degis(108, 101), k.degis(108, 120), k.degis(391, 191), K([(108, t)], [(600, t)])]
        a = 'Kredi kartıyla yapılan satışlarda bankaca henüz hesaba geçirilmeyen tutarlar 108 Diğer Hazır Değerler hesabında izlenir.'
        return S('pos_satis', 'Kredi kartlı satışlar', m, k, y, cel=[102, 101, 120, 191], acik=a, imza=(t,), aile='pos')
    m = f'{sir(rng)}\'nin daha önce kredi kartıyla yaptığı {tl(t + v)} tutarındaki satış bedeli banka hesabına aktarılmıştır (komisyon kesintisi yoktur).'
    k = K([(102, t + v)], [(108, t + v)])
    y = [k.ters(), K([(102, t + v)], [(120, t + v)]), K([(102, t + v)], [(101, t + v)]), K([(102, t + v)], [(600, t + v)]), K([(100, t + v)], [(108, t + v)])]
    a = 'Bankaya aktarılan tutar 108 Diğer Hazır Değerler hesabından çıkarılarak 102 Bankalar hesabına alınır.'
    return S('pos_tahsil', 'Kredi kartlı satışlar', m, k, y, cel=[120, 101, 600, 100], acik=a, imza=(t,), aile='pos')


HAZIR = [('kasa_noksan', kasa_noksan, 1.4), ('kasa_fazla', kasa_fazla, 1.0), ('cek_alinan', cek_alinan, 0.8), ('cek_ciro', cek_ciro, 0.8),
         ('cek_tahsil', cek_tahsil, 0.6), ('cek_verilen', cek_verilen, 0.9), ('cek_ileri', cek_ileri, 0.8), ('mevduat_faiz', mevduat_faiz, 1.2),
         ('mevduat_tahakkuk', mevduat_tahakkuk, 1.1), ('hisse_alim', hisse_alim, 1.0), ('hisse_satis', hisse_satis, 1.0),
         ('hisse_karsilik_satis', hisse_karsilik_satis, 1.2), ('hisse_karsilik_ayir', hisse_karsilik_ayir, 0.9), ('bono_vade', bono_vade, 0.8),
         ('doviz_degerleme', doviz_degerleme, 1.0), ('pos_satis', pos_satis, 0.7)]


# ============================================================== TİCARİ ALACAKLAR
def veresiye_satis(rng):
    t = r(rng, 10_000, 150_000)
    v = t * KDV
    senet = rng.random() < 0.4
    h = 121 if senet else 120
    m = f'{sir(rng)}, {tl(t)} + KDV tutarındaki ticari malı {"bono (senet) karşılığında" if senet else "veresiye"} satmıştır {KDVT}.'
    k = K([(h, t + v)], [(600, t), (391, v)])
    y = [k.degis(h, 120 if senet else 121), k.degis(391, 191), K([(h, t)], [(600, t)]), k.degis(600, 602), k.degis(h, 101), K([(h, t + v)], [(600, t + v)])]
    a = f'Satış bedeli 600 Yurtiçi Satışlar, KDV 391 Hesaplanan KDV hesabına alacak; toplam alacak {hs(h)} hesabına borç yazılır.'
    return S('veresiye_satis', 'Alıcılar ve satışlar', m, k, y, cel=[191, 602, 101, 153, 621], acik=a,
             hesap=[(f'{HESAP[h]} hesabına kaç TL borç kaydedilir?', t + v, [t, v, t - v, t * 1.18], a)], imza=(t, senet), aile='satis')


def senet_yenileme(rng):
    N = r(rng, 3_000, 60_000, 500)
    f = rng.choice([150, 200, 250, 300, 400, 500, 600, 750, 1_000])
    m = (f'{sir(rng)}, vadesi gelen {tl(N)} tutarındaki alacak senedini müşterinin talebi üzerine {tl(N + f)} tutarında yeni bir senetle yenilemiştir. '
         f'Aradaki fark faizdir (KDV dikkate alınmayacaktır).')
    k = K([(121, N + f)], [(121, N), (642, f)])
    y = [K([(121, N + f)], [(121, N), (647, f)]), K([(121, N), (780, f)], [(121, N + f)]), K([(121, N + f)], [(120, N), (642, f)]),
         K([(102, f)], [(642, f)]), K([(121, N + f)], [(121, N), (649, f)]), K([(121, N + f)], [(121, N), (643, f)])]
    a = 'Eski senet kapatılır (121 alacak), yeni senet alınır (121 borç); vade farkı niteliğindeki tutar 642 Faiz Gelirleri hesabına alacak yazılır.'
    return S('senet_yenileme', 'Alacak senetleri', m, k, y, cel=[647, 780, 120, 102, 649], acik=a, c='2026/1', imza=(N, f), aile='senet')


def senet_iskonto(rng):
    N = r(rng, 20_000, 200_000, 5_000)
    i = r(rng, 800, 12_000, 100)
    m = f'{sir(rng)}, portföyündeki {tl(N)} nominal değerli alacak senedini vadesinden önce bankaya iskonto ettirmiş; banka {tl(i)} iskonto faizi keserek kalanı hesaba aktarmıştır.'
    k = K([(102, N - i), (780, i)], [(121, N)])
    y = [K([(102, N)], [(121, N)]), K([(102, N - i), (657, i)], [(121, N)]), K([(102, N - i), (780, i)], [(101, N)]), K([(102, N - i)], [(121, N - i)]),
         K([(102, N - i), (122, i)], [(121, N)]), K([(102, N), (780, i)], [(121, N), (642, i)])]
    a = 'Senet portföyden çıkar (121 alacak); bankanın kestiği iskonto faizi finansman gideridir (780), kalan tutar bankaya geçer.'
    return S('senet_iskonto', 'Alacak senetleri', m, k, y, cel=[657, 122, 101, 642], acik=a,
             hesap=[('Bankalar hesabına kaç TL borç kaydedilir?', N - i, [N, N + i, i, N - 2 * i], a)], imza=(N, i), aile='senet')


def senet_ciro(rng):
    N = r(rng, 5_000, 90_000)
    m = f'{sir(rng)}, portföyündeki {tl(N)} tutarındaki müşteri senedini satıcıya olan borcuna karşılık ciro etmiştir.'
    k = K([(320, N)], [(121, N)])
    y = [k.ters(), K([(321, N)], [(121, N)]), K([(320, N)], [(101, N)]), K([(320, N)], [(321, N)]), K([(121, N)], [(120, N)])]
    a = 'Ciro edilen senet portföyden çıkar (121 alacak) ve satıcıya olan borç azalır (320 borç). 321 Borç Senetleri yalnızca işletmenin kendi düzenlediği senetler içindir.'
    return S('senet_ciro', 'Alacak senetleri', m, k, y, cel=[321, 101, 103, 120], acik=a, imza=(N,), aile='senet',
             islem='Müşteri senedinin satıcıya borca karşılık ciro edilmesi',
             islem_cel=['Satıcıya işletme adına borç senedi verilmesi', 'Müşteri senedinin bankaca tahsil edilmesi', 'Müşteri çekinin satıcıya ciro edilmesi',
                        'Müşteriden senet alınması', 'Alacak senedinin iskontoya verilmesi'])


def _reeskont_veri(rng):
    secenek = [(40, 90), (30, 120), (36, 100), (24, 150), (45, 80), (60, 60), (50, 72), (40, 100), (50, 80), (20, 200), (45, 100), (50, 90), (30, 150), (50, 180)]
    o, n = rng.choice(secenek)
    pay = o * n
    bolen = 36000 + pay
    for _ in range(50):
        N = r(rng, 20_000, 400_000, 1_000)
        R = N * pay / bolen
        if abs(R - round(R)) < 1e-6:
            return N, o, n, round(R)
    return None


def reeskont_alacak(rng):
    v = _reeskont_veri(rng)
    if not v:
        return None
    N, o, n, R = v
    D = N * o * n / 36000
    m = (f'{sir(rng)}\'nin dönem sonunda portföyünde {tl(N)} nominal değerli bir alacak senedi bulunmaktadır. Senedin vadesine {n} gün vardır. '
         f'Yıllık iskonto oranı {yuzde(o / 100)} olup reeskont iç iskonto yöntemiyle hesaplanacaktır (yıl 360 gün).')
    k = K([(657, R)], [(122, R)])
    y = [k.ters(), K([(657, R)], [(121, R)]), K([(780, R)], [(122, R)]), K([(122, R)], [(647, R)]), K([(657, round(D, 2))], [(122, round(D, 2))])]
    a = f'İç iskonto: N × n × o / (36.000 + n × o) = {tl(N)} × {n} × {o} / (36.000 + {sayi(n * o)}) = {tl(R)}. Alacak senedi reeskontu gider (657) ve aktifi düzenleyici 122 hesabıyla kaydedilir.'
    return S('reeskont_alacak', 'Reeskont', m, k, y, cel=[647, 121, 780, 322], acik=a,
             hesap=[('Ayrılması gereken reeskont tutarı kaç TL\'dir?', R, [round(D, 2), N - R, R * 2, round(N * o * n / 36500, 2)], a)], imza=(N, o, n), aile='reeskont')


def reeskont_iptal(rng):
    R = r(rng, 1_000, 30_000, 100)
    m = f'{sir(rng)}, geçen dönem sonunda alacak senetleri için {tl(R)} reeskont ayırmıştır. Yeni dönemin başında bu reeskont iptal edilecektir.'
    k = K([(122, R)], [(647, R)])
    y = [k.ters(), K([(122, R)], [(657, R)]), K([(121, R)], [(647, R)]), K([(122, R)], [(642, R)]), K([(322, R)], [(647, R)])]
    a = 'Önceki dönemde ayrılan alacak senedi reeskontu yeni dönem başında ters kayıtla kapatılır: 122 borç, 647 Reeskont Faiz Gelirleri alacak.'
    return S('reeskont_iptal', 'Reeskont', m, k, y, cel=[657, 121, 642, 322], acik=a, imza=(R,), aile='reeskont',
             islem='Önceki dönemde ayrılan alacak senedi reeskontunun yeni dönem başında iptali',
             islem_cel=['Dönem sonunda alacak senetleri için reeskont ayrılması', 'Dönem sonunda borç senetleri için reeskont ayrılması',
                        'Borç senedi reeskontunun yeni dönem başında iptali', 'Alacak senedinin iskontoya verilmesi', 'Alacak senedinin vadesinde tahsili'])


def supheli_ayir(rng):
    t = r(rng, 6_000, 120_000)
    m = (f'{sir(rng)}, vadesinde ödenmeyen {tl(t)} tutarındaki alıcı alacağı için dava açmış ve alacak şüpheli hale gelmiştir. '
         f'Alacak önce şüpheli alacaklara aktarılmış, ardından tamamı için karşılık ayrılmıştır.')
    k = K([(654, t)], [(129, t)])
    ek = [K([(128, t)], [(120, t)])]
    y = [k.ters(), K([(654, t)], [(128, t)]), K([(689, t)], [(129, t)]), K([(657, t)], [(129, t)]), K([(128, t)], [(129, t)]), K([(659, t)], [(129, t)])]
    a = 'Önce 128 Şüpheli Ticari Alacaklar borç / 120 Alıcılar alacak; sonra karşılık için 654 Karşılık Giderleri borç / 129 Şüpheli Ticari Alacaklar Karşılığı (−) alacak.'
    return S('supheli_ayir', 'Şüpheli alacaklar', m, k, y, ek=ek, cel=[689, 657, 659, 644, 121], acik=a,
             soru_kayit='Karşılık ayrılmasına ilişkin yevmiye kaydı aşağıdakilerden hangisidir?', imza=(t,), aile='supheli')


def supheli_tahsil(rng):
    t = r(rng, 10_000, 120_000)
    th = r(rng, 2_000, t - 2_000, 1_000) if t > 4_000 else t // 2
    m = (f'{sir(rng)}, önceki dönemde tamamı için karşılık ayrılan {tl(t)} tutarındaki şüpheli alacağın {tl(th)} tutarındaki kısmını '
         f'bu dönem banka aracılığıyla tahsil etmiştir. Kalan kısmın tahsili için takip sürmektedir.')
    k = K([(129, th)], [(644, th)])
    ek = [K([(102, th)], [(128, th)])]
    y = [k.ters(), K([(129, th)], [(128, th)]), K([(129, th)], [(649, th)]), K([(129, t)], [(644, t)]), K([(102, th)], [(644, th)])]
    a = 'Tahsil edilen kısım 128 hesabından çıkarılır (102 borç / 128 alacak); bu kısma ait karşılık artık gereksizdir: 129 borç / 644 Konusu Kalmayan Karşılıklar alacak.'
    return S('supheli_tahsil', 'Şüpheli alacaklar', m, k, y, ek=ek, cel=[649, 654, 120, 671], acik=a,
             soru_kayit='Tahsil edilen kısma ait karşılıkla ilgili yapılması gereken kayıt aşağıdakilerden hangisidir?',
             hesap=[('Konusu Kalmayan Karşılıklar hesabına kaç TL alacak kaydedilir?', th, [t, t - th, th / 2, t + th], a)], imza=(t, th), aile='supheli')


def supheli_degersiz(rng):
    t = r(rng, 5_000, 90_000)
    m = f'{sir(rng)}, tamamı için karşılık ayrılmış {tl(t)} tutarındaki şüpheli ticari alacağın, mahkeme kararıyla tahsil imkânının kalmadığı kesinleşmiştir.'
    k = K([(129, t)], [(128, t)])
    y = [k.ters(), K([(654, t)], [(128, t)]), K([(689, t)], [(128, t)]), K([(129, t)], [(120, t)]), K([(129, t)], [(644, t)])]
    a = 'Değersiz hale gelen ve tamamı için karşılık ayrılmış şüpheli alacak, karşılık hesabıyla kapatılır: 129 borç / 128 alacak. Ayrıca gider kaydı yapılmaz.'
    return S('supheli_degersiz', 'Şüpheli alacaklar', m, k, y, cel=[654, 689, 644, 120], acik=a, imza=(t,), aile='supheli')


def satistan_iade(rng):
    t = r(rng, 2_000, 40_000)
    v = t * KDV
    m = f'{sir(rng)}\'nin veresiye sattığı ticari mallardan {tl(t)} + KDV tutarındaki kısmı kusurlu olduğu için müşteri tarafından iade edilmiştir {KDVT}.'
    k = K([(610, t), (391, v)], [(120, t + v)])
    y = [k.degis(610, 600), k.degis(391, 191), k.ters(), k.degis(610, 611), K([(610, t + v)], [(120, t + v)]), k.degis(120, 320)]
    a = 'Satıştan iadeler 610 Satıştan İadeler (−) hesabına borç yazılır; iadeye ait KDV 391 Hesaplanan KDV hesabının borcuna kaydedilerek düzeltilir.'
    return S('satistan_iade', 'Alıcılar ve satışlar', m, k, y, cel=[600, 611, 191, 153, 621], acik=a, imza=(t,), aile='satis')


def satis_iskonto(rng):
    t = r(rng, 1_000, 15_000, 500)
    v = t * KDV
    m = f'{sir(rng)}, ay içinde belirli bir hacmi aşan müşterisine fatura sonrası {tl(t)} + KDV ciro primi (iskonto) tanımış ve tutarı alıcının hesabından düşmüştür {KDVT}.'
    k = K([(611, t), (391, v)], [(120, t + v)])
    y = [k.degis(611, 610), k.degis(611, 760), k.degis(391, 191), K([(611, t + v)], [(120, t + v)]), k.ters()]
    a = 'Fatura sonrası tanınan satış iskontoları 611 Satış İskontoları (−) hesabına borç yazılır; ilgili KDV 391 hesabının borcuna kaydedilir.'
    return S('satis_iskonto', 'Alıcılar ve satışlar', m, k, y, cel=[610, 760, 191, 649], acik=a, imza=(t,), aile='satis')


def depozito_ambalaj(rng):
    t = r(rng, 3_000, 30_000, 500)
    m = (f'{sir(rng)}, satılan mallarla birlikte müşteriye gönderdiği ambalaj malzemeleri için {tl(t)} depozito almış ve bu tutarı alıcının hesabına borç olarak eklemiştir. '
         f'Ambalajlar hasarsız iade edilmiş ve depozito alıcının borcundan düşülmüştür.')
    k = K([(326, t)], [(120, t)])
    y = [K([(610, t)], [(157, t)]), K([(610, t)], [(120, t)]), K([(120, t)], [(326, t)]), K([(611, t)], [(120, t)]), K([(126, t)], [(120, t)])]
    a = 'Depozito alınırken 120 borç / 326 Alınan Depozito ve Teminatlar alacak kaydı yapılmıştı; ambalaj iade edilince bu kayıt ters çevrilir: 326 borç / 120 alacak.'
    return S('depozito_ambalaj', 'Depozito ve teminatlar', m, k, y, cel=[610, 157, 126, 611], acik=a, c='2026/1',
             soru_kayit='Ambalajların iadesine ilişkin yevmiye kaydı aşağıdakilerden hangisidir?', imza=(t,), aile='depozito')


def depozito_verilen(rng):
    t = r(rng, 10_000, 120_000)
    uzun = rng.random() < 0.4
    h = 226 if uzun else 126
    m = (f'{sir(rng)}, kiraladığı iş yeri için kiraya verene banka hesabından {tl(t)} depozito ödemiştir. '
         f'Depozito, kira sözleşmesinin {"üç yıl sonra" if uzun else "altı ay sonra"} sona ermesiyle iade edilecektir.')
    k = K([(h, t)], [(102, t)])
    y = [k.degis(h, 326), k.degis(h, 180), k.degis(h, 770), k.degis(h, 136), k.ters(), k.degis(h, 126 if uzun else 226)]
    a = f'Verilen depozitolar alacak niteliğindedir; vadesine göre {"uzun vadeli 226" if uzun else "kısa vadeli 126"} Verilen Depozito ve Teminatlar hesabına borç yazılır.'
    return S('depozito_verilen', 'Depozito ve teminatlar', m, k, y, cel=[326, 180, 770, 280], acik=a, imza=(t, uzun), aile='depozito')


def personel_avans(rng):
    t = r(rng, 2_000, 25_000, 500)
    if rng.random() < 0.5:
        m = f'{sir(rng)}, bir çalışanına maaşından mahsup edilmek üzere kasadan {tl(t)} avans vermiştir.'
        k = K([(196, t)], [(100, t)])
        y = [k.degis(196, 195), k.degis(196, 335), k.degis(196, 770), k.ters(), k.degis(196, 159)]
        a = 'Maaşa mahsuben personele verilen avanslar 196 Personel Avansları hesabına borç yazılır (iş için verilen avanslar ise 195 İş Avansları hesabında izlenir).'
        return S('personel_avans_1', 'Personel avansları', m, k, y, cel=[195, 335, 770, 159], acik=a, imza=(t,), aile='avans')
    m = f'{sir(rng)}, iş seyahatine çıkacak çalışanına harcamaları sonradan belgelendirilmek üzere kasadan {tl(t)} vermiştir.'
    k = K([(195, t)], [(100, t)])
    y = [k.degis(195, 196), k.degis(195, 770), k.degis(195, 335), k.ters(), k.degis(195, 259)]
    a = 'İşletme işleri için personele verilen ve sonradan belgeyle kapatılacak avanslar 195 İş Avansları hesabında izlenir.'
    return S('personel_avans_2', 'Personel avansları', m, k, y, cel=[196, 770, 335, 259], acik=a, imza=(t,), aile='avans')


def doviz_alacak(rng):
    X = rng.choice([5_000, 10_000, 12_000, 20_000, 25_000])
    r0 = rng.choice([38, 40, 41, 42])
    d = rng.choice([-2, -1, 1, 2, 3])
    r1 = r0 + d
    f = abs(d) * X
    m = (f'{sir(rng)}\'nin yurt dışındaki bir müşteriden {sayi(X)} avro tutarında alacağı vardır; alacak {tl(r0)} kurdan kayıtlıdır. '
         f'Dönem sonu değerleme kuru {tl(r1)}\'dir.')
    if d > 0:
        k = K([(120, f)], [(646, f)])
        y = [k.ters(), K([(120, f)], [(649, f)]), K([(120, X * r1)], [(646, X * r1)]), K([(120, f)], [(601, f)]), K([(656, f)], [(120, f)])]
        a = f'Kur artışı alacağı artırır: {sayi(X)} × {d} = {tl(f)}; 120 borç / 646 Kambiyo Kârları alacak.'
    else:
        k = K([(656, f)], [(120, f)])
        y = [k.ters(), K([(659, f)], [(120, f)]), K([(656, X * r1)], [(120, X * r1)]), K([(610, f)], [(120, f)]), K([(120, f)], [(646, f)])]
        a = f'Kur düşüşü alacağı azaltır: {sayi(X)} × {abs(d)} = {tl(f)}; 656 Kambiyo Zararları borç / 120 alacak.'
    return S('doviz_alacak', 'Alıcılar ve satışlar', m, k, y, cel=[649, 659, 601, 610], acik=a,
             hesap=[('Alacağın dönem sonundaki değerlenmiş tutarı kaç TL\'dir?', X * r1, [X * r0, f, X * r1 + f, X * (r1 + 1)], a)], imza=(X, r0, r1))


ALACAK = [('veresiye_satis', veresiye_satis, 1.0), ('senet_yenileme', senet_yenileme, 1.0), ('senet_iskonto', senet_iskonto, 0.8),
          ('senet_ciro', senet_ciro, 0.6), ('reeskont_alacak', reeskont_alacak, 1.2), ('reeskont_iptal', reeskont_iptal, 0.6),
          ('supheli_ayir', supheli_ayir, 1.0), ('supheli_tahsil', supheli_tahsil, 1.0), ('supheli_degersiz', supheli_degersiz, 0.8),
          ('satistan_iade', satistan_iade, 0.8), ('satis_iskonto', satis_iskonto, 0.6), ('depozito_ambalaj', depozito_ambalaj, 0.8),
          ('depozito_verilen', depozito_verilen, 0.6), ('personel_avans', personel_avans, 0.6), ('doviz_alacak', doviz_alacak, 0.7)]


# ============================================================== STOKLAR
def mal_alis(rng):
    t = r(rng, 10_000, 200_000)
    v = t * KDV
    od = rng.choice([(320, 'veresiye'), (321, 'bono (senet) vererek'), (103, 'kendi çekini vererek'), (102, 'bedelini bankadan havale ederek')])
    m = f'{sir(rng)}, {tl(t)} + KDV tutarındaki ticari malı {od[1]} satın almıştır {KDVT}.'
    k = K([(153, t), (191, v)], [(od[0], t + v)])
    y = [k.degis(191, 391), K([(153, t + v)], [(od[0], t + v)]), k.degis(153, 621), k.degis(od[0], 320 if od[0] != 320 else 321),
         k.degis(od[0], 101 if od[0] != 101 else 103), k.degis(153, 770)]
    a = f'Alınan ticari mal 153 Ticari Mallar, indirilebilecek KDV 191 İndirilecek KDV hesabına borç; ödeme aracı {hs(od[0])} hesabına alacak yazılır.'
    return S('mal_alis', 'Ticari mal alışları', m, k, y, cel=[391, 621, 600, 101], acik=a, imza=(t, od[0]), aile='alis')


def nakliye_alici(rng):
    t = r(rng, 1_000, 15_000, 500)
    v = t * KDV
    m = f'{sir(rng)}, satın aldığı ticari malların işletmeye taşınması için {tl(t)} + KDV nakliye bedelini nakliye firmasına kasadan ödemiştir; taşıma alıcıya aittir {KDVT}.'
    k = K([(153, t), (191, v)], [(100, t + v)])
    y = [k.degis(153, 760), k.degis(153, 770), K([(153, t + v)], [(100, t + v)]), k.degis(191, 391), k.degis(153, 320)]
    a = 'TMS 2 ve VUK uyarınca stokların işletmeye getirilmesi için katlanılan taşıma giderleri maliyete eklenir (153 borç).'
    return S('nakliye_alici', 'Ticari mal alışları', m, k, y, cel=[760, 770, 320, 391], acik=a,
             hesap=[('Ticari Mallar hesabına kaç TL borç kaydedilir?', t, [t + v, v, t - v, t * 2], a)], imza=(t,), aile='alis')


def nakliye_satici(rng):
    t = r(rng, 1_000, 12_000, 500)
    v = t * KDV
    m = (f'{sir(rng)}, kredili olarak satın aldığı ticari mallar için satıcıya ait olan {tl(t)} + KDV taşıma giderini satıcı adına nakliye firmasına '
         f'nakit olarak ödemiştir {KDVT}.')
    k = K([(320, t + v)], [(100, t + v)])
    y = [K([(320, t), (191, v)], [(100, t + v)]), K([(153, t), (191, v)], [(320, t + v)]), K([(153, t + v)], [(100, t + v)]),
         K([(770, t), (191, v)], [(100, t + v)]), K([(153, t), (191, v)], [(100, t + v)])]
    a = 'Taşıma satıcıya ait olduğundan maliyet unsuru değildir ve faturası işletme adına düzenlenmez; satıcı adına yapılan ödeme satıcıya olan borçtan düşülür: 320 borç / 100 alacak (toplam tutar).'
    return S('nakliye_satici', 'Ticari mal alışları', m, k, y, cel=[153, 191, 770, 760], acik=a, c='2026/1', imza=(t,), aile='alis')


def alis_iade(rng):
    t = r(rng, 2_000, 40_000)
    v = t * KDV
    m = f'{sir(rng)}, veresiye satın aldığı ticari mallardan {tl(t)} + KDV tutarındaki kısmı ayıplı olduğu için satıcıya iade etmiştir {KDVT}.'
    k = K([(320, t + v)], [(153, t), (191, v)])
    y = [K([(320, t + v)], [(610, t), (391, v)]), k.ters(), K([(320, t + v)], [(153, t + v)]), K([(320, t + v)], [(153, t), (391, v)]), K([(320, t + v)], [(621, t), (191, v)])]
    a = 'Alıştan iadelerde mal maliyeti düşülür (153 alacak), indirilecek KDV düzeltilir (191 alacak) ve satıcıya olan borç azalır (320 borç). 610 hesabı yalnızca satıştan iadeler içindir.'
    return S('alis_iade', 'Ticari mal alışları', m, k, y, cel=[610, 391, 621, 600], acik=a, imza=(t,), aile='alis')


def alis_iskonto(rng):
    B = r(rng, 2_000, 60_000, 100)
    i = rng.choice([50, 100, 120, 150, 200, 250, 300, 500, 600])
    if i * 1.2 >= B:
        return None
    m = (f'{sir(rng)}, satıcıya olan {tl(B)} tutarındaki borcunu vadesinden önce bankadan ödemiş; satıcı erken ödeme nedeniyle {tl(i)} + KDV '
         f'iskonto yapmıştır {KDVT}.')
    k = K([(320, B)], [(102, B - 1.2 * i), (153, i), (191, 0.2 * i)])
    y = [K([(320, B)], [(102, B - 1.2 * i), (649, i), (191, 0.2 * i)]), K([(320, B)], [(102, B - 1.2 * i), (611, i), (191, 0.2 * i)]),
         K([(320, B)], [(102, B - 1.2 * i), (153, 1.2 * i)]), K([(320, B)], [(102, B - 1.2 * i), (153, i), (391, 0.2 * i)]),
         K([(320, B)], [(102, B)]), K([(320, B)], [(102, B - 1.2 * i), (642, i), (191, 0.2 * i)])]
    a = 'Alış iskontosu malın maliyetini düşürür (153 alacak) ve indirilecek KDV düzeltilir (191 alacak); bankadan ödenen tutar borçtan iskonto ve KDV düşülerek bulunur.'
    return S('alis_iskonto', 'Ticari mal alışları', m, k, y, cel=[649, 611, 642, 391], acik=a, c='2026/2',
             hesap=[('Bankadan ödenen tutar kaç TL\'dir?', B - 1.2 * i, [B, B - i, B + 1.2 * i, B - 0.2 * i], a)], imza=(B, i), aile='alis')


def siparis_avansi(rng):
    A = r(rng, 5_000, 40_000)
    X = A + r(rng, 10_000, 100_000)
    v = X * KDV
    m = (f'{sir(rng)}, sipariş ettiği ticari mallar için satıcıya daha önce bankadan {tl(A)} avans ödemiştir. Mallar {tl(X)} + KDV faturayla teslim alınmış; '
         f'avans düşüldükten sonra kalan tutar satıcıya borçlanılmıştır {KDVT}.')
    k = K([(153, X), (191, v)], [(159, A), (320, X + v - A)])
    y = [K([(153, X), (191, v)], [(340, A), (320, X + v - A)]), K([(153, X), (191, v)], [(320, X + v)]), K([(153, X), (191, v)], [(102, A), (320, X + v - A)]),
         K([(153, X), (191, v)], [(259, A), (320, X + v - A)]), K([(153, X + v)], [(159, A), (320, X + v - A)])]
    a = 'Mal alımı için verilen avanslar 159 Verilen Sipariş Avansları hesabında izlenir; mal teslim alınınca 159 alacaklandırılarak kapatılır, kalan tutar satıcıya borç yazılır.'
    return S('siparis_avansi', 'Avanslar ve ithalat', m, k, y, cel=[340, 259, 102, 391], acik=a,
             hesap=[('Satıcılar hesabına kaç TL alacak kaydedilir?', X + v - A, [X - A, X + v, X + v + A, v - A if v > A else X + A], a)], imza=(A, X), aile='avans_stok')


def ithalat(rng):
    usd = rng.choice([5_000, 8_000, 10_000, 12_000, 20_000])
    kur = rng.choice([38, 40, 42])
    gv = r(rng, 4_000, 30_000, 500)
    nak = r(rng, 2_000, 15_000, 500)
    sig = r(rng, 500, 5_000, 250)
    kdv_g = rng.choice([0, 1]) and r(rng, 20_000, 120_000, 1_000)
    top = usd * kur + gv + nak + sig
    m = (f'{sir(rng)}, {sayi(usd)} ABD doları bedelli ticari malı ithal etmiştir. İthalat sırasında bedel {tl(kur)} kurdan ödenmiş; {tl(gv)} gümrük vergisi, '
         f'{tl(nak)} navlun ve {tl(sig)} sigorta gideri ödenmiştir' + (f'; ayrıca gümrükte {tl(kdv_g)} KDV ödenmiştir' if kdv_g else '') +
         '. Tüm ödemeler ithalat dosyasında toplanmış ve mallar teslim alınmıştır (kur farkı yoktur).')
    k = K([(153, top)], [(159, top)])
    y = [k.ters(), K([(153, usd * kur)], [(159, usd * kur)]), K([(153, top + (kdv_g or 0))], [(159, top + (kdv_g or 0))]) if kdv_g else K([(153, top - sig)], [(159, top - sig)]),
         K([(153, top)], [(320, top)]), K([(621, top)], [(159, top)])]
    a = f'İthalat maliyeti = mal bedeli {tl(usd * kur)} + gümrük vergisi {tl(gv)} + navlun {tl(nak)} + sigorta {tl(sig)} = {tl(top)}. ' \
        'İthalat giderleri 159 Verilen Sipariş Avansları hesabında (ithalat dosyası) toplanır, mal gelince 153 hesabına aktarılır. İndirilebilir KDV maliyete girmez.'
    return S('ithalat', 'Avanslar ve ithalat', m, k, y, cel=[320, 621, 191, 770], acik=a,
             hesap=[('İthal edilen ticari malların maliyeti kaç TL\'dir?', top, [usd * kur, usd * kur + gv, top + (kdv_g or nak), top - sig - nak], a)],
             soru_kayit='Malların teslim alınmasıyla ithalat dosyasının kapatılmasına ilişkin kayıt aşağıdakilerden hangisidir?',
             imza=(usd, kur, gv, nak, sig, kdv_g), aile='avans_stok')


def smm_surekli(rng):
    c = r(rng, 10_000, 120_000)
    t = c + r(rng, 3_000, 60_000)
    v = t * KDV
    m = (f'Sürekli envanter yöntemini uygulayan {sir(rng)}, maliyeti {tl(c)} olan ticari malları {tl(t)} + KDV bedelle veresiye satmıştır {KDVT}.')
    k = K([(621, c)], [(153, c)])
    ek = [K([(120, t + v)], [(600, t), (391, v)])]
    y = [K([(620, c)], [(153, c)]), k.ters(), K([(621, t)], [(153, t)]), K([(621, c)], [(600, c)]), K([(621, c)], [(152, c)])]
    a = 'Sürekli envanterde her satışta iki kayıt yapılır: satış (120 / 600, 391) ve satılan malın maliyeti (621 Satılan Ticari Mallar Maliyeti borç / 153 alacak, maliyet tutarı üzerinden).'
    return S('smm_surekli', 'Satış ve SMM', m, k, y, ek=ek, cel=[620, 152, 610, 191], acik=a,
             soru_kayit='Satılan malların maliyetine ilişkin kayıt aşağıdakilerden hangisidir?',
             hesap=[('Bu satıştan elde edilen brüt satış kârı kaç TL\'dir?', t - c, [t, t + v - c, c, t - c + v], f'Brüt satış kârı = {tl(t)} − {tl(c)} = {tl(t - c)}. KDV gelir değildir.')],
             imza=(c, t), aile='smm')


def aralikli_smm(rng):
    dbs = r(rng, 20_000, 150_000)
    al = r(rng, 100_000, 600_000)
    ai = r(rng, 2_000, 20_000)
    ais = r(rng, 1_000, 10_000)
    ag = r(rng, 1_000, 15_000)
    dss = r(rng, 20_000, 160_000)
    smm = dbs + al - ai - ais + ag - dss
    if smm <= 0:
        return None
    m = (f'Aralıklı envanter yöntemini uygulayan {sir(rng)}\'nin dönem verileri: dönem başı ticari mal stoku {tl(dbs)}, dönem içi alışlar {tl(al)}, '
         f'alıştan iadeler {tl(ai)}, alış iskontoları {tl(ais)}, alış giderleri (nakliye) {tl(ag)}; dönem sonu sayımında ticari mal stoku {tl(dss)} olarak belirlenmiştir.')
    k = K([(621, smm)], [(153, smm)])
    y = [K([(621, dbs + al - dss)], [(153, dbs + al - dss)]), k.ters(), K([(621, smm + ai + ais)], [(153, smm + ai + ais)]), K([(620, smm)], [(152, smm)]),
         K([(621, smm - ag)], [(153, smm - ag)])]
    a = f'SMM = DBS {tl(dbs)} + alışlar {tl(al)} − iadeler {tl(ai)} − iskontolar {tl(ais)} + alış giderleri {tl(ag)} − DSS {tl(dss)} = {tl(smm)}.'
    return S('aralikli_smm', 'Stok değerleme yöntemleri', m, k, y, cel=[620, 152, 600], acik=a, soru_kayit='Dönem sonunda SMM\'nin kaydı aşağıdakilerden hangisidir?',
             hesap=[('Satılan ticari mallar maliyeti kaç TL\'dir?', smm, [dbs + al - dss, smm + ai + ais, smm - ag, smm + 2 * ag, dbs + al + ag - dss], a)],
             yasak_bicim=('borc', 'alacak', 'kullanilmaz'), imza=(dbs, al, ai, ais, ag, dss), aile='smm')


def _hareketler(rng):
    q0 = rng.choice([200, 300, 400, 500, 600])
    p0 = rng.choice([10, 12, 15, 20, 25])
    p1 = p0 + rng.choice([2, 3, 5])
    p2 = p1 + rng.choice([2, 3, 5])
    a1 = rng.choice([400, 500, 600, 800, 1_000])
    a2 = rng.choice([500, 600, 800, 1_000, 1_200])
    s1 = rng.randrange(100, q0 + 1, 100)
    s2 = rng.randrange(100, q0 - s1 + a1 + 1, 100) if q0 - s1 + a1 >= 100 else 0
    s3 = rng.randrange(100, q0 - s1 - s2 + a1 + a2 + 1, 100)
    return q0, p0, a1, p1, s1, s2, a2, p2, s3


def fifo(rng):
    q0, p0, a1, p1, s1, s2, a2, p2, s3 = _hareketler(rng)
    gun = sorted(rng.sample(range(2, 28), 5))
    lots = [[q0, p0]]
    smm = 0

    def sat(n):
        nonlocal smm
        while n:
            al = min(n, lots[0][0])
            smm += al * lots[0][1]
            lots[0][0] -= al
            n -= al
            if lots[0][0] == 0:
                lots.pop(0)
    sat(s1)
    lots.append([a1, p1])
    sat(s2)
    lots.append([a2, p2])
    sat(s3)
    dss = sum(q * p for q, p in lots)
    toplam = q0 * p0 + a1 * p1 + a2 * p2
    satilan = s1 + s2 + s3
    ay = rng.choice(AY[:11])
    m = (f'{sir(rng)}\'nin {ay} ayı ticari mal hareketleri: ay başı stok {sayi(q0)} adet × {tl(p0)}; {gun[0]} {ay} satış {sayi(s1)} adet; '
         f'{gun[1]} {ay} alış {sayi(a1)} adet × {tl(p1)}; {gun[2]} {ay} satış {sayi(s2)} adet; {gun[3]} {ay} alış {sayi(a2)} adet × {tl(p2)}; '
         f'{gun[4]} {ay} satış {sayi(s3)} adet.' if s2 else
         f'{sir(rng)}\'nin {ay} ayı ticari mal hareketleri: ay başı stok {sayi(q0)} adet × {tl(p0)}; {gun[0]} {ay} satış {sayi(s1)} adet; '
         f'{gun[1]} {ay} alış {sayi(a1)} adet × {tl(p1)}; {gun[3]} {ay} alış {sayi(a2)} adet × {tl(p2)}; {gun[4]} {ay} satış {sayi(s3)} adet.')
    ort = toplam / (q0 + a1 + a2)
    lifo_benzeri = toplam - (q0 + a1 + a2 - satilan) * p0
    a = f'İlk giren ilk çıkar (FIFO) yönteminde satışlar önce en eski partiden karşılanır; satılan {sayi(satilan)} adedin maliyeti {tl(smm)}, dönem sonu stok {tl(dss)}.'
    return S('fifo', 'Stok değerleme yöntemleri', m, None, [], acik=a, c='2026/1', ref='TMS 2',
             hesap=[('İlk giren ilk çıkar (FIFO) yöntemine göre satılan malların maliyeti kaç TL\'dir?', smm,
                     [dss, round(ort * satilan), lifo_benzeri, satilan * p2, satilan * p1, toplam - smm + p0 * 10], a)] +
                   ([('İlk giren ilk çıkar (FIFO) yöntemine göre ay sonu stokun değeri kaç TL\'dir?', dss,
                      [smm, round(ort * (q0 + a1 + a2 - satilan)), (q0 + a1 + a2 - satilan) * p0, (q0 + a1 + a2 - satilan) * p1, dss + 1_000], a)] if dss > 0 else []),
             imza=(q0, p0, a1, p1, s1, s2, a2, p2, s3), aile='degerleme')


def agirlikli(rng):
    q0, p0, a1, p1, s1, s2, a2, p2, s3 = _hareketler(rng)
    toplam_q = q0 + a1 + a2
    toplam = q0 * p0 + a1 * p1 + a2 * p2
    if (toplam * 100) % toplam_q:
        return None
    ort = toplam / toplam_q
    satilan = s1 + s2 + s3
    smm = ort * satilan
    dss = toplam - smm
    m = (f'{sir(rng)}\'nin dönem içindeki ticari mal verileri: dönem başı stok {sayi(q0)} adet × {tl(p0)}, birinci alış {sayi(a1)} adet × {tl(p1)}, '
         f'ikinci alış {sayi(a2)} adet × {tl(p2)}. Dönem içinde toplam {sayi(satilan)} adet satılmıştır. İşletme dönemsel ağırlıklı ortalama maliyet yöntemini kullanmaktadır.')
    a = f'Ağırlıklı ortalama birim maliyet = {tl(toplam)} ÷ {sayi(toplam_q)} adet = {sayi(ort)} TL; SMM = {sayi(satilan)} × {sayi(ort)} = {tl(smm)}; dönem sonu stok = {tl(dss)}.'
    return S('agirlikli', 'Stok değerleme yöntemleri', m, None, [], acik=a, ref='TMS 2',
             hesap=[('Satılan malların maliyeti kaç TL\'dir?', smm, [dss, satilan * (p0 + p1 + p2) / 3, satilan * p1, satilan * p2, satilan * p0], a),
                    *([('Dönem sonu stokunun değeri kaç TL\'dir?', dss, [smm, (toplam_q - satilan) * p2, (toplam_q - satilan) * p0, (toplam_q - satilan) * p1], a)] if dss > 0 else []),
                    ('Ağırlıklı ortalama birim maliyet kaç TL\'dir?', ort, [(p0 + p1 + p2) / 3, p1, p2, ort + 1, ort - 1], a, 'TL')],
             imza=(q0, p0, a1, p1, a2, p2, satilan), aile='degerleme')


def hareketli(rng):
    q0 = rng.choice([100, 200, 400, 500])
    p0 = rng.choice([10, 20, 30])
    a1 = rng.choice([100, 300, 400, 500, 600])
    p1 = p0 + rng.choice([5, 10, 20])
    t1 = q0 * p0 + a1 * p1
    n1 = q0 + a1
    if (t1 * 100) % n1:
        return None
    o1 = t1 / n1
    s1 = rng.randrange(100, n1, 100)
    kal = n1 - s1
    smm1 = o1 * s1
    a2 = rng.choice([200, 300, 500])
    p2 = p1 + rng.choice([5, 10])
    t2 = kal * o1 + a2 * p2
    n2 = kal + a2
    if (round(t2 * 100)) % n2:
        return None
    o2 = t2 / n2
    s2 = rng.randrange(100, n2 + 1, 100)
    smm = smm1 + o2 * s2
    m = (f'{sir(rng)} hareketli ortalama maliyet yöntemini kullanmaktadır. Hareketler sırasıyla: dönem başı {sayi(q0)} adet × {tl(p0)}; alış {sayi(a1)} adet × {tl(p1)}; '
         f'satış {sayi(s1)} adet; alış {sayi(a2)} adet × {tl(p2)}; satış {sayi(s2)} adet.')
    a = (f'1. ortalama = ({sayi(q0 * p0)} + {sayi(a1 * p1)}) ÷ {sayi(n1)} = {sayi(o1)} TL; ilk satış maliyeti {tl(smm1)}. '
         f'2. ortalama = ({sayi(kal * o1)} + {sayi(a2 * p2)}) ÷ {sayi(n2)} = {sayi(o2)} TL; ikinci satış maliyeti {tl(o2 * s2)}. Toplam SMM = {tl(smm)}.')
    top_q = q0 + a1 + a2
    top_t = q0 * p0 + a1 * p1 + a2 * p2
    return S('hareketli', 'Stok değerleme yöntemleri', m, None, [], acik=a, ref='TMS 2',
             hesap=[('Satılan malların maliyeti kaç TL\'dir?', smm, [top_t / top_q * (s1 + s2), (s1 + s2) * p1, s1 * p0 + s2 * p1, smm1 + s2 * p2, smm + 1_000], a)],
             imza=(q0, p0, a1, p1, s1, a2, p2, s2), aile='degerleme')


def sayim_stok(rng):
    kay = r(rng, 20_000, 200_000)
    d = r(rng, 500, 8_000, 250)
    v = rng.choice(['noksan', 'fazla', 'fire'])
    s = sir(rng)
    if v == 'noksan':
        m = f'Sürekli envanter yöntemini uygulayan {s}\'nin kayıtlarında {tl(kay)} görünen ticari mallar, dönem sonu sayımında {tl(kay - d)} olarak bulunmuştur. Farkın nedeni araştırılmaktadır.'
        k = K([(197, d)], [(153, d)])
        y = [K([(153, d)], [(397, d)]), K([(621, d)], [(153, d)]), K([(689, d)], [(153, d)]), k.ters(), K([(197, kay - d)], [(153, kay - d)])]
        a = 'Nedeni araştırılan stok noksanı 197 Sayım ve Tesellüm Noksanları hesabına borç, 153 Ticari Mallar hesabına alacak yazılır.'
        return S('sayim_noksan', 'Sayım farkları ve fire', m, k, y, cel=[397, 621, 689, 659], acik=a, c='2026/2', imza=(kay, d), aile='sayim')
    if v == 'fazla':
        m = f'Sürekli envanter yöntemini uygulayan {s}\'nin kayıtlarında {tl(kay)} görünen ticari mallar, sayımda {tl(kay + d)} olarak bulunmuştur. Farkın nedeni araştırılmaktadır.'
        k = K([(153, d)], [(397, d)])
        y = [k.ters(), K([(197, d)], [(153, d)]), K([(153, d)], [(679, d)]), K([(153, d)], [(621, d)]), K([(153, d)], [(600, d)])]
        a = 'Nedeni araştırılan stok fazlası 153 borç / 397 Sayım ve Tesellüm Fazlaları alacak olarak kaydedilir.'
        return S('sayim_fazla', 'Sayım farkları ve fire', m, k, y, cel=[197, 679, 621, 600], acik=a, imza=(kay, d), aile='sayim')
    m = (f'Sürekli envanter yöntemini uygulayan {s}\'de Ticari Mallar hesabının borç kalanı {tl(kay)} iken sayımda {tl(kay - d)} tutarında mal bulunmuştur. '
         f'Farkın normal fireden kaynaklandığı belirlenmiştir.')
    k = K([(621, d)], [(153, d)])
    y = [K([(153, d)], [(621, d)]), K([(689, d)], [(153, d)]), K([(197, d)], [(153, d)]), K([(153, d)], [(397, d)]), K([(659, d)], [(153, d)])]
    a = 'Normal fire satılan malın maliyetinin bir unsurudur; 621 Satılan Ticari Mallar Maliyeti borç / 153 Ticari Mallar alacak.'
    return S('fire', 'Sayım farkları ve fire', m, k, y, cel=[689, 197, 397, 659], acik=a, c='2026/1', imza=(kay, d), aile='sayim')


def ngd(rng):
    C = r(rng, 20_000, 200_000)
    P = C + rng.choice([-1, 1]) * r(rng, 1_000, 20_000) + rng.choice([0, 5_000])
    g = r(rng, 2_000, 15_000)
    n = P - g
    s = sir(rng)
    m = (f'{s}\'nin elindeki ticari malların maliyeti {tl(C)}\'dir. Dönem sonunda bu malların tahmini satış fiyatı {tl(P)}, satışı gerçekleştirmek için '
         f'katlanılacak tahmini satış giderleri ise {tl(g)}\'dir.')
    if n < C:
        k = K([(654, C - n)], [(158, C - n)])
        y = [k.ters(), K([(654, C - n)], [(153, C - n)]), K([(689, C - n)], [(158, C - n)]), K([(654, C - P if C > P else g)], [(158, C - P if C > P else g)]),
             K([(621, C - n)], [(153, C - n)])]
        a = f'Net gerçekleşebilir değer = {tl(P)} − {tl(g)} = {tl(n)} < maliyet {tl(C)}; stoklar düşük olanla ölçülür. Değer düşüklüğü {tl(C - n)} için 654 Karşılık Giderleri / 158 Stok Değer Düşüklüğü Karşılığı (−) kaydı yapılır.'
        h = [('TMS 2\'ye göre ayrılması gereken stok değer düşüklüğü karşılığı kaç TL\'dir?', C - n, [abs(C - P) if C != P else g * 2, g, C - n + g, n], a)]
        return S('ngd', 'Stok değer düşüklüğü (TMS 2)', m, k, y, cel=[153, 689, 621, 644], acik=a, c='2026/1', ref='TMS 2', hesap=h, imza=(C, P, g), aile='ngd')
    a = f'Net gerçekleşebilir değer = {tl(P)} − {tl(g)} = {tl(n)} ≥ maliyet {tl(C)}; değer düşüklüğü yoktur, stoklar maliyetle ölçülür.'
    return S('ngd_yok', 'Stok değer düşüklüğü (TMS 2)', m, None, [], acik=a, ref='TMS 2',
             hesap=[('TMS 2\'ye göre dönem sonunda stoklar finansal durum tablosunda kaç TL ile gösterilir?', C, [n, P, C - g, P + g], a)], imza=(C, P, g), aile='ngd')


def ngd_iptal(rng):
    K0 = r(rng, 3_000, 20_000, 500)
    art = r(rng, 1_000, K0 + 5_000, 500)
    iptal = min(K0, art)
    m = (f'{sir(rng)}, geçen dönem ticari malları için {tl(K0)} stok değer düşüklüğü karşılığı ayırmıştır. Mallar henüz satılmamıştır; bu dönem net gerçekleşebilir değer '
         f'{tl(art)} artmıştır (yeni değer maliyeti aşmamaktadır).' if art <= K0 else
         f'{sir(rng)}, geçen dönem ticari malları için {tl(K0)} stok değer düşüklüğü karşılığı ayırmıştır. Mallar henüz satılmamıştır; bu dönem net gerçekleşebilir değer, maliyetin üzerine çıkacak kadar artmıştır.')
    k = K([(158, iptal)], [(644, iptal)])
    y = [k.ters(), K([(153, iptal)], [(644, iptal)]), K([(158, iptal)], [(649, iptal)]), K([(158, iptal)], [(153, iptal)]), K([(158, art + K0)], [(644, art + K0)])]
    a = f'TMS 2: net gerçekleşebilir değerdeki artış, ayrılan karşılık tutarıyla sınırlı olarak iptal edilir ({tl(iptal)}); 158 borç / 644 Konusu Kalmayan Karşılıklar alacak.'
    return S('ngd_iptal', 'Stok değer düşüklüğü (TMS 2)', m, k, y, cel=[153, 649, 654, 621], acik=a, ref='TMS 2',
             hesap=[('İptal edilecek karşılık tutarı kaç TL\'dir?', iptal, [K0 + art, abs(art - K0) or K0 / 2, art * 2 if art * 2 != iptal else K0 * 2, iptal / 2], a)],
             imza=(K0, art), aile='ngd')


def hasarli_satis(rng):
    M = r(rng, 10_000, 80_000)
    Kr = r(rng, 2_000, M - 4_000)
    P = M - Kr
    v = P * KDV
    m = (f'Sürekli envanter yöntemini uygulayan {sir(rng)}, yangından etkilenen ve maliyeti {tl(M)} olan ticari malları için geçen dönem {tl(Kr)} '
         f'stok değer düşüklüğü karşılığı ayırmıştır. Mallar bu dönem {tl(P)} + KDV bedelle peşin satılmış, bedeli kasaya girmiştir {KDVT}.')
    k = K([(621, M - Kr), (158, Kr)], [(153, M)])
    ek = [K([(100, P + v)], [(600, P), (391, v)])]
    y = [K([(621, M)], [(153, M)]), K([(621, M - Kr), (654, Kr)], [(153, M)]), K([(689, Kr), (621, M - Kr)], [(153, M)]), K([(621, M - Kr)], [(153, M - Kr)]),
         K([(621, M), (158, Kr)], [(153, M), (644, Kr)])]
    a = 'Satış kaydı: 100 / 600, 391. Maliyet kaydı: karşılık ayrılmış malın kayıtlı değeri (maliyet − karşılık) SMM\'ye aktarılır; karşılık hesabı kapatılır (158 borç). Ayrıca gider ya da olağandışı zarar kaydı gerekmez.'
    return S('hasarli_satis', 'Stok değer düşüklüğü (TMS 2)', m, k, y, ek=ek, cel=[689, 654, 644, 659, 197], acik=a, c='2026/2',
             soru_kayit='Satılan malların maliyetine ilişkin kayıt aşağıdakilerden hangisidir?', imza=(M, Kr), aile='ngd')


def kapasite(rng):
    N = rng.choice([10_000, 20_000, 25_000, 40_000, 50_000])
    oran = rng.choice([0.6, 0.7, 0.75, 0.8, 0.9])
    Q = int(N * oran)
    dm = rng.choice([8, 10, 12, 15])
    di = rng.choice([4, 5, 6])
    dg = rng.choice([2, 3, 4])
    F = N * rng.choice([2, 3, 4, 5])
    birim = dm + di + dg + F / N
    maliyet = Q * birim
    eksik = F - F / N * Q
    m = (f'{sir(rng)}\'nin normal üretim kapasitesi {sayi(N)} birimdir. Dönemde {sayi(Q)} birim üretilmiş ve tamamı satılmıştır. Birim başına direkt madde {tl(dm)}, '
         f'direkt işçilik {tl(di)}, değişken genel üretim gideri {tl(dg)}; dönemin sabit genel üretim giderleri {tl(F)}\'dir.')
    a = (f'TMS 2: sabit GÜG normal kapasiteye göre dağıtılır: {tl(F)} ÷ {sayi(N)} = {sayi(F / N)} TL/birim. Birim maliyet = {sayi(birim)} TL; '
         f'SMM = {sayi(Q)} × {sayi(birim)} = {tl(maliyet)}. Dağıtılamayan sabit GÜG ({tl(eksik)}) dönem gideri yazılır.')
    return S('kapasite', 'Satış ve SMM', m, None, [], acik=a, ref='TMS 2', c='2026/2',
             hesap=[('TMS 2\'ye göre satılan mamullerin maliyeti kaç TL\'dir?', maliyet, [Q * (dm + di + dg) + F, Q * (dm + di + dg), maliyet + eksik / 2, N * birim], a),
                    ('Mamul maliyetine dağıtılmayıp dönem gideri olarak kaydedilecek sabit genel üretim gideri kaç TL\'dir?', eksik, [F, F / N * Q, 0.5 * eksik, eksik * 2], a)],
             imza=(N, Q, dm, di, dg, F), aile='smm')


STOK = [('mal_alis', mal_alis, 0.9), ('nakliye_alici', nakliye_alici, 0.8), ('nakliye_satici', nakliye_satici, 1.0), ('alis_iade', alis_iade, 0.8),
        ('alis_iskonto', alis_iskonto, 1.1), ('siparis_avansi', siparis_avansi, 0.8), ('ithalat', ithalat, 0.8), ('smm_surekli', smm_surekli, 1.0),
        ('aralikli_smm', aralikli_smm, 1.1), ('fifo', fifo, 1.3), ('agirlikli', agirlikli, 1.0), ('hareketli', hareketli, 0.8),
        ('sayim_stok', sayim_stok, 1.3), ('ngd', ngd, 1.4), ('ngd_iptal', ngd_iptal, 0.7), ('hasarli_satis', hasarli_satis, 1.0), ('kapasite', kapasite, 1.0)]


# ============================================================== DURAN VARLIKLAR
def mdv_alim(rng):
    B = r(rng, 100_000, 900_000, 10_000)
    nak = r(rng, 2_000, 20_000, 500)
    mon = r(rng, 3_000, 30_000, 500)
    top = B + nak + mon
    m = (f'{sir(rng)}, üretimde kullanmak üzere {tl(B)} + KDV bedelle veresiye bir makine satın almıştır. Makinenin işletmeye taşınması için {tl(nak)} + KDV nakliye, '
         f'kurulumu için {tl(mon)} + KDV montaj bedeli kasadan ödenmiştir {KDVT}. Alış ve ödemeler tek kayıtla muhasebeleştirilecektir.')
    k = K([(253, top), (191, top * KDV)], [(320, B * 1.2), (100, (nak + mon) * 1.2)])
    y = [K([(253, B), (770, nak + mon), (191, top * KDV)], [(320, B * 1.2), (100, (nak + mon) * 1.2)]),
         K([(253, B), (730, nak + mon), (191, top * KDV)], [(320, B * 1.2), (100, (nak + mon) * 1.2)]),
         K([(253, top * 1.2)], [(320, B * 1.2), (100, (nak + mon) * 1.2)]), k.degis(253, 255), k.degis(191, 391), k.degis(253, 258)]
    a = f'TMS 16 ve VUK\'a göre maliyet bedeli; alış bedeli ile varlığı kullanıma hazır hale getirmek için katlanılan nakliye ve montaj giderlerini kapsar: {tl(B)} + {tl(nak)} + {tl(mon)} = {tl(top)}. İndirilebilir KDV maliyete girmez.'
    return S('mdv_alim', 'MDV edinimi', m, k, y, cel=[770, 730, 255, 258, 391], acik=a, ref='TMS 16',
             hesap=[('Makinenin maliyet bedeli kaç TL\'dir?', top, [B, B + nak, top * 1.2, B + mon], a)], imza=(B, nak, mon), aile='mdv')


def _ad_yer(rng):
    return rng.choice([(730, 'üretimde kullanılan'), (760, 'satış ve dağıtım faaliyetlerinde kullanılan'), (770, 'genel yönetim (merkez büro) faaliyetlerinde kullanılan')])


def amort_esit(rng):
    n = rng.choice([4, 5, 8, 10])
    C = r(rng, 40_000, 800_000, 40_000)
    A = C / n
    yer = _ad_yer(rng)
    hes = rng.choice([(253, 'makine'), (254, 'taşıt'), (255, 'demirbaş')])
    if yer[0] == 730 and hes[0] == 254:
        hes = (253, 'makine')
    m = f'{sir(rng)}, dönem başında {tl(C)} bedelle aldığı ve {yer[1]} {hes[1]} için normal (eşit tutarlı) amortisman ayıracaktır. Faydalı ömür {n} yıl, hurda değer yoktur.'
    digerleri = [x for x in (730, 760, 770) if x != yer[0]]
    k = K([(yer[0], A)], [(257, A)])
    y = [k.degis(yer[0], digerleri[0]), k.degis(yer[0], digerleri[1]), k.degis(257, 268), k.ters(), K([(yer[0], 2 * A)], [(257, 2 * A)]), K([(yer[0], A)], [(hes[0], A)])]
    a = f'Yıllık amortisman = {tl(C)} ÷ {n} = {tl(A)}. Gider, varlığın kullanıldığı faaliyete göre {hs(yer[0])} hesabına; karşılığı 257 Birikmiş Amortismanlar (−) hesabına yazılır.'
    return S('amort_esit', 'Amortisman', m, k, y, cel=digerleri + [268, hes[0], 654], acik=a, ref='TMS 16; VUK md. 315',
             hesap=[('Yıllık amortisman tutarı kaç TL\'dir?', A, [2 * A, C / (n + 1) if C % (n + 1) == 0 else A / 2, A * 1.5, C * 0.1 if n != 10 else C * 0.25], a)],
             imza=(n, C, yer[0], hes[0]), aile='amort')


def amort_azalan(rng):
    n = rng.choice([5, 8, 10])
    oran = min(2 / n, 0.5)
    C = r(rng, 100_000, 800_000, 25_000)
    y1 = C * oran
    y2 = (C - y1) * oran
    y3 = (C - y1 - y2) * oran
    yil = rng.choice([2, 3])
    dogru = y2 if yil == 2 else y3
    m = (f'{sir(rng)}, {tl(C)} maliyetli bir makine için azalan bakiyeler yöntemiyle amortisman ayırmaktadır. Faydalı ömür {n} yıldır '
         f'(normal amortisman oranı {yuzde(1 / n)}).')
    a = (f'Azalan bakiyeler oranı = normal oranın 2 katı = {yuzde(oran)} (%50\'yi aşamaz). 1. yıl: {tl(C)} × {yuzde(oran)} = {tl(y1)}; 2. yıl: {tl(C - y1)} × {yuzde(oran)} = {tl(y2)}; '
         f'3. yıl: {tl(C - y1 - y2)} × {yuzde(oran)} = {tl(y3)}.')
    h = [(f'{yil}. yıl ayrılacak amortisman tutarı kaç TL\'dir?', dogru, [y1, C / n, y2 if yil == 3 else y3, C * oran * (1 - oran) ** (yil) , (C - C / n * (yil - 1)) * oran], a),
         (f'{yil}. yılın sonunda birikmiş amortisman tutarı kaç TL\'dir?', y1 + y2 + (y3 if yil == 3 else 0),
          [C / n * yil, y1 * yil, y1 + y2 + y3 if yil == 2 else y1 + y2, C - (y1 + y2 + (y3 if yil == 3 else 0))], a)]
    return S('amort_azalan', 'Amortisman', m, None, [], acik=a, ref='VUK md. 315-316', hesap=h, imza=(n, C, yil), aile='amort')


def amort_uretim(rng):
    for _ in range(40):
        C = r(rng, 4_000, 400_000, 500)
        H = r(rng, 500, max(500, C // 5), 500)
        T = rng.choice([1_000, 2_000, 5_000, 10_000, 20_000, 100_000])
        u = T * rng.choice([0.1, 0.15, 0.2, 0.25, 0.3, 0.4])
        A = (C - H) * u / T
        if abs(A - round(A)) < 1e-9:
            break
    else:
        return None
    birim = rng.choice(['çalışma saati', 'kilometre', 'adet üretim'])
    m = (f'{sir(rng)}, {tl(C)} maliyetli bir cihaz için üretim miktarı (faaliyet) yöntemiyle amortisman ayırmaktadır. Cihazın tahmini hurda değeri {tl(H)}, '
         f'toplam kullanım kapasitesi {sayi(T)} {birim}dir. Cihaz bu dönem {sayi(u)} {birim} kullanılmıştır.')
    a = f'TMS 16 — üretim miktarı yöntemi: (maliyet − hurda değer) × dönem kullanımı ÷ toplam kapasite = ({tl(C)} − {tl(H)}) × {sayi(u)} ÷ {sayi(T)} = {tl(A)}.'
    return S('amort_uretim', 'Amortisman', m, None, [], acik=a, ref='TMS 16', c='2026/2',
             hesap=[('Bu dönem ayrılacak amortisman tutarı kaç TL\'dir?', A, [C * u / T, H * u / T + A, (C - H) / 5, A * 2, C * u / T - H], a)],
             imza=(C, H, T, u), aile='amort')


def amort_kalinti(rng):
    for _ in range(40):
        n = rng.choice([4, 5, 8, 10])
        C = r(rng, 50_000, 600_000, 10_000)
        R = r(rng, 5_000, C // 4, 5_000)
        A = (C - R) / n
        if abs(A - round(A)) < 1e-9:
            break
    else:
        return None
    m = f'{sir(rng)}, {tl(C)} maliyetli bir taşıtın faydalı ömrünü {n} yıl, kalıntı (hurda) değerini {tl(R)} olarak tahmin etmiştir. TMS 16\'ya göre doğrusal amortisman yöntemi uygulanacaktır.'
    a = f'TMS 16: amortismana tabi tutar = maliyet − kalıntı değer = {tl(C - R)}; yıllık amortisman = {tl(C - R)} ÷ {n} = {tl(A)}.'
    return S('amort_kalinti', 'Amortisman', m, None, [], acik=a, ref='TMS 16',
             hesap=[('Yıllık amortisman tutarı kaç TL\'dir?', A, [C / n, (C + R) / n, (C - R) / (n - 1), A + R / n, R], a)], imza=(n, C, R), aile='amort')


def mdv_satis(rng):
    C = r(rng, 100_000, 600_000, 10_000)
    A = r(rng, 20_000, C - 10_000, 5_000)
    dd = C - A
    Sv = dd + rng.choice([-1, 1]) * r(rng, 5_000, min(60_000, dd), 5_000)
    if Sv <= 0:
        return None
    v = Sv * KDV
    m = (f'{sir(rng)}, maliyeti {tl(C)} ve satış tarihine kadarki birikmiş amortismanı {tl(A)} olan bir taşıtı {tl(Sv)} + KDV bedelle satmış, '
         f'tutar banka hesabına geçmiştir {KDVT}.')
    if Sv > dd:
        k = K([(102, Sv + v), (257, A)], [(254, C), (391, v), (679, Sv - dd)])
        y = [K([(102, Sv + v)], [(254, Sv), (391, v)]), K([(102, Sv + v), (257, A)], [(254, C), (191, v), (679, Sv - dd)]),
             K([(102, Sv + v)], [(254, dd), (391, v), (679, Sv - dd)]), K([(102, Sv + v), (257, A)], [(254, C), (391, v), (600, Sv - dd)]),
             K([(102, Sv + v), (257, A)], [(254, C + Sv - dd), (391, v)])]
        a = f'Kayıtlı değer = {tl(C)} − {tl(A)} = {tl(dd)}; satış kârı = {tl(Sv)} − {tl(dd)} = {tl(Sv - dd)} (679 Diğer Olağandışı Gelir ve Kârlar). Birikmiş amortisman borçlandırılarak kapatılır.'
        yi = [(649, 'A', Sv - dd)]
    else:
        k = K([(102, Sv + v), (257, A), (689, dd - Sv)], [(254, C), (391, v)])
        y = [K([(102, Sv + v)], [(254, Sv), (391, v)]), K([(102, Sv + v), (257, A), (689, dd - Sv)], [(254, C), (191, v)]),
             K([(102, Sv + v), (689, dd - Sv)], [(254, dd), (391, v)]), K([(102, Sv + v), (257, A), (610, dd - Sv)], [(254, C), (391, v)]),
             K([(102, Sv + v), (257, A)], [(254, C - (dd - Sv)), (391, v)])]
        a = f'Kayıtlı değer = {tl(C)} − {tl(A)} = {tl(dd)}; satış zararı = {tl(dd)} − {tl(Sv)} = {tl(dd - Sv)} (689 Diğer Olağandışı Gider ve Zararlar). Birikmiş amortisman borçlandırılarak kapatılır.'
        yi = [(659, 'B', dd - Sv)]
    y = [x for x in y if x.dengeli()]
    return S('mdv_satis', 'MDV satışı ve yenileme fonu', m, k, y, cel=[191, 600, 610, 642], acik=a, yasak_ifade=yi,
             hesap=[('Bu satışın kâr veya zarar tutarı kaç TL\'dir?', abs(Sv - dd), [abs(Sv - C), Sv, A, abs(Sv + v - dd)], a)], imza=(C, A, Sv), aile='mdv')


def yenileme_fonu(rng):
    n = rng.choice([4, 5, 8, 10])
    C = r(rng, 40_000, 400_000, 40_000)
    A = C / n
    F = r(rng, 1_000, int(A) - 1_000, 1_000)
    m = (f'{sir(rng)}, pazarlama faaliyetlerinde kullandığı kamyoneti satmış ve satıştan doğan {tl(F)} kârı yenileme fonu olarak özel fonlara almıştır. '
         f'Aynı dönemde yerine {tl(C)} bedelle {n} yıl faydalı ömürlü yeni bir kamyonet satın almıştır. Dönem sonunda normal amortisman ayrılacaktır.')
    k = K([(760, A - F), (549, F)], [(257, A)])
    y = [K([(760, A)], [(257, A)]), K([(770, A - F), (549, F)], [(257, A)]), K([(549, F)], [(257, F)]), K([(760, A - F)], [(257, A - F)]),
         K([(760, A - F), (549, F)], [(257, A - F), (679, F)])]
    a = f'Amortisman = {tl(C)} ÷ {n} = {tl(A)}. VUK md. 328: yenileme fonu yeni alınan varlığın amortismanlarına mahsup edilir; {tl(F)} fondan (549 borç), kalan {tl(A - F)} pazarlama giderinden karşılanır.'
    return S('yenileme_fonu', 'MDV satışı ve yenileme fonu', m, k, y, cel=[770, 679, 254, 649], acik=a, c='2026/1', ref='VUK md. 328',
             soru_kayit='Dönem sonu amortisman kaydı aşağıdakilerden hangisidir?', imza=(n, C, F), aile='mdv')


def yeniden_deg(rng):
    C0 = r(rng, 20_000, 200_000, 5_000)
    A0 = r(rng, 5_000, C0 - 5_000, 5_000)
    C1 = C0 + r(rng, 5_000, C0, 5_000)
    A1 = A0 + r(rng, 1_000, A0, 1_000)
    art = (C1 - A1) - (C0 - A0)
    if art <= 0:
        return None
    m = (f'{sir(rng)}, yeniden değerleme modelini uygulamaktadır. Taşıtların kayıtlı maliyeti {tl(C0)}, birikmiş amortismanı {tl(A0)}\'dir. Yeniden değerleme sonucunda '
         f'brüt değer {tl(C1)}, birikmiş amortisman {tl(A1)} olarak belirlenmiştir (önceden değer azalışı kaydedilmemiştir).')
    k = K([(254, C1 - C0)], [(257, A1 - A0), (522, art)])
    y = [K([(254, C1 - C0)], [(522, C1 - C0)]), K([(254, C1)], [(257, A1), (522, C1 - A1)]), k.ters(), K([(254, C1 - C0)], [(257, A1 - A0), (679, art)]),
         K([(254, C1 - C0)], [(257, A1 - A0), (649, art)])]
    a = f'Net defter değeri {tl(C0 - A0)}\'den {tl(C1 - A1)}\'ye çıkar; artış {tl(art)} özkaynakta 522 MDV Yeniden Değerleme Artışları hesabına alacak yazılır (TMS 16). Brüt değer farkı {tl(C1 - C0)} borç, birikmiş amortisman farkı {tl(A1 - A0)} alacak.'
    return S('yeniden_deg', 'Yeniden değerleme (TMS 16)', m, k, y, cel=[679, 649, 644, 580], acik=a, c='2026/1', ref='TMS 16',
             hesap=[('Özkaynaklarda muhasebeleştirilecek değer artışı kaç TL\'dir?', art, [C1 - C0, C1 - A1, A1 - A0, art + (A1 - A0)], a)], imza=(C0, A0, C1, A1))


def istirak_temettu(rng):
    pay = rng.choice([15, 20, 25, 30, 40, 60, 70, 80])
    T = r(rng, 5_000, 90_000)
    bagli = pay > 50
    m = (f'{sir(rng)}\'nin %{pay} oranında sermaye payına sahip olduğu şirketin genel kurulu kâr dağıtımına karar vermiştir. İşletmeye düşen kâr payı {tl(T)} olup '
         f'henüz tahsil edilmemiştir (stopaj söz konusu değildir).')
    h1, h2 = (133, 641) if bagli else (132, 640)
    k = K([(h1, T)], [(h2, T)])
    y = [K([(102, T)], [(h2, T)]), K([(127, T)], [(679, T)]), K([(136, T)], [(649, T)]), K([(132, T)], [(640, T)]) if bagli else K([(133, T)], [(641, T)]),
         K([(h1, T)], [(645, T)]), K([(h1, T)], [(242 if not bagli else 245, T)])]
    a = f'%{pay} pay {"bağlı ortaklık (%50\'den fazla)" if bagli else "iştirak (%10–%50)"} niteliğindedir. Kâr dağıtım kararıyla tahsil edilmemiş alacak doğar: {hs(h1)} borç / {hs(h2)} alacak.'
    return S('istirak_temettu', 'İştirakler ve bağlı ortaklıklar', m, k, y, cel=[102, 645, 649, 679, 127], acik=a, c='2026/1', imza=(pay, T), aile='istirak')


def istirak_bagli(rng):
    eski = rng.choice([40, 45, 48])
    ek = rng.choice([12, 15, 20])
    B0 = r(rng, 50_000, 500_000, 10_000)
    X = r(rng, 3_000, 200_000, 1_000)
    m = (f'{sir(rng)}, %{eski} oranında pay sahibi olduğu ve kayıtlı değeri {tl(B0)} olan ortaklıkta, {tl(X)} ödeyerek (banka) payını %{eski + ek}\'e çıkarmıştır.')
    k = K([(245, B0 + X)], [(242, B0), (102, X)])
    y = [K([(242, X)], [(102, X)]), K([(245, X)], [(102, X)]), K([(242, B0 + X)], [(245, B0), (102, X)]), K([(240, B0 + X)], [(242, B0), (102, X)]),
         K([(245, B0 + X)], [(243, B0), (102, X)])]
    a = f'Pay oranı %50\'yi aştığı için yatırım iştirak (242) niteliğinden bağlı ortaklık (245) niteliğine dönüşür; eski pay 242\'den 245\'e aktarılır, ek ödeme de 245\'e eklenir.'
    return S('istirak_bagli', 'İştirakler ve bağlı ortaklıklar', m, k, y, cel=[240, 243, 110, 246], acik=a, c='2026/2',
             islem='İştirak payının artırılarak ortaklığın bağlı ortaklığa dönüşmesi',
             islem_cel=['İştirake ek sermaye taahhüdünde bulunulması', 'Bağlı ortaklık paylarının bir kısmının satılması', 'İştirakten temettü tahsil edilmesi',
                        'Bağlı menkul kıymetlerin iştirake dönüşmesi', 'İştirak paylarının değer düşüklüğü için karşılık ayrılması'],
             imza=(eski, ek, B0, X), aile='istirak')


def istirak_alim(rng):
    T = r(rng, 50_000, 600_000, 10_000)
    pay = rng.choice([15, 20, 25, 30, 35])
    if rng.random() < 0.5:
        m = f'{sir(rng)}, yeni kurulan bir anonim şirketin sermayesine %{pay} oranında, {tl(T)} tutarında katılmayı taahhüt etmiştir; henüz ödeme yapılmamıştır.'
        k = K([(242, T)], [(243, T)])
        y = [K([(242, T)], [(102, T)]), K([(245, T)], [(246, T)]), K([(243, T)], [(242, T)]), K([(242, T)], [(501, T)]), K([(110, T)], [(243, T)])]
        a = 'İştirake sermaye taahhüdünde 242 İştirakler borç, ödenmemiş kısım 243 İştiraklere Sermaye Taahhütleri (−) alacak yazılır; ödeme yapıldıkça 243 borçlandırılır.'
        return S('istirak_taahhut', 'İştirakler ve bağlı ortaklıklar', m, k, y, cel=[102, 246, 501, 110], acik=a, imza=(T, pay), aile='istirak')
    od = T // 4
    m = f'{sir(rng)}, daha önce %{pay} oranında katılmayı taahhüt ettiği {tl(T)} tutarındaki iştirak sermayesinin {tl(od)} tutarındaki ilk taksitini bankadan ödemiştir.'
    k = K([(243, od)], [(102, od)])
    y = [K([(242, od)], [(102, od)]), k.ters(), K([(243, T)], [(102, T)]), K([(501, od)], [(102, od)]), K([(246, od)], [(102, od)])]
    a = 'Taahhüt ödendikçe 243 İştiraklere Sermaye Taahhütleri (−) hesabı borçlandırılır; 242 hesabı taahhüt sırasında kaydedildiği için tekrar borçlandırılmaz.'
    return S('istirak_odeme', 'İştirakler ve bağlı ortaklıklar', m, k, y, cel=[242, 501, 246, 110], acik=a, imza=(T, pay), aile='istirak')


def mdv_avans(rng):
    t = r(rng, 2_000, 90_000, 200)
    m = f'{sir(rng)}, sipariş verdiği bir kamyonet için satıcıya banka hesabından {tl(t)} avans ödemiştir.'
    k = K([(259, t)], [(102, t)])
    y = [k.degis(259, 159), k.degis(259, 195), k.degis(259, 254), k.degis(259, 126), k.degis(259, 340), k.ters()]
    a = 'Maddi duran varlık alımı için verilen avanslar 259 Verilen Avanslar hesabında izlenir; 159 hesabı stok alımları için verilen sipariş avanslarına aittir.'
    return S('mdv_avans', 'Yatırımlar ve avanslar', m, k, y, cel=[159, 195, 254, 126, 340], acik=a, c='2026/2', imza=(t,), aile='yatirim')


def yatirim(rng):
    t = r(rng, 200_000, 2_000_000, 50_000)
    if rng.random() < 0.5:
        h = r(rng, 50_000, t // 2, 10_000)
        m = f'{sir(rng)}, inşası süren fabrika binası için yüklenici firmaya {tl(h)} + KDV hakediş bedelini bankadan ödemiştir; bina henüz kullanıma hazır değildir {KDVT}.'
        k = K([(258, h), (191, h * KDV)], [(102, h * 1.2)])
        y = [k.degis(258, 252), k.degis(258, 730), k.degis(258, 259), K([(258, h * 1.2)], [(102, h * 1.2)]), k.degis(191, 391)]
        a = 'Tamamlanana kadar yatırım harcamaları 258 Yapılmakta Olan Yatırımlar hesabında toplanır; varlık kullanıma hazır olunca ilgili MDV hesabına aktarılır.'
        return S('yatirim_1', 'Yatırımlar ve avanslar', m, k, y, cel=[252, 730, 259, 391], acik=a, imza=(h,), aile='yatirim')
    m = f'{sir(rng)}, inşası tamamlanan ve toplam maliyeti {tl(t)} olan fabrika binasını kullanıma almıştır.'
    k = K([(252, t)], [(258, t)])
    y = [k.ters(), K([(252, t)], [(102, t)]), K([(250, t)], [(258, t)]), K([(252, t)], [(259, t)]), K([(253, t)], [(258, t)])]
    a = 'Yapılmakta olan yatırım tamamlanınca 258 hesabı alacaklandırılarak kapatılır ve maliyet 252 Binalar hesabına aktarılır; amortisman bu tarihten itibaren başlar.'
    return S('yatirim_2', 'Yatırımlar ve avanslar', m, k, y, cel=[250, 259, 102, 253], acik=a, imza=(t,), aile='yatirim',
             islem='Tamamlanan yatırımın ilgili maddi duran varlık hesabına aktarılması',
             islem_cel=['Yatırım için yükleniciye avans ödenmesi', 'Yatırım harcamasının bankadan ödenmesi', 'Binanın hurdaya ayrılması',
                        'Arsa üzerine bina inşasına başlanması', 'Binanın yeniden değerlemesi'])


def hurda(rng):
    t = r(rng, 5_000, 60_000, 500)
    m = f'{sir(rng)}, maliyeti {tl(t)} olan ve tamamı amorti edilmiş büro mobilyalarını kullanılamaz hale geldiği için hurdaya ayırarak kayıtlardan çıkarmıştır (hurda bedeli yoktur).'
    k = K([(257, t)], [(255, t)])
    y = [k.ters(), K([(689, t)], [(255, t)]), K([(770, t)], [(257, t)]), K([(257, t)], [(689, t)]), K([(294, t)], [(255, t)])]
    a = 'Tamamen amorti edilmiş varlık kayıtlardan çıkarılırken birikmiş amortisman (257) borçlandırılır, varlık hesabı (255) alacaklandırılır; gider doğmaz.'
    return S('hurda', 'MDV satışı ve yenileme fonu', m, k, y, cel=[689, 770, 294, 659], acik=a, imza=(t,), aile='mdv')


def haklar(rng):
    t = r(rng, 20_000, 300_000, 5_000)
    n = rng.choice([5, 10])
    if rng.random() < 0.5:
        m = f'{sir(rng)}, bir üretim tekniğine ait patent hakkını {tl(t)} + KDV bedelle satın almış ve bedeli bankadan ödemiştir {KDVT}.'
        k = K([(260, t), (191, t * KDV)], [(102, t * 1.2)])
        y = [k.degis(260, 263), k.degis(260, 750), k.degis(260, 262), K([(260, t * 1.2)], [(102, t * 1.2)]), k.degis(260, 253)]
        a = 'Satın alınan patent, lisans, marka gibi haklar 260 Haklar hesabında maddi olmayan duran varlık olarak izlenir.'
        return S('haklar_1', 'Maddi olmayan duran varlıklar', m, k, y, cel=[263, 750, 262, 253], acik=a, ref='TMS 38', imza=(t,), aile='modv')
    A = t / n
    m = f'{sir(rng)}, genel yönetim faaliyetlerinde kullandığı {tl(t)} maliyetli bir yazılım lisansı (hak) için {n} yıllık süreye göre itfa payı ayıracaktır.'
    k = K([(770, A)], [(268, A)])
    y = [k.degis(268, 257), k.degis(268, 260), k.degis(770, 750), k.ters(), K([(770, A * 2)], [(268, A * 2)])]
    a = f'Maddi olmayan duran varlıkların itfası 268 Birikmiş Amortismanlar hesabında izlenir: {tl(t)} ÷ {n} = {tl(A)}.'
    return S('haklar_2', 'Maddi olmayan duran varlıklar', m, k, y, cel=[257, 260, 750, 654], acik=a, ref='TMS 38', imza=(t, n), aile='modv',
             hesap=[('Yıllık itfa payı kaç TL\'dir?', A, [t / (n * 2), A * 2, t * 0.2 if n != 5 else t * 0.1, A + 1_000], a)])


def ozel_maliyet(rng):
    t = r(rng, 30_000, 400_000, 5_000)
    m = f'{sir(rng)}, kiraladığı mağazada {tl(t)} + KDV tutarında dekorasyon ve tadilat yaptırmış, bedelini veresiye borçlanmıştır {KDVT}.'
    k = K([(264, t), (191, t * KDV)], [(320, t * 1.2)])
    y = [k.degis(264, 252), k.degis(264, 760), k.degis(264, 180), k.degis(264, 255), K([(264, t * 1.2)], [(320, t * 1.2)])]
    a = 'Kiralanan gayrimenkullere yapılan ve kira süresince yararlanılacak harcamalar 264 Özel Maliyetler hesabında aktifleştirilir ve kira süresi içinde itfa edilir.'
    return S('ozel_maliyet', 'Maddi olmayan duran varlıklar', m, k, y, cel=[252, 760, 180, 255], acik=a, imza=(t,), aile='modv')


DURAN = [('mdv_alim', mdv_alim, 1.2), ('amort_esit', amort_esit, 1.3), ('amort_azalan', amort_azalan, 1.0), ('amort_uretim', amort_uretim, 1.1),
         ('amort_kalinti', amort_kalinti, 0.8), ('mdv_satis', mdv_satis, 1.3), ('yenileme_fonu', yenileme_fonu, 1.0), ('yeniden_deg', yeniden_deg, 1.1),
         ('istirak_temettu', istirak_temettu, 1.0), ('istirak_bagli', istirak_bagli, 1.0), ('istirak_alim', istirak_alim, 0.7), ('mdv_avans', mdv_avans, 0.9),
         ('yatirim', yatirim, 0.8), ('hurda', hurda, 0.6), ('haklar', haklar, 0.8), ('ozel_maliyet', ozel_maliyet, 0.6)]


# ============================================================== YABANCI KAYNAKLAR
def kredi_kullanim(rng):
    P = r(rng, 100_000, 2_000_000, 50_000)
    uzun = rng.random() < 0.45
    m = f'{sir(rng)}, bankadan {"iki yıl" if uzun else "altı ay"} vadeli {tl(P)} kredi kullanmış, tutar vadesiz hesabına aktarılmıştır.'
    h = 400 if uzun else 300
    k = K([(102, P)], [(h, P)])
    y = [k.degis(h, 300 if uzun else 400), k.ters(), k.degis(h, 303), k.degis(h, 305), k.degis(h, 336)]
    a = f'Kredi vadesine göre sınıflandırılır: 1 yıldan uzun vadeli krediler 400, kısa vadeli krediler 300 Banka Kredileri hesabına alacak yazılır.'
    return S('kredi_kullanim', 'Banka kredileri', m, k, y, cel=[303, 305, 336, 642], acik=a, imza=(P, uzun), aile='kredi')


def kredi_tahakkuk(rng):
    for _ in range(60):
        P = r(rng, 50_000, 900_000, 10_000)
        o = rng.choice([0.24, 0.30, 0.36, 0.40, 0.45, 0.48])
        bas = dt.date(2026, rng.choice([10, 11, 12]), rng.choice([1, 1, 1, 10, 16, 21]))
        gun = (dt.date(2026, 12, 31) - bas).days
        T = P * o * gun / 360
        if gun > 0 and abs(T - round(T)) < 1e-6:
            break
    else:
        return None
    vade = rng.choice([90, 120, 180])
    m = (f'{sir(rng)}, {bas.day} {AY[bas.month - 1]} 2026 tarihinde {tl(P)} tutarında, yıllık {yuzde(o)} faizli, {vade} gün vadeli, faizi vadede ödenecek bir kredi kullanmıştır. '
         f'31 Aralık 2026 itibarıyla dönemi ilgilendiren faiz tahakkuk ettirilecektir (yıl 360 gün; tahakkuk süresi {gun} gün).')
    k = K([(780, T)], [(381, T)])
    y = [k.ters(), K([(780, T)], [(102, T)]), K([(780, T)], [(381, T)]).degis(780, 770), K([(180, T)], [(381, T)]), K([(780, P * o * vade / 360)], [(381, P * o * vade / 360)])]
    a = f'Tahakkuk = {tl(P)} × {yuzde(o)} × {gun}/360 = {tl(T)}. Döneme ait ödenmemiş faiz 780 Finansman Giderleri borç / 381 Gider Tahakkukları alacak.'
    return S('kredi_tahakkuk', 'Banka kredileri', m, k, y, cel=[102, 770, 180, 642], acik=a, c='2026/2', yasak_ifade=[(300, 'A', T)],
             hesap=[('Dönem sonunda tahakkuk ettirilecek faiz kaç TL\'dir?', T, [P * o * vade / 360, P * o, P * o * gun / 365, T * 2], a)], imza=(P, o, bas, vade), aile='kredi')


def kredi_odeme(rng):
    P = r(rng, 50_000, 800_000, 10_000)
    F = r(rng, 2_000, int(P * 0.2), 500)
    m = f'{sir(rng)}, dönem içinde kullandığı {tl(P)} tutarındaki kısa vadeli kredinin vadesinde anaparasını ve {tl(F)} faizini bankadan ödemiştir (daha önce faiz tahakkuku yapılmamıştır).'
    k = K([(300, P), (780, F)], [(102, P + F)])
    y = [K([(300, P), (381, F)], [(102, P + F)]), K([(300, P), (642, F)], [(102, P + F)]), K([(300, P + F)], [(102, P), (642, F)]),
         K([(400, P), (780, F)], [(102, P + F)]), K([(300, P), (770, F)], [(102, P + F)])]
    a = 'Anapara 300 Banka Kredileri hesabının borcuna, tahakkuk ettirilmemiş faiz 780 Finansman Giderleri hesabının borcuna yazılır.'
    return S('kredi_odeme', 'Banka kredileri', m, k, y, cel=[381, 642, 400, 770], acik=a, imza=(P, F), aile='kredi')


def uzun_kisa(rng):
    T = r(rng, 50_000, 600_000, 10_000)
    m = f'{sir(rng)}\'nin uzun vadeli banka kredisinin bilanço tarihinden itibaren 12 ay içinde ödenecek anapara taksiti {tl(T)}\'dir. Dönem sonunda gerekli sınıflandırma yapılacaktır.'
    k = K([(400, T)], [(303, T)])
    y = [k.ters(), K([(400, T)], [(300, T)]), K([(300, T)], [(303, T)]), K([(400, T)], [(304, T)]), K([(400, T)], [(381, T)])]
    a = 'Uzun vadeli kredilerin 12 ay içinde vadesi gelecek kısmı 400\'den 303 Uzun Vadeli Kredilerin Anapara Taksitleri ve Faizleri hesabına aktarılır.'
    return S('uzun_kisa', 'Banka kredileri', m, k, y, cel=[300, 304, 381, 102], acik=a, imza=(T,), aile='kredi')


def bono_ihrac(rng):
    N = r(rng, 100_000, 1_000_000, 50_000)
    Sv = N - r(rng, 3_000, int(N * 0.15), 1_000)
    mas = rng.choice([0, 500, 1_000, 1_500, 2_000])
    m = (f'{sir(rng)}, nominal değeri {tl(N)} olan 6 ay vadeli bonoları {tl(Sv)} bedelle ihraç etmiştir. ' +
         (f'Aracı banka {tl(mas)} işlem masrafını keserek kalanı işletmenin hesabına aktarmıştır.' if mas else 'Satış bedeli banka hesabına aktarılmıştır.'))
    if mas:
        k = K([(102, Sv - mas), (780, mas), (308, N - Sv)], [(305, N)])
        y = [K([(102, Sv - mas), (308, N - Sv + mas)], [(305, N)]), K([(102, Sv - mas), (780, mas), (308, N - Sv)], [(405, N)]),
             K([(102, Sv - mas), (780, N - Sv + mas)], [(305, N)]), K([(102, Sv - mas), (770, mas), (308, N - Sv)], [(305, N)]),
             K([(102, Sv - mas), (780, mas)], [(305, Sv)])]
    else:
        k = K([(102, Sv), (308, N - Sv)], [(305, N)])
        y = [K([(102, Sv)], [(305, Sv)]), K([(102, Sv), (308, N - Sv)], [(405, N)]), K([(102, Sv), (780, N - Sv)], [(305, N)]),
             K([(102, N)], [(305, N)]), K([(102, Sv), (408, N - Sv)], [(305, N)])]
    a = f'Çıkarılan bono nominal değerle 305 Çıkarılmış Bonolar ve Senetler hesabına alacak yazılır; nominal ile satış bedeli arasındaki fark ({tl(N - Sv)}) 308 Menkul Kıymetler İhraç Farkı (−) hesabına borç yazılır.' + \
        (f' İşlem masrafı ({tl(mas)}) 780 Finansman Giderleri hesabına kaydedilir.' if mas else '')
    return S('bono_ihrac', 'Çıkarılmış menkul kıymetler', m, k, y, cel=[405, 408, 770, 645], acik=a, c='2026/1' if mas else '2026/2',
             islem='Bononun nominal değerin altında (iskontolu) ihraç edilmesi',
             islem_cel=['Bononun nominal değerle ihraç edilmesi', 'Hazine bonosu satın alınması', 'Bononun vadesinde geri ödenmesi', 'Tahvilin iskontolu ihraç edilmesi',
                        'İhraç farkının dönem sonunda gidere aktarılması'] if not mas else [],
             hesap=[('Menkul Kıymetler İhraç Farkı hesabına kaç TL borç kaydedilir?', N - Sv, [N - Sv + mas if mas else (N - Sv) * 2, N, Sv, mas or (N - Sv) / 2, N - Sv - 1_000], a)],
             imza=(N, Sv, mas), aile='ihrac')


def tahvil_ihrac(rng):
    N = r(rng, 500_000, 3_000_000, 100_000)
    Sv = N - r(rng, 10_000, int(N * 0.1), 5_000)
    m = f'{sir(rng)}, nominal değeri {tl(N)} olan 3 yıl vadeli tahvilleri {tl(Sv)} bedelle ihraç etmiş, satış bedeli banka hesabına geçmiştir.'
    k = K([(102, Sv), (408, N - Sv)], [(405, N)])
    y = [K([(102, Sv), (308, N - Sv)], [(305, N)]), K([(102, Sv)], [(405, Sv)]), K([(102, Sv), (780, N - Sv)], [(405, N)]), K([(102, Sv), (408, N - Sv)], [(400, N)]),
         K([(102, Sv), (308, N - Sv)], [(405, N)])]
    a = 'Uzun vadeli tahviller 405 Çıkarılmış Tahviller hesabına nominal değerle, ihraç farkı 408 Menkul Kıymetler İhraç Farkı (−) hesabına kaydedilir.'
    return S('tahvil_ihrac', 'Çıkarılmış menkul kıymetler', m, k, y, cel=[305, 308, 400, 780], acik=a, imza=(N, Sv), aile='ihrac')


def ihrac_farki_gider(rng):
    D = r(rng, 6_000, 60_000, 6_000)
    ay = rng.choice([1, 2, 3, 4, 5])
    G = D * ay / 6
    bas = AY[12 - ay]
    m = (f'{sir(rng)}, 1 {bas} 2026\'da 6 ay vadeli bono ihraç etmiş ve {tl(D)} ihraç farkını 308 Menkul Kıymetler İhraç Farkı hesabına kaydetmiştir. '
         f'Dönem sonunda bu döneme düşen pay gider yazılacaktır.')
    k = K([(780, G)], [(308, G)])
    y = [k.ters(), K([(780, D)], [(308, D)]), K([(657, G)], [(308, G)]), K([(780, G)], [(305, G)]), K([(780, G)], [(381, G)])]
    a = f'İhraç farkı vade boyunca gider yazılır: {tl(D)} × {ay}/6 = {tl(G)}; 780 Finansman Giderleri borç / 308 alacak.'
    return S('ihrac_farki_gider', 'Çıkarılmış menkul kıymetler', m, k, y, cel=[657, 305, 381, 642], acik=a,
             hesap=[('Dönem sonunda gider yazılacak tutar kaç TL\'dir?', G, [D, D - G, D / 12 * ay, G * 2 if G * 2 != D else D / 3], a)], imza=(D, ay), aile='ihrac')


def borc_reeskont(rng):
    v = _reeskont_veri(rng)
    if not v:
        return None
    N, o, n, R = v
    D = N * o * n / 36000
    m = (f'{sir(rng)}\'nin dönem sonunda satıcısına verdiği {tl(N)} nominal değerli bir borç senedi bulunmaktadır. Vadeye {n} gün kalmıştır; yıllık iskonto oranı {yuzde(o / 100)}. '
         f'Reeskont iç iskonto yöntemiyle hesaplanacaktır (yıl 360 gün).')
    k = K([(322, R)], [(647, R)])
    y = [k.ters(), K([(322, R)], [(657, R)]), K([(321, R)], [(647, R)]), K([(122, R)], [(647, R)]), K([(322, round(D, 2))], [(647, round(D, 2))])]
    a = f'İç iskonto = {tl(N)} × {n} × {o} / (36.000 + {sayi(n * o)}) = {tl(R)}. Borç senedi reeskontu borcu azaltır: 322 Borç Senetleri Reeskontu (−) borç / 647 Reeskont Faiz Gelirleri alacak.'
    return S('borc_reeskont', 'Borç senetleri ve reeskont', m, k, y, cel=[657, 321, 122, 642], acik=a, c='2026/2',
             hesap=[('Borç senetleri için hesaplanan reeskont tutarı kaç TL\'dir?', R, [round(D, 2), N - R, R * 2, round(N * o * n / 36500, 2)], a)], imza=(N, o, n), aile='reeskont_b')


def borc_reeskont_iptal(rng):
    R = r(rng, 1_000, 25_000, 100)
    m = f'{sir(rng)}, geçen dönem sonunda borç senetleri için {tl(R)} reeskont hesaplamıştır. Yeni dönem başında bu reeskont iptal edilecektir.'
    k = K([(657, R)], [(322, R)])
    y = [k.ters(), K([(647, R)], [(322, R)]), K([(657, R)], [(321, R)]), K([(657, R)], [(122, R)]), K([(780, R)], [(322, R)])]
    a = 'Borç senedi reeskontu yeni dönem başında ters kayıtla kapatılır: 657 Reeskont Faiz Giderleri borç / 322 alacak.'
    return S('borc_reeskont_iptal', 'Borç senetleri ve reeskont', m, k, y, cel=[647, 321, 122, 780], acik=a, imza=(R,), aile='reeskont_b')


def alinan_avans(rng):
    A = r(rng, 5_000, 50_000)
    X = A + r(rng, 10_000, 120_000)
    v = X * KDV
    if rng.random() < 0.4:
        m = f'{sir(rng)}, bir müşterisinden ileride teslim edilecek ticari mallar için banka hesabına {tl(A)} sipariş avansı almıştır.'
        k = K([(102, A)], [(340, A)])
        y = [k.degis(340, 159), k.degis(340, 600), k.degis(340, 120), k.ters(), k.degis(340, 326)]
        a = 'Müşteriden alınan sipariş avansları teslimat yapılana kadar borç niteliğindedir: 340 Alınan Sipariş Avansları hesabına alacak yazılır.'
        return S('alinan_avans_1', 'Alınan avanslar ve depozitolar', m, k, y, cel=[159, 600, 120, 326], acik=a, imza=(A,), aile='alinan')
    m = (f'{sir(rng)}, daha önce {tl(A)} sipariş avansı aldığı müşterisine {tl(X)} + KDV tutarındaki ticari malı teslim etmiş ve faturasını düzenlemiştir; '
         f'kalan tutar veresiyedir {KDVT}.')
    k = K([(340, A), (120, X + v - A)], [(600, X), (391, v)])
    y = [K([(120, X + v)], [(600, X), (391, v)]), K([(159, A), (120, X + v - A)], [(600, X), (391, v)]), K([(340, A), (120, X - A)], [(600, X)]),
         K([(340, A), (120, X + v - A)], [(600, X), (191, v)]), K([(102, A), (120, X + v - A)], [(600, X), (391, v)])]
    a = 'Teslimatla birlikte alınan avans (340) borçlandırılarak kapatılır; kalan tutar alıcıya borç yazılır; satış 600, KDV 391 hesabına alacak kaydedilir.'
    return S('alinan_avans_2', 'Alınan avanslar ve depozitolar', m, k, y, cel=[159, 191, 102, 326], acik=a,
             hesap=[('Alıcılar hesabına kaç TL borç kaydedilir?', X + v - A, [X - A, X + v, X + v + A, X], a)], imza=(A, X), aile='alinan')


def alinan_depozito(rng):
    t = r(rng, 10_000, 120_000)
    m = f'{sir(rng)}, kiraya verdiği depo için kiracıdan sözleşme sonunda (8 ay sonra) iade edilmek üzere banka hesabına {tl(t)} depozito almıştır.'
    k = K([(102, t)], [(326, t)])
    y = [k.degis(326, 126), k.degis(326, 380), k.degis(326, 649), k.degis(326, 340), k.ters()]
    a = 'Alınan depozito ve teminatlar iade yükümlülüğü doğurur; vadesi bir yıldan kısa olduğu için 326 Alınan Depozito ve Teminatlar hesabına alacak yazılır.'
    return S('alinan_depozito', 'Alınan avanslar ve depozitolar', m, k, y, cel=[126, 380, 649, 340], acik=a, imza=(t,), aile='alinan')


def bordro(rng):
    W = r(rng, 40_000, 300_000, 1_000)
    sg = 0.14
    iss = 0.01
    gv = r(rng, 3_000, int(W * 0.12), 100)
    dv = round(W * 0.00759, 2)
    isci = W * (sg + iss)
    net = W - isci - gv - dv
    m = (f'{sir(rng)}, merkez büro personelinin Ocak ayı brüt ücret toplamını {tl(W)} olarak tahakkuk ettirmiştir. Kesintiler: SGK işçi payı %14, işsizlik sigortası işçi payı %1, '
         f'gelir vergisi {tl(gv)}, damga vergisi {tl(dv)}. Ücretler henüz ödenmemiştir.')
    k = K([(770, W)], [(335, net), (360, gv + dv), (361, isci)])
    y = [K([(770, W)], [(335, net), (361, gv + dv + isci)]), K([(770, W)], [(335, net), (360, gv + dv + isci)]), K([(770, net)], [(335, net)]),
         K([(720, W)], [(335, net), (360, gv + dv), (361, isci)]), K([(770, W)], [(336, net), (360, gv + dv), (361, isci)])]
    a = f'Brüt ücret gider yazılır (770). SGK ve işsizlik işçi payları ({tl(isci)}) 361, gelir ve damga vergisi ({tl(gv + dv)}) 360, net ödenecek tutar ({tl(net)}) 335 Personele Borçlar hesabına alacak yazılır.'
    return S('bordro', 'Ücret ve kıdem', m, k, y, cel=[336, 720, 196, 381], acik=a,
             hesap=[('Personele ödenecek net ücret toplamı kaç TL\'dir?', net, [W - isci, W - gv - dv, W - isci - gv, net - isci], a),
                    ('Ödenecek Sosyal Güvenlik Kesintileri hesabına kaç TL alacak kaydedilir?', isci, [W * sg, W * 0.15 + gv, W * 0.2, gv + dv], a)],
             imza=(W, gv), aile='ucret')


def kidem(rng):
    t = r(rng, 20_000, 300_000, 1_000)
    m = f'{sir(rng)}, dönem sonunda çalışanları için {tl(t)} kıdem tazminatı karşılığı ayırmaya karar vermiştir (ödemelerin bir yıldan sonra yapılması beklenmektedir).'
    k = K([(770, t)], [(472, t)])
    y = [k.degis(472, 372), k.degis(472, 335), k.degis(770, 654), k.ters(), k.degis(472, 381)]
    a = 'Kıdem tazminatı karşılığı gider (770) ile kaydedilir; ödeme zamanı bir yıldan uzunsa 472, bir yıl içindeyse 372 Kıdem Tazminatı Karşılığı hesabı kullanılır.'
    return S('kidem', 'Ücret ve kıdem', m, k, y, cel=[372, 335, 654, 381], acik=a, imza=(t,), aile='ucret')


def maliyet_gider_karsilik(rng):
    T = r(rng, 500, 20_000, 100)
    F = T + r(rng, 100, 5_000, 100)
    v = F * KDV
    m = (f'{sir(rng)}, Kasım sonunda faturası henüz gelmeyen satış mağazasına ait elektrik gideri için {tl(T)} tahmini tutarla karşılık ayırmıştır. '
         f'Aralık ayında {tl(F)} + KDV tutarındaki fatura gelmiş ve bankadan ödenmiştir {KDVT}.')
    k = K([(373, T), (760, F - T), (191, v)], [(102, F + v)])
    ek = [K([(760, T)], [(373, T)])]
    y = [K([(760, F), (191, v)], [(102, F + v)]), K([(373, F), (191, v)], [(102, F + v)]), K([(381, T), (760, F - T), (191, v)], [(102, F + v)]),
         K([(373, T), (770, F - T), (191, v)], [(102, F + v)]), K([(373, T), (760, F - T)], [(102, F)])]
    a = 'Kasım: 760 / 373 (tahmini tutar). Aralık: ayrılan karşılık kapatılır (373 borç), tahminden fazla kısım gider yazılır (760), KDV 191\'e; toplam bankadan ödenir.'
    return S('maliyet_gider_karsilik', 'Karşılıklar ve tahakkuklar', m, k, y, ek=ek, cel=[381, 770, 180, 391], acik=a, c='2026/2',
             soru_kayit='Aralık ayında faturanın ödenmesine ilişkin kayıt aşağıdakilerden hangisidir?', imza=(T, F), aile='karsilik')


def kdv_mahsup(rng):
    H = r(rng, 20_000, 300_000, 1_000)
    I = r(rng, 10_000, 300_000, 1_000)
    if H == I:
        return None
    m = f'{sir(rng)}\'nin ay sonunda Hesaplanan KDV hesabının alacak kalanı {tl(H)}, İndirilecek KDV hesabının borç kalanı {tl(I)}\'dir (önceki aydan devreden KDV yoktur). KDV hesapları mahsup edilecektir.'
    if H > I:
        k = K([(391, H)], [(191, I), (360, H - I)])
        y = [K([(191, I), (360, H - I)], [(391, H)]), K([(391, H)], [(191, I), (190, H - I)]), K([(391, H), (190, H - I)], [(191, I + 2 * (H - I))]),
             K([(391, H)], [(191, I), (361, H - I)]), K([(391, I)], [(191, I)])]
        a = f'Hesaplanan KDV indirilecek KDV\'den fazla olduğundan fark ({tl(H - I)}) ödenecek KDV\'dir: 391 borç / 191 alacak, 360 Ödenecek Vergi ve Fonlar alacak.'
    else:
        k = K([(391, H), (190, I - H)], [(191, I)])
        y = [K([(391, H)], [(191, H)]), K([(391, H), (360, I - H)], [(191, I)]), K([(391, H), (193, I - H)], [(191, I)]), K([(191, I)], [(391, H), (190, I - H)]),
             K([(391, H), (192, I - H)], [(191, I)])]
        a = f'İndirilecek KDV hesaplanan KDV\'den fazla olduğundan fark ({tl(I - H)}) sonraki aya devreder: 391 borç, 190 Devreden KDV borç / 191 alacak.'
    y = [x for x in y if x.dengeli()]
    return S('kdv_mahsup', 'KDV ve vergiler', m, k, y, cel=[193, 192, 361, 190 if H > I else 360], acik=a, c='2026/1',
             hesap=[('Mahsup sonrası oluşan ' + ('ödenecek KDV' if H > I else 'devreden KDV') + ' kaç TL\'dir?', abs(H - I), [H, I, H + I, abs(H - I) * 2], a)],
             imza=(H, I), aile='vergi')


def kv_karsilik(rng):
    M = r(rng, 100_000, 2_000_000, 4_000)
    o = 0.25
    T = M * o
    m = f'{sir(rng)}\'nin dönem sonunda hesaplanan kurumlar vergisi matrahı {tl(M)}\'dir. Kurumlar vergisi oranı %25 olarak dikkate alınacaktır.'
    k = K([(691, T)], [(370, T)])
    y = [K([(691, T)], [(360, T)]), K([(770, T)], [(370, T)]), k.ters(), K([(691, T)], [(193, T)]), K([(690, T)], [(370, T)]), K([(691, T)], [(371, T)])]
    a = f'Kurumlar vergisi karşılığı = {tl(M)} × %25 = {tl(T)}. 691 Dönem Kârı Vergi ve Diğer Yasal Yükümlülük Karşılıkları borç / 370 aynı adlı pasif hesap alacak.'
    return S('kv_karsilik', 'KDV ve vergiler', m, k, y, cel=[360, 193, 371, 770], acik=a, c='2026/2',
             hesap=[('Ayrılacak vergi karşılığı kaç TL\'dir?', T, [M * 0.2, M * 0.22, M - T, T * 2], a)], imza=(M,), aile='vergi')


def satici_senet(rng):
    t = r(rng, 5_000, 90_000)
    m = f'{sir(rng)}, satıcıya olan {tl(t)} tutarındaki borcu için satıcıya 3 ay vadeli bir bono (borç senedi) düzenleyip vermiştir.'
    k = K([(320, t)], [(321, t)])
    y = [k.ters(), K([(320, t)], [(121, t)]), K([(321, t)], [(102, t)]), K([(320, t)], [(103, t)]), K([(120, t)], [(321, t)])]
    a = 'İşletmenin düzenlediği senetler 321 Borç Senetleri hesabına alacak yazılır; senede bağlanan satıcı borcu 320 hesabından düşülür.'
    return S('satici_senet', 'Borç senetleri ve reeskont', m, k, y, cel=[121, 103, 102, 120], acik=a, imza=(t,), aile='borc_senet',
             islem='Satıcıya olan borç için borç senedi verilmesi',
             islem_cel=['Müşteri senedinin satıcıya ciro edilmesi', 'Borç senedinin vadesinde ödenmesi', 'Satıcıya işletmenin kendi çekinin verilmesi',
                        'Müşteriden senet alınması', 'Satıcıdan senetli mal alınması'])


YABANCI = [('kredi_kullanim', kredi_kullanim, 0.6), ('kredi_tahakkuk', kredi_tahakkuk, 1.3), ('kredi_odeme', kredi_odeme, 0.7), ('uzun_kisa', uzun_kisa, 0.7),
           ('bono_ihrac', bono_ihrac, 1.3), ('tahvil_ihrac', tahvil_ihrac, 0.7), ('ihrac_farki_gider', ihrac_farki_gider, 0.7), ('borc_reeskont', borc_reeskont, 1.1),
           ('borc_reeskont_iptal', borc_reeskont_iptal, 0.5), ('alinan_avans', alinan_avans, 0.8), ('alinan_depozito', alinan_depozito, 0.5), ('bordro', bordro, 1.0),
           ('kidem', kidem, 0.6), ('maliyet_gider_karsilik', maliyet_gider_karsilik, 1.1), ('kdv_mahsup', kdv_mahsup, 1.1), ('kv_karsilik', kv_karsilik, 1.0),
           ('satici_senet', satici_senet, 0.6)]


# ============================================================== ÖZKAYNAKLAR
def kurulus(rng):
    C = r(rng, 250_000, 5_000_000, 50_000)
    if rng.random() < 0.5:
        m = f'{sir(rng)} {tl(C)} esas sermaye ile kurulmuş; ortaklar sermayenin tamamını nakden taahhüt etmiştir. Taahhüt kaydı yapılacaktır.'
        k = K([(501, C)], [(500, C)])
        y = [k.ters(), K([(102, C)], [(500, C)]), K([(131, C)], [(500, C)]), K([(501, C)], [(520, C)]), K([(501, C)], [(331, C)])]
        a = 'Sermaye taahhüdünde 501 Ödenmemiş Sermaye (−) borç, 500 Sermaye alacak yazılır; böylece taahhüt edilen ancak ödenmeyen kısım özkaynaktan indirilerek gösterilir.'
        return S('kurulus_1', 'Sermaye', m, k, y, cel=[131, 520, 331, 102], acik=a, imza=(C,), aile='sermaye')
    od = C / 4
    m = f'{sir(rng)}\'nin {tl(C)} tutarındaki nakdi sermaye taahhüdünün, TTK\'ya göre tescilden önce ödenmesi gereken asgari kısmı ortaklar tarafından bankaya yatırılmıştır.'
    k = K([(102, od)], [(501, od)])
    y = [K([(102, od)], [(500, od)]), k.ters(), K([(102, C)], [(501, C)]), K([(102, C / 2)], [(501, C / 2)]), K([(102, od)], [(131, od)])]
    a = f'TTK md. 344: nakden taahhüt edilen payların itibarî değerlerinin en az %25\'i tescilden önce ödenir: {tl(C)} × %25 = {tl(od)}. Ödenen tutar 501 Ödenmemiş Sermaye hesabından düşülür.'
    return S('kurulus_2', 'Sermaye', m, k, y, cel=[500, 131, 520, 331], acik=a, ref='TTK md. 344', imza=(C,), aile='sermaye',
             hesap=[('Tescilden önce ödenmesi gereken asgari tutar kaç TL\'dir?', od, [C / 2, C / 10, C, C / 3 if C % 3 == 0 else C * 0.3], a)])


def artirim_prim(rng):
    N = rng.choice([10_000, 20_000, 40_000, 50_000, 80_000, 100_000])
    p = 1
    f = rng.choice([2, 2.5, 3, 4, 5])
    nom, top = N * p, N * f
    m = (f'{sir(rng)}, {tl(nom)} tutarındaki nakdi sermaye artırımı için nominal değeri {tl(p)} olan {sayi(N)} adet payı adet başına {tl(f)} bedelle satmış; '
         f'satış bedelinin tamamı bankaya yatırılmıştır. Taahhüt kaydı daha önce 501 Ödenmemiş Sermaye borç / 500 Sermaye alacak şeklinde yapılmıştır.')
    k = K([(102, top)], [(501, nom), (520, top - nom)])
    y = [K([(102, top)], [(501, nom), (645, top - nom)]), K([(102, top)], [(110, nom), (520, top - nom)]), K([(102, top)], [(501, top)]),
         K([(102, top)], [(500, nom), (520, top - nom)]), K([(102, top)], [(501, nom), (649, top - nom)])]
    a = f'Pay bedelinin nominal kısmı ({tl(nom)}) taahhüdü kapatır (501 alacak); nominal değeri aşan kısım ({tl(top - nom)}) 520 Hisse Senedi İhraç Primleri hesabına alacak yazılır.'
    return S('artirim_prim', 'Sermaye artırımı', m, k, y, cel=[645, 110, 500, 649], acik=a, c='2026/1',
             hesap=[('Hisse Senedi İhraç Primleri hesabına kaç TL alacak kaydedilir?', top - nom, [top, nom, top - nom * 2 if top > 2 * nom else top + nom, N * (f + 1)], a)],
             imza=(N, f), aile='sermaye')


def yasal_yedek(rng):
    C = r(rng, 500_000, 5_000_000, 100_000)
    K_ = r(rng, 100_000, 2_000_000, 20_000)
    tavan = 0.2 * C
    Y = rng.choice([0, 0, round(tavan * rng.choice([0.5, 0.8, 0.95]), -3)])
    ayr = min(0.05 * K_, tavan - Y)
    if ayr <= 0:
        return None
    m = (f'{sir(rng)}\'nin ödenmiş sermayesi {tl(C)}, dönem net kârı {tl(K_)}\'dir. Geçmiş yıl zararı yoktur; '
         + (f'genel kanuni yedek akçe hesabında {tl(Y)} bulunmaktadır.' if Y else 'daha önce ayrılmış genel kanuni yedek akçe yoktur.'))
    k = K([(590, ayr)], [(540, ayr)])
    y = [k.degis(540, 542), k.ters(), K([(590, 0.05 * K_ if ayr != 0.05 * K_ else 0.1 * K_)], [(540, 0.05 * K_ if ayr != 0.05 * K_ else 0.1 * K_)]),
         k.degis(590, 692), k.degis(540, 541)]
    a = f'TTK md. 519/1: yıllık kârın %5\'i, ödenmiş sermayenin %20\'sine ({tl(tavan)}) ulaşıncaya kadar genel kanuni yedek akçeye ayrılır: min({tl(0.05 * K_)}; {tl(tavan - Y)}) = {tl(ayr)}.'
    return S('yasal_yedek', 'Yedekler ve kâr dağıtımı', m, k, y, cel=[542, 541, 692, 570], acik=a, ref='TTK md. 519',
             hesap=[('Ayrılması gereken birinci tertip genel kanuni yedek akçe kaç TL\'dir?', ayr, [0.05 * K_, 0.1 * K_, tavan, 0.05 * C, tavan - Y + 1_000], a)],
             imza=(C, K_, Y), aile='kar')


def ic_kaynak(rng):
    t = r(rng, 100_000, 2_000_000, 50_000)
    kaynak = rng.choice([(542, 'olağanüstü yedeklerinin'), (570, 'geçmiş yıllar kârlarının')])
    m = f'{sir(rng)}, genel kurul kararıyla {kaynak[1]} {tl(t)} tutarındaki kısmını sermayeye eklemiş ve sermaye artırımı tescil edilmiştir.'
    k = K([(kaynak[0], t)], [(500, t)])
    y = [k.ters(), K([(kaynak[0], t)], [(501, t)]), K([(kaynak[0], t)], [(520, t)]), K([(102, t)], [(500, t)]), K([(501, t)], [(500, t)])]
    a = 'İç kaynaklardan sermaye artırımında nakit girişi olmaz; özkaynak kalemleri arasında aktarma yapılır: kaynak hesap borç / 500 Sermaye alacak.'
    return S('ic_kaynak', 'Sermaye artırımı', m, k, y, cel=[501, 520, 102, 540], acik=a, imza=(t, kaynak[0]), aile='sermaye')


def ayni_sermaye(rng):
    t = r(rng, 100_000, 1_500_000, 50_000)
    m = f'{sir(rng)}\'nin bir ortağı, taahhüt ettiği {tl(t)} sermaye borcunu, bilirkişi tarafından aynı tutarda değer biçilen bir kamyonu şirkete devrederek ödemiştir.'
    k = K([(254, t)], [(501, t)])
    y = [K([(254, t)], [(500, t)]), k.ters(), K([(254, t)], [(131, t)]), K([(254, t)], [(320, t)]), K([(254, t)], [(331, t)])]
    a = 'Ayni sermaye ödemesinde varlık değerlenmiş tutarla aktife alınır; taahhüt edilen sermaye borcu kapanır: 254 Taşıtlar borç / 501 Ödenmemiş Sermaye alacak.'
    return S('ayni_sermaye', 'Sermaye', m, k, y, cel=[500, 131, 331, 320], acik=a, imza=(t,), aile='sermaye')


def donem_kari(rng):
    t = r(rng, 50_000, 2_000_000, 10_000)
    if rng.random() < 0.6:
        m = f'{sir(rng)}\'nin vergi karşılığı düşüldükten sonraki dönem net kârı {tl(t)} olarak belirlenmiştir. Dönem net kârı bilançoya aktarılacaktır.'
        k = K([(692, t)], [(590, t)])
        y = [k.ters(), K([(690, t)], [(590, t)]), K([(692, t)], [(570, t)]), K([(692, t)], [(540, t)]), K([(692, t)], [(500, t)])]
        a = 'Dönem net kârı 692 hesabından 590 Dönem Net Kârı hesabına aktarılır: 692 borç / 590 alacak.'
        return S('donem_kari', 'Dönem kârı', m, k, y, cel=[690, 570, 540, 691], acik=a, imza=(t,), aile='kar')
    m = f'{sir(rng)}\'nin cari dönem faaliyetleri sonucunda {tl(t)} dönem net zararı oluşmuştur. Zarar bilançoya aktarılacaktır.'
    k = K([(591, t)], [(692, t)])
    y = [k.ters(), K([(580, t)], [(692, t)]), K([(591, t)], [(690, t)]), K([(689, t)], [(692, t)]), K([(591, t)], [(500, t)])]
    a = 'Dönem net zararı 692 hesabından 591 Dönem Net Zararı (−) hesabına aktarılır: 591 borç / 692 alacak.'
    return S('donem_zarari', 'Dönem kârı', m, k, y, cel=[580, 690, 689, 570], acik=a, imza=(t,), aile='kar')


OZKAYNAK = [('kurulus', kurulus, 1.1), ('artirim_prim', artirim_prim, 1.4), ('yasal_yedek', yasal_yedek, 1.3), ('ic_kaynak', ic_kaynak, 0.8),
            ('ayni_sermaye', ayni_sermaye, 0.7), ('donem_kari', donem_kari, 0.8)]


# ============================================================== DÖNEM SONU
def gelecek_ay_gider(rng):
    v = rng.choice(['kalan', 'sigorta'])
    if v == 'kalan':
        B = r(rng, 20_000, 200_000, 4_000)
        X = r(rng, 2_000, B - 2_000, 2_000)
        if 2 * X == B:
            X += 2_000
        m = (f'{sir(rng)}\'nin dönem sonunda 180 Gelecek Aylara Ait Giderler hesabında genel yönetim faaliyetlerine ait {tl(B)} kalan bulunmaktadır. '
             f'Bu tutarın {tl(X)}\'lik kısmı izleyen dönemi, kalanı cari dönemi ilgilendirmektedir.')
        k = K([(770, B - X)], [(180, B - X)])
        y = [K([(770, X)], [(180, X)]), k.ters(), K([(770, B)], [(180, B)]), K([(280, X)], [(180, X)]), K([(760, B - X)], [(180, B - X)])]
        a = f'Cari döneme ait {tl(B - X)} gider yazılır (770 borç / 180 alacak); 180 hesabında izleyen döneme ait {tl(X)} kalır.'
        return S('gelecek_ay_gider_1', 'Gelecek dönem gelir ve giderleri', m, k, y, cel=[280, 760, 381, 380], acik=a, c='2026/1',
                 hesap=[('Dönem sonu kaydından sonra 180 Gelecek Aylara Ait Giderler hesabının kalanı kaç TL olmalıdır?', X, [B - X, B, 0, B + X], a)],
                 imza=(B, X), aile='gelecek')
    T = r(rng, 12_000, 240_000, 12_000)
    ay = rng.choice([3, 4, 5, 7, 8, 9, 10])
    bas = AY[12 - ay]
    cari = T * ay / 12
    m = f'{sir(rng)}, 1 {bas} 2026 tarihinde merkez binası için 12 aylık yangın sigortası poliçesi yaptırmış ve {tl(T)} primi peşin ödeyerek 180 hesabına kaydetmiştir.'
    k = K([(770, cari)], [(180, cari)])
    y = [K([(770, T - cari)], [(180, T - cari)]), K([(770, T)], [(180, T)]), k.ters(), K([(770, cari)], [(280, cari)]), K([(770, cari)], [(381, cari)])]
    a = f'Cari döneme düşen pay = {tl(T)} × {ay}/12 = {tl(cari)}; 770 borç / 180 alacak. Kalan {tl(T - cari)} izleyen döneme aittir.'
    return S('gelecek_ay_gider_2', 'Gelecek dönem gelir ve giderleri', m, k, y, cel=[280, 381, 760, 380], acik=a,
             soru_kayit='31 Aralık 2026 tarihinde yapılması gereken kayıt aşağıdakilerden hangisidir?',
             hesap=[('31 Aralık 2026 itibarıyla gider yazılması gereken tutar kaç TL\'dir?', cari, [T - cari, T, T / 12, cari + T / 12], a)], imza=(T, ay), aile='gelecek')


def gelecek_yil_gider(rng):
    T = r(rng, 24_000, 480_000, 24_000)
    m = (f'{sir(rng)}, 1 Ocak 2026\'da depo binası için 24 aylık kira bedeli olarak {tl(T)} peşin ödemiş; 12 aylık kısmını 180, kalanını 280 Gelecek Yıllara Ait Giderler '
         f'hesabına kaydetmiştir. 2026 sonunda cari yıl payı gider yazılmıştır; 2027 yılına ait kısım için sınıflandırma kaydı yapılacaktır.')
    h = T / 2
    k = K([(180, h)], [(280, h)])
    y = [k.ters(), K([(770, h)], [(280, h)]), K([(180, T)], [(280, T)]), K([(280, h)], [(380, h)]), K([(180, h)], [(480, h)])]
    a = 'Bilanço tarihinden itibaren 12 ay içinde gidere dönüşecek kısım uzun vadeliden kısa vadeliye aktarılır: 180 borç / 280 alacak.'
    return S('gelecek_yil_gider', 'Gelecek dönem gelir ve giderleri', m, k, y, cel=[770, 380, 480, 381], acik=a, imza=(T,), aile='gelecek')


def gelir_tahakkuk(rng):
    t = r(rng, 5_000, 80_000, 500)
    m = f'{sir(rng)}, kiraya verdiği bir deponun Aralık ayı kira bedeli olan {tl(t)}\'yi henüz tahsil edememiştir. Döneme ait gelir kayıtlara alınacaktır (KDV ve stopaj dikkate alınmayacaktır).'
    k = K([(181, t)], [(649, t)])
    y = [K([(180, t)], [(649, t)]), K([(181, t)], [(380, t)]), k.ters(), K([(102, t)], [(649, t)]), K([(181, t)], [(600, t)])]
    a = 'Döneme ait olup henüz tahsil edilmeyen gelirler 181 Gelir Tahakkukları hesabına borç, ilgili gelir hesabına (esas faaliyet dışı kira geliri: 649) alacak yazılır.'
    return S('gelir_tahakkuk', 'Tahakkuklar', m, k, y, cel=[180, 380, 600, 102], acik=a, imza=(t,), aile='tahakkuk')


def gider_tahakkuk(rng):
    t = r(rng, 5_000, 80_000, 500)
    m = f'{sir(rng)}, merkez ofisinin Aralık ayı kira bedeli olan {tl(t)}\'yi dönem sonu itibarıyla ödememiştir; ödeme Ocak ayında yapılacaktır (KDV ve stopaj dikkate alınmayacaktır).'
    k = K([(770, t)], [(381, t)])
    y = [K([(770, t)], [(380, t)]), K([(180, t)], [(381, t)]), k.ters(), K([(770, t)], [(102, t)]), K([(770, t)], [(181, t)])]
    a = 'Döneme ait olup henüz ödenmeyen giderler 381 Gider Tahakkukları hesabına alacak, ilgili gider hesabına (770) borç yazılır.'
    return S('gider_tahakkuk', 'Tahakkuklar', m, k, y, cel=[380, 180, 181, 373], acik=a, imza=(t,), aile='tahakkuk')


def gelecek_ay_gelir(rng):
    T = r(rng, 12_000, 240_000, 12_000)
    ay = rng.choice([2, 3, 4, 5])
    bas = AY[12 - ay]
    cari = T * ay / 12
    m = f'{sir(rng)}, 1 {bas} 2026\'da kiraya verdiği işyerinin 12 aylık kirası olan {tl(T)}\'yi peşin tahsil ederek 380 Gelecek Aylara Ait Gelirler hesabına kaydetmiştir.'
    k = K([(380, cari)], [(649, cari)])
    y = [K([(380, T - cari)], [(649, T - cari)]), k.ters(), K([(380, T)], [(649, T)]), K([(180, cari)], [(649, cari)]), K([(380, cari)], [(181, cari)])]
    a = f'Cari döneme ait kira geliri = {tl(T)} × {ay}/12 = {tl(cari)}; 380 borç / 649 alacak. Kalan tutar izleyen döneme ait gelir olarak 380\'de kalır.'
    return S('gelecek_ay_gelir', 'Gelecek dönem gelir ve giderleri', m, k, y, cel=[180, 181, 480, 600], acik=a,
             soru_kayit='31 Aralık 2026 tarihinde yapılması gereken kayıt aşağıdakilerden hangisidir?',
             hesap=[('Dönem sonu kaydından sonra 380 hesabının kalanı kaç TL olur?', T - cari, [cari, T, T / 12, T - cari - T / 12], a)], imza=(T, ay), aile='gelecek')


def yansitma(rng):
    hes = rng.choice([(760, 761, 631, 'Pazarlama, Satış ve Dağıtım Giderleri'), (770, 771, 632, 'Genel Yönetim Giderleri'), (780, 781, 660, 'Finansman Giderleri')])
    t = r(rng, 20_000, 500_000, 1_000)
    m = f'7/A seçeneğini kullanan {sir(rng)}\'nin dönem içinde {hes[0]} {hes[3]} hesabında {tl(t)} gider toplanmıştır. Dönem sonunda gider, gelir tablosu hesabına yansıtılacaktır.'
    k = K([(hes[2], t)], [(hes[1], t)])
    y = [k.ters(), K([(hes[2], t)], [(hes[0], t)]), K([(hes[1], t)], [(hes[0], t)]), K([(690, t)], [(hes[1], t)]),
         K([(632 if hes[2] != 632 else 631, t)], [(hes[1], t)])]
    a = f'7/A\'da giderler dönem içinde 7 sınıfında toplanır; dönem sonunda gelir tablosu hesabı ({hs(hes[2])}) borçlandırılıp yansıtma hesabı ({hes[1]}) alacaklandırılır. Ardından {hes[0]} ile {hes[1]} karşılıklı kapatılır.'
    return S('yansitma', 'Yansıtma ve kapanış', m, k, y, cel=[690, hes[0], 632 if hes[2] != 632 else 631, 692], acik=a, imza=(hes[0], t), aile='yansitma')


def kapanis(rng):
    t = r(rng, 100_000, 3_000_000, 10_000)
    hes = rng.choice([(600, 'gelir'), (642, 'gelir'), (621, 'gider'), (632, 'gider'), (660, 'gider'), (649, 'gelir')])
    m = f'{sir(rng)}\'nin dönem sonunda {hs(hes[0])} hesabının kalanı {tl(t)}\'dir. Gelir tablosu hesapları 690 Dönem Kârı veya Zararı hesabına devredilerek kapatılacaktır.'
    if hes[1] == 'gelir':
        k = K([(hes[0], t)], [(690, t)])
        a = 'Gelir hesapları alacak kalanı verir; kapatılırken borçlandırılır ve 690 hesabına alacak yazılır.'
    else:
        k = K([(690, t)], [(hes[0], t)])
        a = 'Gider ve indirim hesapları borç kalanı verir; kapatılırken alacaklandırılır ve 690 hesabına borç yazılır.'
    y = [k.ters(), k.degis(690, 692), k.degis(690, 590), k.degis(690, 570)]
    y.append(k.degis(690, 691))
    return S('kapanis', 'Yansıtma ve kapanış', m, k, y, cel=[692, 590, 570, 691], acik=a, imza=(hes[0], t), aile='yansitma',
             yasak_bicim=('borc', 'alacak'))


DONEM_SONU = [('gelecek_ay_gider', gelecek_ay_gider, 1.5), ('gelecek_yil_gider', gelecek_yil_gider, 0.8), ('gelir_tahakkuk', gelir_tahakkuk, 1.0),
              ('gider_tahakkuk', gider_tahakkuk, 1.0), ('gelecek_ay_gelir', gelecek_ay_gelir, 1.0), ('yansitma', yansitma, 1.0), ('kapanis', kapanis, 0.8),
              ('kredi_tahakkuk', kredi_tahakkuk, 0.3), ('mevduat_tahakkuk', mevduat_tahakkuk, 0.25), ('kv_karsilik', kv_karsilik, 0.25), ('kdv_mahsup', kdv_mahsup, 0.25)]


# ============================================================== GELİR TABLOSU
def gelir_tablosu(rng):
    bs = r(rng, 2_000_000, 9_000_000, 100_000)
    iade = r(rng, 20_000, 200_000, 10_000)
    isk = r(rng, 10_000, 100_000, 10_000)
    smm = int(bs * rng.choice([0.55, 0.6, 0.65, 0.7]) / 10_000) * 10_000
    arge = rng.choice([0, r(rng, 20_000, 100_000, 10_000)])
    paz = r(rng, 80_000, 400_000, 10_000)
    gyg = r(rng, 80_000, 400_000, 10_000)
    faiz = r(rng, 10_000, 120_000, 10_000)
    kmb = r(rng, 5_000, 80_000, 5_000)
    kom = r(rng, 5_000, 50_000, 5_000)
    karsilik = r(rng, 10_000, 80_000, 5_000)
    fin = r(rng, 30_000, 300_000, 10_000)
    odg = r(rng, 5_000, 90_000, 5_000)
    odz = r(rng, 5_000, 60_000, 5_000)
    net_s = bs - iade - isk
    brut = net_s - smm
    faal = brut - arge - paz - gyg
    olagan = faal + faiz + kmb - kom - karsilik - fin
    donem = olagan + odg - odz
    vergi = round(donem * 0.25) if donem > 0 else 0
    net = donem - vergi
    m = (f'{sir(rng)}\'nin dönem verileri (TL): yurtiçi satışlar {sayi(bs)}, satıştan iadeler {sayi(iade)}, satış iskontoları {sayi(isk)}, satılan ticari mallar maliyeti {sayi(smm)}, '
         + (f'araştırma-geliştirme giderleri {sayi(arge)}, ' if arge else '') +
         f'pazarlama giderleri {sayi(paz)}, genel yönetim giderleri {sayi(gyg)}, faiz gelirleri {sayi(faiz)}, kambiyo kârları {sayi(kmb)}, komisyon giderleri {sayi(kom)}, '
         f'karşılık giderleri {sayi(karsilik)}, kısa vadeli borçlanma giderleri {sayi(fin)}, diğer olağandışı gelir ve kârlar {sayi(odg)}, diğer olağandışı gider ve zararlar {sayi(odz)}. '
         f'Kurumlar vergisi oranı %25\'tir (vergi matrahı ticari kâra eşittir).')
    a = (f'Net satışlar = {sayi(bs)} − {sayi(iade)} − {sayi(isk)} = {sayi(net_s)}; brüt satış kârı = {sayi(net_s)} − {sayi(smm)} = {sayi(brut)}; '
         f'faaliyet kârı = {sayi(brut)} − {sayi(arge + paz + gyg)} = {sayi(faal)}; olağan kâr = {sayi(faal)} + {sayi(faiz + kmb)} − {sayi(kom + karsilik)} − {sayi(fin)} = {sayi(olagan)}; '
         f'dönem kârı = {sayi(olagan)} + {sayi(odg)} − {sayi(odz)} = {sayi(donem)}; vergi = {sayi(vergi)}; dönem net kârı = {sayi(net)}.')
    sor = [('Net satışlar kaç TL\'dir?', net_s, [bs, bs - iade, bs - isk, brut, net_s + iade]),
           ('Brüt satış kârı kaç TL\'dir?', brut, [bs - smm, net_s, faal, brut + iade, brut - paz]),
           ('Faaliyet kârı kaç TL\'dir?', faal, [brut, olagan, faal - fin, brut - paz, faal + faiz]),
           ('Olağan kâr kaç TL\'dir?', olagan, [faal, donem, olagan + fin, faal + faiz + kmb, olagan - odz]),
           ('Dönem kârı (vergi öncesi) kaç TL\'dir?', donem, [olagan, net, donem + odz, donem - odg, faal]),
           ('Dönem net kârı kaç TL\'dir?', net, [donem, olagan - vergi, net + vergi / 5, donem * 0.8, net - odg])]
    sor = [(s_, d, c, a) for s_, d, c in sor if d > 0]
    return S('gelir_tablosu', 'Gelir tablosu', m, None, [], acik=a, ref='MSUGT — Gelir tablosu', hesap=sor,
             imza=(bs, iade, isk, smm, arge, paz, gyg, faiz, kmb, kom, karsilik, fin, odg, odz), aile='gt')


GELIR_TABLOSU = [('gelir_tablosu', gelir_tablosu, 3.0), ('aralikli_smm', aralikli_smm, 0.4), ('kapanis', kapanis, 0.3), ('yansitma', yansitma, 0.3)]
