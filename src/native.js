// Yerel köprü: kalıcı depolama, titreşimli geri bildirim, Android geri tuşu, durum çubuğu ve açılış ekranı.
import { Capacitor, SystemBars, SystemBarsStyle, SystemBarType } from '@capacitor/core';
import { Preferences } from '@capacitor/preferences';
import { App } from '@capacitor/app';
import { SplashScreen } from '@capacitor/splash-screen';
import { Haptics, ImpactStyle, NotificationType } from '@capacitor/haptics';

const native = Capacitor.isNativePlatform();
let hazir = false;

window.NB = {
  native,
  async restore(key) {
    if (!native) return null;
    try {
      const { value } = await Preferences.get({ key });
      return value;
    } catch (e) {
      return null;
    }
  },
  save(key, value) {
    if (!native) return;
    Preferences.set({ key, value }).catch(() => {});
  },
  // k: 0 = sınav modu (doğru/yanlış ipucu vermez), 1 = doğru, -1 = yanlış
  tik(k) {
    if (!native) return;
    const p = k === 0
      ? Haptics.impact({ style: ImpactStyle.Light })
      : Haptics.notification({ type: k > 0 ? NotificationType.Success : NotificationType.Error });
    p.catch(() => {});
  },
  ready() {
    if (!native || hazir) return;
    hazir = true;
    SplashScreen.hide({ fadeOutDuration: 250 }).catch(() => {});
  },
};

if (native) {
  // Başlık çubuğu her iki temada da koyu renkli: durum çubuğu simgeleri açık renk olsun.
  SystemBars.setStyle({ style: SystemBarsStyle.Dark, bar: SystemBarType.StatusBar }).catch(() => {});
  App.addListener('backButton', ({ canGoBack }) => {
    if (canGoBack) window.history.back();
    else App.exitApp();
  });
  // Güvenlik ağı: veri yüklenemese bile açılış ekranı kapanır.
  setTimeout(() => window.NB.ready(), 4000);
}
