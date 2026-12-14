# 5 dakikalık sunum notları

- **0:00–0:45:** Air Canvas renkli bir nesnenin hareketini çizgiye çevirir; Python/OpenCV, CPU ve klasik görüntü işleme kullanılır.
- **0:45–2:00:** BGR kare bulanıklaştırılır, HSV’ye çevrilir, `inRange` maskesi alınır. Opening gürültüyü; closing küçük boşlukları azaltır. En büyük 400 px² üzeri konturun moment merkezi izlenir.
- **2:00–4:00:** Canlı demo: nesneyi göster, otomatik kalibrasyon yap, çiz, renk seç, silgi/temizleme kullan ve PNG kaydet.
- **4:00–5:00:** Işık ve aynı renkli nesneler sınırlamadır. Kalman, iki renkli takip ve meanShift/CamShift bireysel projede yoktur.

## Soru-cevap
- HSV: ton, doygunluk ve parlaklık için ayrı eşikler sağlar.
- Opening: küçük beyaz gürültüyü siler. Closing: küçük siyah boşlukları doldurur.
- Kernel büyüdükçe daha büyük kusurlar temizlenir ama hedef de silinebilir.
- Yumuşatma: `yeni=(1-α)×eski+α×ölçüm`, varsayılan α=0.6.

