"""8 dersin soru paketlerini yeniden üretir → src/dersler/<kod>.json (üretici + duzen.py: konu testleri,
deneme sınavları ve hap bilgiler)
Kullanım (proje kökünden):  python3 tools/smmm/hepsi.py   ya da   npm run sorular
Yalnızca bazı dersler için:  python3 tools/smmm/hepsi.py spk vergi
Üreticiler sabit tohumla çalışır; girdiler değişmedikçe her seferinde aynı sorular çıkar."""
import pathlib
import subprocess
import sys

KOK = pathlib.Path(__file__).resolve().parents[2]
SMMM = KOK / 'tools' / 'smmm'
DERSLER = ['finansal', 'maliyet', 'hukuk', 'spk', 'fta', 'denetim', 'vergi', 'meslek']


def uret(kod):
    uret_ham(kod)
    # testleri konu testleri + deneme sınavları olarak diz, hap bilgileri ekle
    subprocess.run([sys.executable, str(SMMM / 'duzen.py'), kod], check=True, cwd=KOK, stdout=subprocess.DEVNULL)


def uret_ham(kod):
    if kod == 'vergi':  # vergi üreticisi ayrı klasörde: önce out/questions.json, sonra paket
        subprocess.run([sys.executable, 'compose2.py'], check=True, cwd=KOK / 'tools' / 'soru-uretici',
                       stdout=subprocess.DEVNULL)
        subprocess.run([sys.executable, str(SMMM / 'paketle.py'), 'vergi'], check=True, cwd=KOK)
    else:
        subprocess.run([sys.executable, str(SMMM / f'{kod}.py'), '--yaz'], check=True, cwd=KOK,
                       stdout=subprocess.DEVNULL)
        print('yazıldı', f'src/dersler/{kod}.json')


if __name__ == '__main__':
    secilen = sys.argv[1:] or DERSLER
    bilinmeyen = [k for k in secilen if k not in DERSLER]
    if bilinmeyen:
        sys.exit(f"Bilinmeyen ders: {', '.join(bilinmeyen)} (geçerli: {', '.join(DERSLER)})")
    for kod in secilen:
        uret(kod)
