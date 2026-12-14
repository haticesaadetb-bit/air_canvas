"""Çizim mantığı testi (kamera gerekmez): nesne renginde yazma, sabit renk, silgi, temizle.
Çalıştır:  python testler/test_cizim.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from src import cizim
from src.cizim import CizimTahtasi

SHAPE = (480, 640, 3)
YESIL = (0, 200, 0)


def buton_merkezi(adi):
    i = [b[0] for b in cizim.BUTONLAR].index(adi)
    return int((i + 0.5) * SHAPE[1] / len(cizim.BUTONLAR)), 30


def cizgi_ciz(t, renk, y=300):
    for x in range(100, 200, 10):
        t.guncelle(SHAPE, (x, y), renk)


def main():
    hatalar = 0

    def kontrol(ad, durum):
        nonlocal hatalar
        hatalar += 0 if durum else 1
        print(f"   {'OK ' if durum else 'HATA'} {ad}")

    print("1) Varsayılan 'Nesne' modu: çizgi nesnenin renginde olmalı")
    t = CizimTahtasi(); t.alfa = 1.0
    cizgi_ciz(t, YESIL, 300)
    kontrol("nesne yeşilse çizgi yeşil", tuple(t.tuval[300, 150]) == YESIL)

    print("2) Nesne rengi değişince çizgi de değişmeli (yumuşatma ile kademeli)")
    t = CizimTahtasi(); t.alfa = 1.0
    cizgi_ciz(t, YESIL, 300)
    for _ in range(40):
        cizgi_ciz(t, (0, 0, 255), 350)              # nesne artık kırmızı
    r = tuple(t.tuval[350, 150])
    kontrol(f"nesne kırmızıya dönünce çizgi kırmızıya yaklaştı {r}", r[2] > 200 and r[1] < 60)

    print("3) Sabit renk düğmesi seçilince nesne rengi yok sayılmalı")
    t = CizimTahtasi(); t.alfa = 1.0
    t.guncelle(SHAPE, buton_merkezi("Mavi"), YESIL)
    kontrol("Mavi düğmesi seçildi", cizim.BUTONLAR[t.aktif][0] == "Mavi")
    t.guncelle(SHAPE, None)                         # nesne kaybolur, zincir kopar
    cizgi_ciz(t, YESIL, 300)
    kontrol("nesne yeşil olsa da çizgi mavi", tuple(t.tuval[300, 150]) == (255, 80, 0))

    print("4) Düğmeye dönünce çizgi zinciri kopmalı (şerit üzerinden çizgi çekilmemeli)")
    t = CizimTahtasi(); t.alfa = 1.0
    t.guncelle(SHAPE, (100, 300), YESIL)
    t.guncelle(SHAPE, buton_merkezi("Nesne"), YESIL)
    t.guncelle(SHAPE, (300, 300), YESIL)
    kontrol("100'den 300'e kopuk (arada çizgi yok)", not t.tuval[300, 200].any())

    print("5) Nesne yokken (renk None) hiçbir şey çizilmemeli, hata da vermemeli")
    t = CizimTahtasi(); t.alfa = 1.0
    t.guncelle(SHAPE, (100, 300), None); t.guncelle(SHAPE, (110, 300), None)
    kontrol("renk bilinmiyorsa çizim yok", not t.tuval.any())

    print("6) Silgi ve Temizle")
    t = CizimTahtasi(); t.alfa = 1.0
    cizgi_ciz(t, YESIL, 300)
    t.guncelle(SHAPE, None)
    t.guncelle(SHAPE, buton_merkezi("Silgi"), YESIL)
    t.guncelle(SHAPE, (150, 300), YESIL)
    kontrol("silgi çizgiyi sildi", not t.tuval[300, 150].any())
    cizgi_ciz(t, YESIL, 300)
    t.guncelle(SHAPE, buton_merkezi("Temizle"), YESIL)
    kontrol("temizle tuvali boşalttı", not t.tuval.any())

    print(f"\nToplam hata: {hatalar}")
    sys.exit(1 if hatalar else 0)


if __name__ == "__main__":
    main()

