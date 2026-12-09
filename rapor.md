# Air Canvas: Teknik Rapor

**Ad Soyad:** ...
**Ders:** Görüntü İşleme Teknikleri

## 1. Amaç
Webcam görüntüsünde renkli bir nesneyi takip edip, nesnenin hareketini ekranda çizgiye dönüştüren bir çizim tahtası geliştirmek. Derin öğrenme kullanılmadan, yalnızca klasik görüntü işleme yöntemleri kullanıldı.

## 2. Kullanılan yöntemler

### 2.1 Renk uzayı dönüşümü
Kamera görüntüsü BGR'dir. Işık değişimlerine daha dayanıklı olduğu için HSV'ye çevrildi. H rengin tonunu, S doygunluğunu, V parlaklığını verir ve ışık değişince çoğunlukla S ve V değişir. Dönüşümden önce 7×7 Gaussian bulanıklaştırma ile kamera gürültüsü azaltıldı.

### 2.2 Renk maskesi
`cv2.inRange` ile H, S ve V değerleri alt-üst sınır arasında olan pikseller beyaz, diğerleri siyah yapıldı.

### 2.3 Morfolojik temizleme
Elips şeklinde yapısal eleman ile önce opening (küçük beyaz gürültüyü siler), sonra closing (nesne içindeki delikleri doldurur) uygulandı.

### 2.4 Kontur ve merkez
`cv2.findContours` ile bulunan konturlardan en büyüğü seçildi. Alanı 400 pikselden küçük olanlar gürültü sayıldı. Merkez `cv2.moments` ile `(m10/m00, m01/m00)` olarak hesaplandı.

### 2.5 Çizim
Çizimler kameradan ayrı bir tuval katmanında tutuldu. Ardışık iki merkez arasına `cv2.line` ile çizgi çizildi. Nesne kaybolunca önceki nokta sıfırlandı. Üstteki butonlar için merkezin y koordinatı 60 pikselin altındaysa x konumuna göre buton seçildi. Silgi tuvale siyah daire çizerek uygulandı.

### 2.6 Titreme azaltma
Merkez noktaya üstel yumuşatma uygulandı: `yeni = 0.6 * eski + 0.4 * ölçülen`. Katsayı büyüdükçe çizgi daha düzgün, ama gecikmeli olur.

## 3. Parametre seçimleri

| Parametre | Değer | Gerekçe |
|---|---|---|
| H aralığı | 30-62 | Yeşil nesne üzerinde farklı noktalardan ölçülen H değerleri 35-54 aralığındaydı, ±5 pay bırakıldı |
| S aralığı | 50-255 | Ölçülen S değerleri 57-133. Daha düşük S renksiz pikselleri maskeye sokar |
| V aralığı | 70-255 | Nesne loş aydınlandığı için ölçülen V ≈ 88-110 |
| Kernel | 3×3 (kaydırıcı 1) | Nesnenin şeklini bozmadan gürültüyü temizledi |
| Tekrar | 1 | Daha fazlası gereksiz yavaşlık ve şekil kaybı yarattı |
| Minimum alan | 400 px² | Küçük gürültü konturlarını eledi |
| Yumuşatma | 0.6 / 0.4 | Titremeyi azaltıp gecikmeyi kabul edilebilir tuttu |

*(Kendi ölçümlerinle bu tabloyu güncelle.)*

## 4. Deneyler ve gözlemler

**Kernel boyutu.** Kernel 21×21 (kaydırıcı 10) ve tekrar 5 seçildiğinde nesne tamamen silindi, maske siyah kaldı. Kernel boyutu nesnenin en küçük kenarından belirgin şekilde küçük olmalı. Büyük kernel ve çok tekrar aynı zamanda işlem süresini artırıp görüntüyü yavaşlattı.

**S alt sınırı.** S alt 0 yapılınca renksiz (gri, beyaz) pikseller de maskeye girdi. Duvar, cilt ve saç beyaz göründü.

**Yanlış aralıkla takip.** S aralığı 25-95 gibi soluk piksellere ayarlı kaldığında en büyük kontur yüz oldu ve program nesne yerine yüzü takip etti. Bu yüzden butonlara nesneyle erişilemedi.

**Siyah nesne.** Siyah nesne kararsız ve yavaş algılandı. Siyah, beyaz ve gri renklerin (akromatik) H değeri anlamsızdır, bu yüzden HSV ton tabanlı takip bunlar için uygun değil.

**Mavi, mor ve yeşil.** Mavi ve mor nesneler dar H aralığıyla hızlı ve kararlı algılandı. Yeşil nesne daha geç ve kararsız algılandı. Aralık, nesne üzerinde farklı noktalardan tıklanarak ölçülen HSV değerlerine göre ayarlanınca (alt sınırlar düşürülünce) maske düzeldi.

**Aynı renkli nesne.** Sahnede aynı tonda ikinci bir nesne olduğunda H aralığı genişletilince ikisi birden maskeye girdi.

*(Buraya kendi deneylerini ve ekran görüntülerini ekle: farklı ışık, hızlı hareket, kalem kalınlığı, yumuşatma katsayısı vb.)*

## 5. Başarılı ve başarısız örnekler

| Durum | Sonuç | Neden |
|---|---|---|
| Mavi/mor nesne, normal ışık | Başarılı | Dar ve kararlı H aralığı |
| Yeşil nesne, loş ışık | Kısmen başarılı | Düşük S ve V değerleri |
| Siyah nesne | Başarısız | Akromatik renkte H anlamsız |
| Aynı renkli ikinci nesne | Başarısız | Renk tek başına ayırt etmiyor |
| Yanlış S aralığı | Başarısız | Yüz ve duvar maskeye girdi |

## 6. Sınırlamalar ve olası geliştirmeler
- Renk tabanlı takip, arka plandaki aynı renkli nesnelerden etkilenir.
- HSV aralığı ışık değişince yeniden ayarlanmalı. Fareyle nesneye tıklayarak otomatik kalibrasyon eklenebilir.
- Üstel yumuşatma yerine Kalman filtresi ile titreme daha iyi azaltılabilir.
- İki renkle iki kişinin aynı anda çizmesi ve meanShift/CamShift ile karşılaştırma eklenebilir.

## 7. Sonuç
Klasik görüntü işleme yöntemleriyle, GPU ve hazır model olmadan, normal bir dizüstü bilgisayarda gerçek zamanlıya yakın hızda çalışan bir sanal çizim tahtası geliştirildi. En büyük etki eden etken doğru HSV aralığı ve küçük bir morfolojik kernel seçimi oldu.
