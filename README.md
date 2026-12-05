# SMMM Yeterlilik'e Hazırlanıyorum – çok dersli soru bankası (iOS + Android)

Mağaza adı: *Yeterlilik'e Hazırlanıyorum* · ana ekran adı: *SMMM Hazırlık* · kimlik: `com.smmmyeterlilik.sorubankasi`

SMMM yeterlilik sınavının her dersi için 1000 soru (önce 32 konu testi, sonra 18 deneme sınavı; hepsi 20 soruluk), konu
çalışma, yanlışlarım, konu bazında istatistik, sınav öncesi hap bilgiler, çıkmış sınav analizi, yanlış cevaplarda
“Anlamadım” ile açılan baştan anlatım ve test sonu özeti içeren, tamamen çevrimdışı çalışan mobil uygulama. [Capacitor 8](https://capacitorjs.com) ile tek
kod tabanından iOS ve Android'e derlenir.

**Mağazaya çıkarmak için: [YAYINLAMA_REHBERI.md](YAYINLAMA_REHBERI.md)**

Dersler (8/8 tamam): Finansal Muhasebe · Maliyet Muhasebesi · Hukuk · Sermaye Piyasası Mevzuatı (1. oturum) · Finansal
Tablolar ve Analizi · Muhasebe Denetimi · Vergi Mevzuatı ve Uygulaması · Meslek Hukuku (2. oturum) — toplam 8.000 soru.

## Geliştirme

Gereksinimler: Node.js 22+, Python 3 (yalnızca soru üreticileri için).

```bash
npm ci            # bağımlılıklar
npm run build     # src/ → www/ (fontlar gömülü, internetsiz); src/dersler/*.json → www/ders/ + www/dersler.json
npx cap sync      # www/ ve eklentileri android/ ve ios/ projelerine aktarır
npm run assets    # assets/ klasöründeki simge ve açılış ekranını yerel projelere işler
```

Tarayıcıda denemek için `www/` klasörünü herhangi bir yerel sunucuyla açman yeterli (ör. `npx serve www`).

## Yapı

- `src/index.html` – arayüz ve uygulama mantığı · `src/native.js` – yerel köprü (kalıcı depolama, titreşim, geri tuşu)
- `src/dersler/<kod>.json` – her ders için `{meta, q}`: ders bilgisi, çıkmış soru analizi ve 1000 soru
- Soru üreticileri: `tools/smmm/motor.py` (ortak motor), `tools/smmm/banka/*.txt` (madde bankaları),
  `tools/smmm/<kod>.py` (ders üreticisi; `--yaz` ile `src/dersler/<kod>.json` yazar). Vergi: `tools/soru-uretici` +
  `python3 tools/smmm/paketle.py vergi`. Ardından `tools/smmm/duzen.py` testleri konu testi + deneme olarak dizer ve
  `tools/smmm/hap/<kod>.txt` hap bilgilerini ekler. Hepsini birden: `npm run sorular` (`tools/smmm/hepsi.py`; sabit tohum,
  aynı çıktı)
- Baştan anlatımlar: `tools/ai/basit_uret.py` her soru için sade anlatım + “Akılda tut” kuralını Claude Message Batches
  API ile bir kez üretir, doğrular (harfle şık atfı, kaynakta olmayan sayı, işlem sonucu, doğru cevap) ve
  `src/basit/<kod>.json` dosyasına yazar; anlatımlar sorunun içerik özetine (`h`, `duzen.py` yazar) bağlıdır. GitHub'da
  `.github/workflows/basit-anlatim.yml` ile çalışır (sır: `ANTHROPIC_API_KEY`); `build.mjs` yalnız güncel sorularınkileri
  `www/basit/`e kopyalar. Uygulama bu dosyalar olmadan da çalışır.
- Mağaza görselleri: `tools/marka/` (`render.py` simge/açılış/öne çıkan görsel; `yakala.py` + `ekranlar.py` ekran görüntüleri)
- Uygulama kimliği: `com.smmmyeterlilik.sorubankasi` · ana ekran adı "SMMM Hazırlık" · Android hedef API 36, en düşük
  API 24 · iOS 15+, yalnızca iPhone
- Gizlilik: veri toplanmaz, ağ isteği yoktur; ilerleme ders başına cihazda (`localStorage` + Capacitor Preferences)
  saklanır.

## Derleme hatları

- `.github/workflows/android.yml` – imzalı AAB (Google Play)
- `.github/workflows/anahtar-olustur.yml` – tek seferlik Android yükleme anahtarı üretimi
- `.github/workflows/basit-anlatim.yml` – baştan anlatımların üretimi (Claude API, toplu iş)
- `codemagic.yaml` – iOS IPA → App Store Connect (ve isteğe bağlı Android)

Gizli bilgiler (anahtar, parola, API anahtarı) depoya konmaz; GitHub sırlarında ve Codemagic'te saklanır.
