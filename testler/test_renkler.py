"""Renk testi: her hazır rengin kendi rengini bulup diğerlerini bulmadığını kontrol eder.

Gerçek kamera gerekmez. Sentetik kareler kullanılır:
  - açık gri zemin üzerinde, test edilen tonda dolu bir daire
  - her hazır renk, her daireyi dener -> karışıklık tablosu
  - aralık sınırlarındaki tonlar ve kırmızının 0/179 geçişi
  - cilt tonu uyarısı
  - tıkla-kalibre et: zor koşullar (loş/soluk sarı, kırmızı, gürültülü tonlar)
  - nesne rengi: çizginin yazılacağı renk, nesnenin tonuyla uyuşmalı

Çalıştır (proje klasöründen):  python testler/test_renkler.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
import numpy as np

from src import renk

S_MIN, V_MIN = 60, 50
MERKEZ_NOKTA = (160, 120)


def kare_uret(h, s=200, v=200):
    """Açık gri zemin üzerine (h, s, v) renginde daire çizer."""
    kare = np.full((240, 320, 3), 200, np.uint8)
    bgr = cv2.cvtColor(np.uint8([[[h, s, v]]]), cv2.COLOR_HSV2BGR)[0, 0]
    cv2.circle(kare, MERKEZ_NOKTA, 35, tuple(int(c) for c in bgr), -1)
    return kare


def bulundu(kare, merkez, tol, s_min=S_MIN, v_min=V_MIN):
    maske = renk.maske_olustur(kare, merkez, tol, s_min, v_min)
    nokta = renk.isaretci_bul(renk.maske_temizle(maske, 1, 1))
    return nokta is not None and abs(nokta[0] - MERKEZ_NOKTA[0]) < 10 and abs(nokta[1] - MERKEZ_NOKTA[1]) < 10


def main():
    hatalar = 0
    adlar = list(renk.ON_AYARLAR)

    print("1) Karışıklık tablosu (satır: gösterilen renk, sütun: takip edilen renk)")
    print("   '+' = bulundu, '.' = bulunmadı. İdeal: sadece köşegen '+'\n")
    print(f"{'':10}" + "".join(f"{a[:7]:>8}" for a in adlar))
    for gosterilen in adlar:
        h = renk.ON_AYARLAR[gosterilen][0]
        kare = kare_uret(h)
        satir = f"{gosterilen:10}"
        for takip in adlar:
            sonuc = bulundu(kare, *renk.ON_AYARLAR[takip])
            beklenen = gosterilen == takip
            isaret = "+" if sonuc else "."
            if sonuc != beklenen:
                isaret += "!"
                hatalar += 1
            satir += f"{isaret:>8}"
        print(satir)

    print("\n2) Aralık sınırları (her rengin alt ve üst sınır tonu kendini bulmalı)")
    for ad in adlar:
        merkez, tol = renk.ON_AYARLAR[ad]
        sinirlar = sorted({(merkez - tol) % 180, (merkez + tol) % 180})
        sonuclar = [bulundu(kare_uret(h), merkez, tol) for h in sinirlar]
        durum = "OK " if all(sonuclar) else "HATA"
        hatalar += 0 if all(sonuclar) else 1
        print(f"   {durum} {ad:8} sınır tonları {sinirlar}")

    print("\n3) Kırmızı 0/179 geçişi (H=2 ve H=177 ikisi de kırmızı olmalı)")
    for h in (2, 177):
        ok = bulundu(kare_uret(h), *renk.ON_AYARLAR["Kırmızı"])
        hatalar += 0 if ok else 1
        print(f"   {'OK ' if ok else 'HATA'} H={h}")

    print("\n4) Renksiz nesne (gri/beyaz/siyah) hiçbir renk tarafından bulunmamalı")
    for ad, (s, v) in {"gri": (0, 120), "beyaz": (0, 250), "siyah": (0, 20)}.items():
        kare = kare_uret(0, s, v)
        bulunan = [a for a in adlar if bulundu(kare, *renk.ON_AYARLAR[a])]
        hatalar += len(bulunan)
        print(f"   {'OK ' if not bulunan else 'HATA'} {ad:6} -> bulan renkler: {bulunan or 'yok'}")

    print("\n5) Bilgi: cilt tonu uyarısı (hata sayılmaz)")
    cilt = kare_uret(10, 90, 190)
    karisan = [a for a in adlar if bulundu(cilt, *renk.ON_AYARLAR[a])]
    print(f"   Cilt tonu (H=10, S=90, V=190) şu renkler tarafından yakalanıyor: {karisan or 'hiçbiri'}")
    print("   -> Bu renkleri seçersen yüzün/elin de takip edilebilir. Mavi, mor, yeşil gibi renkler daha güvenli.")

    print("\n6) Tıkla-kalibre et: zor koşullarda nesne bulunmalı, gri zemin bulunmamalı")
    zorlar = {
        "sarı (sıcak ışık)":     (24, 110, 210),
        "sarı (soluk)":          (27, 70, 230),
        "sarı (loş)":            (28, 160, 90),
        "kırmızı":               (176, 150, 140),
        "kırmızı (0 yakını)":    (2, 170, 150),
        "kırmızı (loş)":         (178, 140, 80),
        "turuncu":               (14, 180, 200),
        "yeşil (loş)":           (57, 100, 95),
    }
    rng = np.random.default_rng(0)
    for ad, (h, s_, v_) in zorlar.items():
        hsv = np.zeros((240, 320, 3), np.uint8)
        hsv[:] = (0, 0, 200)                                   # açık gri zemin
        yy, xx = np.mgrid[:240, :320]
        daire = (xx - MERKEZ_NOKTA[0]) ** 2 + (yy - MERKEZ_NOKTA[1]) ** 2 < 35 ** 2
        n = int(daire.sum())
        gurultu = rng.integers(-3, 4, size=(n, 3))             # piksel başına küçük renk gürültüsü
        hsv[daire] = np.stack([(h + gurultu[:, 0]) % 180,
                               np.clip(s_ + gurultu[:, 1] * 3, 0, 255),
                               np.clip(v_ + gurultu[:, 2] * 3, 0, 255)], axis=1).astype(np.uint8)
        kare = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        ayar = renk.otomatik_kalibre(kare, *MERKEZ_NOKTA)
        if ayar is None:
            hatalar += 1
            print(f"   HATA {ad:22} kalibrasyon başarısız (None)")
            continue
        merkez, tol, s_min, v_min = ayar
        ok_nesne = bulundu(kare, merkez, tol, s_min, v_min)
        bos = np.full((240, 320, 3), 200, np.uint8)
        ok_bos = not renk.isaretci_bul(renk.maske_temizle(renk.maske_olustur(bos, merkez, tol, s_min, v_min), 1, 1))
        durum = "OK  " if ok_nesne and ok_bos else "HATA"
        hatalar += 0 if (ok_nesne and ok_bos) else 1
        print(f"   {durum} {ad:22} -> ton {merkez:3} ±{tol:2}, S>={s_min:3}, V>={v_min:3}")


    print("\n7) Nesne rengi: hesaplanan çizim rengi nesnenin tonuyla uyuşmalı (±6)")
    for h in (2, 24, 57, 90, 114, 143, 163, 176):
        kare = kare_uret(h, 150, 120)                      # loş ve soluk nesne
        ayar = renk.otomatik_kalibre(kare, *MERKEZ_NOKTA)
        maske = renk.maske_temizle(renk.maske_olustur(kare, *ayar[:2], ayar[2], ayar[3]), 1, 1)
        nokta = renk.isaretci_bul(maske)
        bgr = renk.nesne_rengi(kare, maske, nokta) if nokta else None
        if bgr is None:
            hatalar += 1
            print(f"   HATA H={h:3} renk bulunamadı")
            continue
        ton = int(cv2.cvtColor(np.uint8([[bgr]]), cv2.COLOR_BGR2HSV)[0, 0, 0])
        fark = min(abs(ton - h), 180 - abs(ton - h))
        ok = fark <= 6
        hatalar += 0 if ok else 1
        print(f"   {'OK  ' if ok else 'HATA'} nesne tonu {h:3} -> çizim tonu {ton:3} (fark {fark})")

    print(f"\nToplam hata: {hatalar}")
    sys.exit(1 if hatalar else 0)


if __name__ == "__main__":
    main()

