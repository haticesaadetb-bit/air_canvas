"""Kameranın tek başına kaç FPS verdiğini ölçer (renk işleme ve arayüz YOK).

Amaç: yavaşlığın kameradan mı yoksa programdan mı geldiğini ayırmak.
1) Üç farklı görüntü biçimini dener: varsayılan, MJPG, YUY2.
2) Pozlamayı elle kısarak dener: pozlama süresi kısalınca FPS artar ama görüntü kararır.
   (Windows'ta pozlama değeri 2 üzeri eksi N saniyedir: -4 ≈ 62 ms, -5 ≈ 31 ms, -6 ≈ 16 ms, -7 ≈ 8 ms.)

Çalıştır (proje klasöründen):  python testler/kamera_hiz_testi.py
Işık yeterliyse ve kameraya başka program bağlı değilse en iyi sonucu verir.
"""
import time

import cv2

DENEMELER = [
    ("varsayılan biçim", None),
    ("MJPG", "MJPG"),
    ("YUY2", "YUY2"),
]
ISITMA_KARE = 10     # ilk kareler yavaş olabilir, ölçüme katmıyoruz
OLCUM_SURESI = 4.0   # saniye


def kamera_ac():
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)   # Windows; olmazsa varsayılan
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)
    return cap


def olc(ad, fourcc):
    cap = kamera_ac()
    if not cap.isOpened():
        print(f"{ad:18} kamera açılamadı (başka bir program kullanıyor olabilir)")
        return None
    if fourcc:
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*fourcc))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)

    for _ in range(ISITMA_KARE):
        cap.read()

    kare_sayisi, sure_toplam = 0, 0.0
    baslangic = time.perf_counter()
    while time.perf_counter() - baslangic < OLCUM_SURESI:
        t0 = time.perf_counter()
        ok, _ = cap.read()
        if not ok:
            break
        sure_toplam += time.perf_counter() - t0
        kare_sayisi += 1
    gecen = time.perf_counter() - baslangic
    cap.release()
    if kare_sayisi == 0:
        print(f"{ad:18} kare okunamadı")
        return None
    fps = kare_sayisi / gecen
    ms = sure_toplam / kare_sayisi * 1000
    print(f"{ad:18} {fps:5.1f} FPS   (kare başına bekleme {ms:5.1f} ms)")
    return fps


def pozlama_deneyi():
    """Otomatik pozlamayı kapatıp farklı pozlama değerlerinde FPS ve parlaklığı ölçer.
    Not: Bazı kamera sürücüleri bu ayarı yok sayar. O zaman tüm değerlerde sonuç aynı çıkar."""
    cap = kamera_ac()
    if not cap.isOpened():
        return
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    for _ in range(ISITMA_KARE):
        cap.read()
    print("\nPozlama deneyi (otomatik pozlama kapatılıyor):")
    print(f"{'pozlama':>8} {'yaklaşık süre':>14} {'FPS':>7} {'parlaklık (0-255)':>19}")
    for deger in (-4, -5, -6, -7):
        cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)   # DirectShow'da 0.25 = elle ayar
        cap.set(cv2.CAP_PROP_EXPOSURE, deger)
        for _ in range(15):                          # ayarın oturması için bekle
            cap.read()
        kare_sayisi, parlaklik = 0, 0.0
        baslangic = time.perf_counter()
        while time.perf_counter() - baslangic < 3.0:
            ok, kare = cap.read()
            if not ok:
                break
            parlaklik += float(kare.mean())
            kare_sayisi += 1
        gecen = time.perf_counter() - baslangic
        if kare_sayisi:
            sure_ms = 1000 * 2 ** deger
            print(f"{deger:>8} {sure_ms:>11.0f} ms {kare_sayisi / gecen:>7.1f} {parlaklik / kare_sayisi:>19.0f}")
    # Önemli: kamera sürücüsü elle pozlamayı hatırlar. Testi bitirince otomatiğe geri dön.
    cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.75)
    for _ in range(30):
        cap.read()
    cap.release()
    print("\nYorum: FPS yükselirken parlaklık çok düşmüyorsa (örn. 60'ın üstü) o pozlama kullanılabilir.")
    print("Tüm satırlar aynıysa kamera sürücüsü pozlama ayarını desteklemiyor demektir.")
    print("(Otomatik pozlama geri açıldı.)")


def main():
    print("Kamera hız testi (toplam yaklaşık 25 saniye sürer)...\n")
    sonuclar = {}
    for ad, fourcc in DENEMELER:
        sonuclar[ad] = olc(ad, fourcc)
    gecerli = {a: f for a, f in sonuclar.items() if f}
    if not gecerli:
        print("\nHiçbir biçim ölçülemedi. Kamera bağlı mı, başka program kullanıyor mu?")
        return
    en_iyi = max(gecerli, key=gecerli.get)
    print(f"\nEn hızlı biçim: {en_iyi} ({gecerli[en_iyi]:.1f} FPS)")
    if gecerli[en_iyi] < 20:
        print("Hepsi 20 FPS'in altında: büyük olasılıkla ışık az, kamera pozlamayı uzatıp FPS'i düşürüyor.")
        print("Odayı aydınlatıp (ışık yüzüne/nesneye gelsin) testi tekrarla.")
    else:
        print("Kamera yeterince hızlı. Yavaşlık varsa programdan geliyordur.")
    pozlama_deneyi()


if __name__ == "__main__":
    main()

