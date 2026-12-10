<div align="center">

# ✅ Alışkanlık Defteri

**Alışkanlıklarını işaretleyip serini sayan, estetik bir masaüstü widget'ı**
*An aesthetic Windows desktop widget for daily habits, streaks and 21-day goals*

<img src="docs/onizleme.png" width="300" alt="Alışkanlık Defteri önizleme">

## ⬇️ [Tek tıkla indir: AliskanlikDefteri.rmskin](https://github.com/mehlikaceylinaydogan/aliskanlik-defteri/raw/main/AliskanlikDefteri.rmskin)

</div>

---

## 💭 Neden yaptık?

Su içmek, kitap okumak, spor yapmak... Hepsini bir uygulamaya yazıyoruz ama uygulamayı açmayı unutuyoruz. Alışkanlık Defteri masaüstünde duruyor: bugün kaç tanesinin kaldığını hep görüyorsun, tek dokunuşla işaretliyorsun. Ders Defteri ve Takvim Defteri'nin kardeşi; üçü yan yana bir set gibi durur.

## ✨ Neler yapıyor?

- 📋 **Minik pano:** masaüstünde durur, üstündeki rozet bugün kaç alışkanlığın kaldığını söyler. Hepsi bitince yeşil ✓ olur.
- ✔️ **Tek dokunuşla işaretle,** bir daha dokunursan geri al.
- 🔥 **Seri:** üst üste kaç gündür yaptığın. Bugün henüz işaretlemediysen seri bozulmaz, gece yarısına kadar vaktin var. Üstüne gelince en uzun serini gösterir.
- 📆 **Son 7 gün:** her alışkanlığın altında 7 nokta. Dünü işaretlemeyi unuttuysan o güne dokun.
- 💧 **Sayaçlı alışkanlıklar:** günlük hedef koy (ör. 8 bardak su), her dokunuş bir sayar, **−** ile geri alırsın.
- 🌱 **21 gün sayfası:** sigarayı bırakmak, her gün okumak gibi hedefler için 21 günlük takip. Önceden başladıysan başlangıcı **‹** ile geri alabilirsin. En fazla 3 hedef.
- 🎨 **5 pastel renk:** pembe, mavi, yeşil, sarı, lila
- 🌍 **Dil:** Türkçe ya da English

## 🚀 Kurulum

1. Önce ücretsiz [Rainmeter](https://www.rainmeter.net/)'ı kur. **Launch Rainmeter on startup** işaretli kalsın.
2. Yukarıdaki dosyayı indir, çift tıkla ve **Install**'a bas. Pano sağ üstte belirir; tutup sürükleyerek taşıyabilirsin.

## 📝 Kullanım

- Panoya tıkla, alışkanlıkların açılır. Bir alışkanlığa (ya da yanındaki yuvarlağa) dokun: bugün için işaretlenir.
- **Ayarlar:** isme dokun, yaz, **Enter**. Sağdaki kutu günlük hedef (**1 kez** tek tik, **8** yazarsan sayaç). En fazla 6 alışkanlık. Silmek için **×**'e iki kez bas (geçmişi de silinir). İsmi değiştirmek seriyi bozmaz.
- **21 gün:** üstteki sekmeye bas, **+ 21 günlük yeni hedef başlat**, adını yaz, Enter. Yaptığın günün noktasına dokun. **‹** başlangıcı bir gün geri, **›** bir gün ileri alır. **baştan başla** ve **sil** iki dokunuş ister.

## 🍎🐧 Mac ve Linux

Alışkanlık Defteri Mac'te ve Linux'ta da çalışır, ek bir widget programı gerekmez. Görünüşü Windows'takiyle aynı, ekranda da aynı oranda yer kaplar. Alışkanlıklar, seriler, sayaçlar ve 21 gün sayfası Windows'taki kurallarla çalışır.

<img src="mac-linux/onizleme-mac.png" width="420" alt="Mac'te Alışkanlık Defteri">

**Mac:** Bu depoyu indir (yeşil **Code** › **Download ZIP**), ZIP'i aç. **Terminal**'de `bash ` yaz, **mac-linux/mac/kur.sh** dosyasını Terminal'e sürükle bırak, **Enter**'a bas.

**Linux:** Depoyu indir, klasörde terminal aç: `bash mac-linux/linux/kur.sh`. Gereken paketleri kendisi kurar (Ubuntu, Debian, Mint, Fedora, Arch, openSUSE).

Ayrıntılar ve kaldırma: [mac-linux/README.md](mac-linux/README.md)

## 🔒 Gizlilik

Alışkanlıkların ve tiklerin yalnızca senin bilgisayarında durur (Rainmeter'ın ayar klasöründe `AliskanlikDefteri-aliskanliklar.txt`). Widget'ı güncellesen ya da yeniden kursan da kaybolmaz. Hiçbir yere bağlanmaz.

## 🌍 English

A cute Rainmeter widget for Windows. Tap a habit to tick it for today, watch your streak grow, set daily targets (like 8 glasses of water) and track 21-day goals. Switch the language in **Ayarlar › Dil** (Settings › Language). Everything stays on your computer.

## 🛠️ Sorun çıkarsa

- **Bilgisayarı yeniden başlatınca gelmiyorsa:** Windows Ayarlar → Uygulamalar → Başlangıç'ta **Rainmeter**'ı **Açık** yap.
- **Sadece widget'ı kaldırmak:** sağ tıkla → **Unload skin**.

## 📁 İçindekiler

- `AliskanlikDefteri.rmskin`: kurulum dosyası
- `rainmeter/AliskanlikDefteri/`: skin'in kendisi
- `tools/`: skin'i üreten betik (`build.py`), Lua kodu, dil dosyası ve önizleme çizimi

## Fontlar

Nunito ve Cormorant Garamond, SIL Open Font License 1.1 ile dağıtılır.
