# Yeterlilik'e Hazırlanıyorum – Yayınlama Rehberi

Bu rehber, projeyi Mac'e veya Android Studio'ya ihtiyaç duymadan App Store ve Google Play'e çıkarmak için gereken adımları sırayla anlatır. Derlemeler bulutta yapılır: Android için GitHub Actions, iOS için Codemagic.

| | Ücret | Not |
|---|---|---|
| Apple Developer Program | 99 USD / yıl | Bireysel kayıt; onay 1–2 gün sürebilir |
| Google Play Console | 25 USD, tek sefer | Kimlik doğrulaması istenir |
| GitHub | Ücretsiz | Özel (private) depo |
| Codemagic | Ücretsiz | Kişisel hesapta ayda 500 dakika macOS; bir iOS derlemesi ~15 dk |

**Takvim:** iOS genelde 1 hafta içinde yayına çıkar. Google Play'de 13 Kasım 2023'ten sonra açılmış **kişisel** hesaplar, üretime çıkmadan önce **en az 12 test kullanıcısıyla 14 gün kesintisiz kapalı test** yapmak zorunda. Bu yüzden Android'e erken başla. Şirket adına (D-U-N-S numarasıyla) açılan kuruluş hesabı bu şarttan muaftır.

---

## 0. Önce karar ver (sonradan değişmez)

- **Adlar:** Mağaza adı *Yeterlilik'e Hazırlanıyorum* (alt başlıkta "SMMM" geçer), uygulama içindeki başlık *SMMM Yeterlilik'e Hazırlanıyorum*, telefonun ana ekranındaki ad *SMMM Hazırlık*. Ana ekran adı `capacitor.config.json` (`appName`), `android/app/src/main/res/values/strings.xml` ve `ios/App/App/Info.plist` (`CFBundleDisplayName`) dosyalarındadır.
- **Uygulama kimliği:** `com.smmmyeterlilik.sorubankasi` — mağazaya ilk yüklemeden sonra değiştirilemez. Değiştirilecekse ilk yüklemeden önce değiştirilmeli (`capacitor.config.json`, Android ve iOS projeleri, `codemagic.yaml`).
- **Eski "Vergi 1000" hazırlığı:** Proje önce yalnızca Vergi dersi için `com.vergimevzuati.sorubankasi` kimliğiyle hazırlanmıştı. O kimlikle Apple'da App ID veya Play Console'da uygulama oluşturduysan kullanma; bu rehberdeki yeni kimlikle baştan oluştur. Eski adla açtığın destek deposu, Codemagic API anahtarı veya Android anahtar sırları varsa aşağıdaki yeni adlarla yeniden oluştur.
- **Ücretsiz mi, ücretli mi:** Google Play'de ücretsiz yayınlanan uygulama sonradan ücretliye çevrilemez (uygulama içi satın alma eklenebilir). App Store'da fiyat her zaman değiştirilebilir.
- **İçerik kontrolü:** Yayından önce soruların ders bazında bir uzman tarafından gözden geçirilmesi önerilir. Hata bildirimleri için destek sayfasında e-posta adresi yer alır.

## 1. Yer tutucuları doldur

Şu dosyalarda `[[E-POSTA]]`, `[[AD SOYAD]]` ve `[[KULLANICI]]` (GitHub kullanıcı adın) ifadelerini kendi bilgilerinle değiştir:

- `site/index.html`, `site/gizlilik.html`
- `store/google-play/GOOGLE_PLAY.md`, `store/app-store/APP_STORE.md`

## 2. Projeyi GitHub'a yükle (özel depo)

1. github.com'da hesap aç, **GitHub Desktop** uygulamasını kur ve giriş yap.
2. GitHub Desktop → **File › Add local repository** → zip'ten çıkardığın `smmm-yeterlilik` klasörünü seç → "create a repository" bağlantısına tıkla → **Create repository**.
3. **Publish repository** → **Keep this code private** işaretli kalsın → Publish.
4. Sonraki her değişiklikte: GitHub Desktop'ta özet yaz → **Commit to main** → **Push origin**.

## 3. Destek ve gizlilik sayfasını yayınla (iki mağaza da ister)

1. GitHub'da **herkese açık** yeni bir depo oluştur: `smmm-yeterlilik-destek`.
2. Depoda **Add file › Upload files** → `site` klasöründeki 3 dosyayı (`index.html`, `gizlilik.html`, `stil.css`) yükle → Commit.
3. **Settings › Pages** → Source: *Deploy from a branch* → Branch: `main` / `(root)` → Save.
4. Birkaç dakika sonra adresler hazır olur:
   - Destek: `https://KULLANICI.github.io/smmm-yeterlilik-destek/`
   - Gizlilik: `https://KULLANICI.github.io/smmm-yeterlilik-destek/gizlilik.html`

## 4. Baştan anlatımları üret (bir kez, yayından önce)

Yanlış cevaplanan soruda “Anlamadım”a dokunulunca açılan sade anlatımlar ve “Akılda tut” kuralları Claude API ile **bir kez** üretilip `src/basit/` klasörüne kaydedilir. Uygulama bunları içinde taşır; çalışırken internete bağlanmaz, API anahtarı uygulamaya girmez. Üretilmeden de uygulama çalışır, o durumda “Anlamadım” ilgili hap bilgilerini gösterir; mağaza metni bu özelliği anlattığı için yayından önce üret.

| | |
|---|---|
| Maliyet | Sonnet 5.5 ile 8.000 sorunun tamamı ≈ 25–35 USD (toplu iş yarı fiyat); 20 soruluk pilot ≈ 0,10 USD |
| Süre | Pilot birkaç dakika; tamamı çoğunlukla 1 saat içinde biter |

1. **Hesap ve kredi:** console.anthropic.com → hesap aç → **Billing** → 40–50 USD kredi yükle.
2. **API anahtarı:** Console → **API keys** → **Create key** → anahtarı kopyala (yalnız bir kez gösterilir).
3. **GitHub sırrı:** özel deponda **Settings › Secrets and variables › Actions › New repository secret** → Name: `ANTHROPIC_API_KEY`, Secret: anahtar → **Add secret**.
4. **Pilot:** **Actions › Baştan anlatım üret › Run workflow** → `sinir` 20 kalsın → **Run workflow**. Bitince çalıştırmanın **Summary** sayfasında örnek anlatımları, ret nedenlerini ve gerçek maliyeti oku.
5. **Hepsi:** Beğendiysen aynı iş akışını `sinir` **0** ile çalıştır. Her anlatım otomatik denetlenir (şıklara harfle atıf, kaynakta olmayan sayı, yanlış işlem sonucu, doğru cevabı söylememe, eksik “Akılda tut” satırı); geçmeyenler bir kez düzeltme notuyla yeniden istenir. Sonuçlar `src/basit/*.json` olarak depoya kendiliğinden kaydedilir. Süre yetmezse iş akışını yeniden çalıştırmak kaldığı yerden sürdürür.
6. GitHub Desktop'ta **Fetch origin** → **Pull origin** ile yerel kopyanı güncelle; sonra Android ve iOS derlemelerini (adım 5 ve 6) çalıştır.
7. İş bitince anahtarı Console'dan silebilirsin. Sonradan soru eklenir ya da değişirse iş akışını `sinir` 0 ile yeniden çalıştırmak yalnız eksik olanları üretir (her anlatım sorunun içerik özetine bağlıdır; değişen sorunun eski anlatımı uygulamada gösterilmez).

**Kontrol:** Otomatik denetim bir uzman okumasının yerini tutmaz; pilot örneklerini ve her dersten birkaç anlatımı telefonda oku. Hatalı bir anlatım görürsen altındaki **anlatım kodunu** `src/basit/<ders>.json` dosyasında arat (GitHub'da dosyayı açıp kalem simgesiyle düzenleyebilirsin), o satırı sil ve iş akışını yeniden çalıştır: o soru için yeni anlatım üretilir. Yerel bilgisayarda aynı işler `python3 tools/ai/basit_uret.py tahmin`, `calistir` ve `kontrol` komutlarıyla yapılır.

## 5. Android (Google Play)

### 5.1 Yükleme anahtarını oluştur (bir kez)
1. Özel depoda **Settings › Secrets and variables › Actions › New repository secret**:
   - `ANDROID_KEYSTORE_PASSWORD` → en az 8 karakterlik güçlü bir parola (bir yere not et)
   - `ANDROID_KEY_ALIAS` → `smmm`
2. **Actions** sekmesi → **Android yükleme anahtarı oluştur** → **Run workflow**.
3. İş bitince çalıştırma sayfasının altındaki **android-yukleme-anahtari** dosyasını indir ve aç:
   - `upload.jks` → **güvenli bir yerde sakla** (bulut + harici disk). Her güncellemede bu anahtar gerekir.
   - `upload.jks.base64.txt` → içeriğini kopyala ve yeni bir sır olarak ekle: `ANDROID_KEYSTORE_BASE64`.

### 5.2 Yayın dosyasını (AAB) üret
**Actions › Android AAB › Run workflow** → ~6–8 dakika → çalıştırma sayfasından `smmm-aab-N` dosyasını indir (içinde `app-release.aab`).

### 5.3 Play Console
1. play.google.com/console → geliştirici hesabını aç (kişisel), kimliğini doğrula.
2. **Uygulama oluştur** → bilgiler `store/google-play/GOOGLE_PLAY.md` içinde.
3. **Uygulama içeriği** beyanlarını aynı dosyadaki tabloya göre doldur (gizlilik URL'si, reklam yok, 18+, veri toplanmıyor…).
4. **Ana mağaza girişi:** metinleri kopyala; `simge-512.png`, `one-cikan-gorsel-1024x500.png` ve `ekran/` klasöründeki 8 görseli (`01-dersler` … `08-karanlik`) sırayla yükle.
5. **Test › Kapalı test** → yeni sürüm → **Play Uygulama İmzalama**'yı kabul et (Google uygulama imzalama anahtarını saklar; senin `upload.jks` dosyan yükleme anahtarıdır) → AAB'yi yükle → test kullanıcıları için bir e-posta listesi oluştur (en az 12 Gmail adresi) → incelemeye gönder.
6. Test kullanıcıları katılım bağlantısından teste katılıp uygulamayı yüklesin ve **14 gün boyunca testten çıkmasın**.
7. 14 gün dolunca **Kontrol paneli › Üretim erişimine başvur** → soruları cevapla → onaydan sonra **Üretim** sürümü oluştur (aynı AAB'yi seçebilirsin).

## 6. iOS (App Store)

### 6.1 Apple tarafı (tarayıcıdan, Mac gerekmez)
1. developer.apple.com/programs → **Bireysel** olarak Apple Developer Program'a kaydol (iki adımlı doğrulamalı Apple hesabı gerekir).
2. developer.apple.com/account → **Certificates, Identifiers & Profiles › Identifiers › +** → *App IDs* → *App* → Açıklama: `SMMM Hazirlik` (bu alan kesme işareti ve Türkçe karakter kabul etmez), Bundle ID (Explicit): `com.smmmyeterlilik.sorubankasi` → ek özellik seçmeden kaydet.
3. appstoreconnect.apple.com → **Uygulamalar › + › Yeni Uygulama** → bilgiler `store/app-store/APP_STORE.md` içinde. Oluşunca **Uygulama Bilgileri › Apple Kimliği** numarasını not et.
4. **Kullanıcılar ve Erişim › Entegrasyonlar › App Store Connect API** → **+** → ad: `Codemagic`, erişim: **App Manager** → **Generate** → `.p8` dosyasını indir (yalnızca bir kez indirilebilir); **Issuer ID** ve **Key ID**'yi not et.

### 6.2 Codemagic kurulumu
1. codemagic.io → **GitHub ile giriş** → **Add application** → özel depoyu seç → proje türü sorulursa *Ionic Capacitor App* seç (derleme ayarları depodaki `codemagic.yaml` dosyasından okunur).
2. Ayarlarda **Integrations › Developer Portal › Connect** → API key name: **`SMMM ASC`** (codemagic.yaml'daki adla aynı olmalı), Issuer ID, Key ID ve `.p8` dosyası → Save.
3. **codemagic.yaml settings › Code signing identities › iOS certificates › Generate certificate** → Reference name: `smmm_dagitim`, tür: *Apple Distribution*, API anahtarı: `SMMM ASC` → Create. Sertifika dosyasını ve parolasını **hemen indir/kaydet** (yalnızca bir kez gösterilir).
4. developer.apple.com → **Profiles › +** → *App Store Connect* → App ID: `com.smmmyeterlilik.sorubankasi` → sertifika: bir önceki adımda oluşan Apple Distribution → Ad: `SMMM AppStore` → Generate.
5. Codemagic → **Code signing identities › iOS provisioning profiles › Fetch profiles** → `SMMM AppStore` profilini seç → Reference name: `smmm_profil` → **Download selected**.

### 6.3 İlk iOS derlemesi
1. `codemagic.yaml` dosyasında `APP_STORE_APPLE_ID: 0000000000` satırına 6.1/3'te not ettiğin numarayı yaz → GitHub Desktop'ta commit + push.
2. Codemagic → **Start new build** → workflow: **iOS – TestFlight / App Store** → ~15 dakika.
3. Derleme App Store Connect'e yüklenir. İşlenmesi 10–30 dakika sürer; workflow derlemeyi TestFlight beta incelemesine de gönderir. İnceleme onaylandıktan sonra TestFlight'ta **Dış Testler** grubuna derlemeyi ekle ve grubun **Public Link** ayarını aç; testerlar bu bağlantıdan katılabilir. İlk onay Apple incelemesi gerektirebilir. Kendi cihazında TestFlight uygulamasıyla deneyebilirsin (hesap sahibi olarak iç test kullanıcısısın).

### 6.4 İncelemeye gönder
App Store Connect → uygulama → **1.0.0 sürümü**:
- Metinler: `store/app-store/APP_STORE.md`
- Ekran görüntüleri: `store/app-store/ekran-6.9in/` (8 adet, `01-dersler` … `08-karanlik` sırasıyla)
- **Uygulama Gizliliği:** "Veri toplamıyoruz"
- **Yaş derecelendirmesi:** tüm cevaplar Yok/Hayır
- **Fiyat ve Kullanılabilirlik:** Ücretsiz · yalnızca Türkiye
- **Derleme:** Codemagic'in yüklediği derlemeyi seç
- **App Review bilgileri:** oturum açma gerekmiyor; notlar APP_STORE.md'de
- **İncelemeye Gönder.** İnceleme genelde 1–3 gün sürer.

## 7. Güncelleme yayınlamak

1. Sürüm adını artır:
   - Android: `android/app/build.gradle` → `versionName "1.0.1"`
   - iOS: `ios/App/App.xcodeproj/project.pbxproj` → iki satırdaki `MARKETING_VERSION = 1.0.1;`
   - Uygulamadaki "Sürüm 1.0.0" yazısı: `src/index.html` (Hakkında bölümünün sonu)
2. `npm run sync` ile web paketini derle ve yerel projelere kopyala.
3. Derleme numaraları otomatik artar (Android: GitHub çalıştırma numarası + 1000; iOS: TestFlight'taki son numara + 1).
4. Commit + push → Android AAB ve iOS derlemesini yeniden çalıştır → mağazalarda yeni sürüm oluştur.

**Android için tek bir yol kullan:** Hem GitHub Actions hem Codemagic ile Android derlersen sürüm kodları çakışabilir. Bu rehber GitHub Actions'ı esas alır.

## 8. Olası ret nedenleri ve önlemler

- **Apple 4.2 – Minimum işlevsellik:** "Web sitesinin paketlenmiş hali" görülürse reddedilebilir. Uygulamada önlem olarak tüm içerik (8 ders, 8.000 soru) pakette ve internetsiz çalışıyor, ilerleme ders başına kalıcı saklanıyor, yerel titreşim, açılış ekranı ve karanlık mod var. Ret gelirse Çözüm Merkezi'nden bu özellikleri anlatarak yanıt ver; gerekirse günlük çalışma hatırlatıcısı (yerel bildirim) eklenebilir.
- **Apple 5.1.1 / Google gizlilik:** Gizlilik politikası URL'si çalışır olmalı (adım 3).
- **Apple 5.1.2 – Yapay zekâ:** Uygulama hiçbir yapay zekâ hizmetine veri göndermez; baştan anlatımlar önceden üretilip pakete eklenmiştir. Bu durum App Review notlarında (APP_STORE.md) yazılıdır.
- **Google meta veri politikası:** Başlık ve görsellerde "en iyi", "1 numara", "ücretsiz" gibi ifadeler kullanma (mevcut metinler buna uygun).
- **Google kapalı test reddi:** Test kullanıcılarının 14 gün boyunca uygulamayı gerçekten kullanmış olması beklenir; teste gelen geri bildirimleri başvuruda anlat.

## 9. Soru ve mevzuat güncellemesi

Sorular `tools/` altındaki üreticilerle üretilir. Üreticiler sabit tohumla çalışır: girdiler değişmedikçe her seferinde aynı sorular çıkar.

| Ders | Üretici | Bilgi bankası / güncellenecek yer |
|---|---|---|
| Vergi Mevzuatı ve Uygulaması | `tools/soru-uretici/` | Hesap soruları 2025 gelir yılı hadleri ve 2026 tutarlarıyla kurulu; yeni yılın tutarları yayımlanınca (genellikle Aralık–Ocak) bu klasördeki üretici dosyalarında güncellenir |
| Finansal Muhasebe, Maliyet Muhasebesi, Hukuk, Sermaye Piyasası Mevzuatı, Finansal Tablolar ve Analizi, Muhasebe Denetimi, Meslek Hukuku | `tools/smmm/<kod>.py` (+ `*_sablon.py` hesap soruları) | `tools/smmm/banka/<kod>_*.txt`: kural, süre, oran ve tanımlar. Mevzuat değişince ilgili satır burada düzeltilir |

Üreticiden sonra `tools/smmm/duzen.py` testleri dizer (ilk 32 konu testi, son 18 deneme sınavı; aynı testte aynı bilgi iki kez sorulmaz, doğru cevaplar A–E arasında dengelenir) ve **hap bilgileri** `tools/smmm/hap/<kod>.txt` dosyasından ekler. Hap bilgi dosyasında `## Bölüm adı` başlıkları, `+` hap bilgi, `!` dikkat/tuzak satırlarıdır; mevzuat değişince ilgili satırı burada da düzelt. Düzenleyici her soruya içerik özeti (`h`) de yazar; soru ya da çözümü değişirse o sorunun baştan anlatımı uygulamada gösterilmez ve adım 4'teki iş akışı yalnız onu yeniden üretir. Ayrıca açıklamalardaki “(B) …” gibi şık etiketlerini, şıkların yeri değiştikten sonra doğru harfe taşır. Her dersin mevzuat tarihi (`mevzuat`) üreticideki `meta` bölümünde, çıkmış sınav analizi `tools/smmm/analiz_<kod>.html` dosyasındadır. Bu klasörü ileride Claude'a vererek güncellemeyi yaptırabilirsin.

```
npm run sorular            # 8 dersi yeniden üretir ve dizer → src/dersler/<kod>.json
python3 tools/smmm/hepsi.py spk vergi   # yalnızca seçilen dersler
npm run sync               # web paketini derle ve yerel projelere kopyala
```

## 10. Dosya haritası

| Yol | İçerik |
|---|---|
| `src/` | Uygulama arayüzü (`index.html`: testler, konu çalış, yanlışlarım, istatistik, hap bilgi, analiz, test sonu özeti), 8 ders paketi (`dersler/<kod>.json`: 1000 soru, test listesi, hap bilgiler, analiz), baştan anlatımlar (`basit/<kod>.json`, adım 4'te üretilir), yerel köprü (`native.js`) |
| `scripts/build.mjs` | `www/` paketini üretir (ders paketleri ve fontlar dahil, internetsiz) |
| `android/`, `ios/` | Capacitor 8 yerel projeleri (Android hedef API 36, iOS 15+, yalnızca iPhone) |
| `assets/` | Simge ve açılış ekranı kaynakları (`npm run assets` ile yerel projelere işlenir) |
| `codemagic.yaml` | iOS (ve isteğe bağlı Android) bulut derlemesi |
| `.github/workflows/` | Android AAB derlemesi, tek seferlik anahtar üretimi ve baştan anlatım üretimi (`basit-anlatim.yml`) |
| `tools/ai/` | Baştan anlatım üreticisi (`basit_uret.py`: Claude Message Batches API, doğrulama, maliyet tahmini), son rapor ve bekleyen iş kaydı |
| `store/` | Mağaza metinleri, cevaplar, ekran görüntüleri, simge ve öne çıkan grafik |
| `site/` | Destek ve gizlilik politikası sayfaları (GitHub Pages) |
| `tools/smmm/` | 7 dersin üreticileri, bilgi bankaları (`banka/`), hap bilgiler (`hap/`), test düzenleyici (`duzen.py`), analiz metinleri, vergi paketleyicisi ve `hepsi.py` |
| `tools/soru-uretici/` | Vergi dersi üreticisi |
| `tools/marka/` | Simge, açılış ekranı, mağaza görseli ve ekran görüntüsü şablonları |
