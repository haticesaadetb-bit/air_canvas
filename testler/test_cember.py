"""Çemberin çizimi ile tıklama hesabı birbirini tutuyor mu?

Halkanın belirli noktalarının piksel rengi, aynı noktaya tıklayınca bulunan tondan
hesaplanan renkle uyuşmalı. Çalıştır:  python testler/test_cember.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
import numpy as np

from src import cember

ARKA = (28, 30, 40)


def main():
    hatalar = 0
    taban = cember.taban_olustur(ARKA)
    img = cember.isaretle(taban, 57, 22)
    print(f"Çember boyutu: {img.shape}")

    c = cember.BOYUT / 2
    rm = (cember.R_DIS + cember.R_IC) / 2
    print("\n1) Dört yönde tıklama tonu (yukarı=0, sağ~45, aşağı~90, sol~135):")
    for ad, (dx, dy) in {"yukarı": (0, -rm), "sağ": (rm, 0), "aşağı": (0, rm), "sol": (-rm, 0)}.items():
        ton = cember.tondan_tikla(c + dx, c + dy)
        beklenen = {"yukarı": 0, "sağ": 45, "aşağı": 90, "sol": 135}[ad]
        ok = ton is not None and abs(ton - beklenen) <= 1
        hatalar += 0 if ok else 1
        print(f"   {'OK ' if ok else 'HATA'} {ad:7} ton={ton} (beklenen ~{beklenen})")

    print("\n2) Çizilen renk, tıklama tonuyla aynı mı? (halka üzerinde 12 nokta)")
    uyusmayan = 0
    # çizim için işaretsiz taban kullanılır (işaretler piksel rengini örter)
    taban1x = cv2.resize(taban, (cember.BOYUT, cember.BOYUT), interpolation=cv2.INTER_AREA)
    for k in range(12):
        aci = k * 30 + 7
        x = c + rm * math.sin(math.radians(aci))
        y = c - rm * math.cos(math.radians(aci))
        ton = cember.tondan_tikla(x, y)
        piksel = taban1x[int(y), int(x)]
        beklenen = cv2.cvtColor(np.uint8([[[ton, 255, 255]]]), cv2.COLOR_HSV2RGB)[0, 0].astype(int)
        fark = np.abs(piksel.astype(int) - beklenen).max()
        if fark > 40:
            uyusmayan += 1
    hatalar += uyusmayan
    print(f"   {'OK ' if not uyusmayan else 'HATA'} uyuşmayan nokta: {uyusmayan}/12")

    print("\n3) Halka dışı ve iç boşluk tıklamaları yok sayılmalı")
    for ad, (x, y) in {"merkez": (c, c), "köşe": (3, 3), "halka içi": (c, c - rm)}.items():
        ton = cember.tondan_tikla(x, y)
        beklenen_none = ad != "halka içi"
        ok = (ton is None) == beklenen_none
        hatalar += 0 if ok else 1
        print(f"   {'OK ' if ok else 'HATA'} {ad:10} -> {ton}")

    print("\n4) Kırmızı (0/179 geçişi) için isaretle hata vermeden çalışmalı")
    for m, t in [(0, 10), (178, 10), (57, 22)]:
        try:
            cember.isaretle(taban, m, t)
            print(f"   OK  merkez={m} tolerans={t}")
        except Exception as e:
            hatalar += 1
            print(f"   HATA merkez={m} tolerans={t}: {e}")

    print(f"\nToplam hata: {hatalar}")
    sys.exit(1 if hatalar else 0)


if __name__ == "__main__":
    main()

