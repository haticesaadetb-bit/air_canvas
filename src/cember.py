"""Renk çemberi (ton halkası): çizim ve tıklamadan ton hesabı.

Ton (H) 0-179 arasıdır ve halka üzerinde SAAT YÖNÜNDE, YUKARIDAN başlayarak dizilir:
    yukarı = 0 (kırmızı), sağ = ~45 (yeşil-sarı), aşağı = ~90 (turkuaz), sol = ~135 (mor)
Çizim ve tıklama aynı açı formülünü kullanır, böylece tıklanan yer ile görünen renk tutar.
"""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from src.renk import ton_araliklari

BOYUT = 240      # çemberin piksel boyutu (kare)
R_DIS = 104      # halkanın dış yarıçapı
R_IC = 70        # halkanın iç yarıçapı
OLCEK = 2        # kenarları pürüzsüz yapmak için 2 kat büyük çizip küçültürüz


def _aci(dx, dy):
    """Yukarıdan saat yönünde derece cinsinden açı (0-360)."""
    return (math.degrees(math.atan2(dx, -dy)) + 360) % 360


def taban_olustur(arka_rgb):
    """Boş halkayı (sadece renkler) OLCEK kat büyüklükte üretir. Bir kez üretilip saklanır."""
    n = BOYUT * OLCEK
    c = n / 2
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = x + 0.5 - c, y + 0.5 - c
    r = np.hypot(dx, dy)
    aci = (np.degrees(np.arctan2(dx, -dy)) + 360) % 360
    ton = np.minimum((aci / 2).astype(np.uint8), 179)
    hsv = np.stack([ton, np.full_like(ton, 255), np.full_like(ton, 255)], axis=2)
    rgb = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB).astype(np.float32)
    # halkanın iç ve dış kenarlarında 1 piksellik yumuşak geçiş
    alfa = np.clip(R_DIS * OLCEK - r + 0.5, 0, 1) * np.clip(r - R_IC * OLCEK + 0.5, 0, 1)
    arka = np.array(arka_rgb, np.float32)
    return (rgb * alfa[..., None] + arka * (1 - alfa[..., None])).astype(np.uint8)


def isaretle(taban, merkez, tolerans):
    """Halkanın üzerine: seçili aralığı dış yay, merkez tonu halka işareti, ortaya seçili rengi çizer.
    BOYUT x BOYUT boyutunda RGB dizi döndürür."""
    o = OLCEK
    img = Image.fromarray(taban.copy())
    d = ImageDraw.Draw(img)
    c = BOYUT * o / 2

    secili = tuple(int(v) for v in cv2.cvtColor(np.uint8([[[merkez, 255, 255]]]), cv2.COLOR_HSV2RGB)[0, 0])
    rd = (R_IC - 14) * o
    d.ellipse([c - rd, c - rd, c + rd, c + rd], fill=secili)

    ry = (R_DIS + 8) * o
    kutu = [c - ry, c - ry, c + ry, c + ry]
    for lo, hi in ton_araliklari(merkez, tolerans):
        d.arc(kutu, (lo * 2 - 90) % 360, ((hi + 1) * 2 - 90) % 360, fill=(255, 255, 255), width=5 * o)

    rm = (R_DIS + R_IC) / 2 * o
    t = math.radians(merkez * 2 + 1)
    px, py = c + rm * math.sin(t), c - rm * math.cos(t)
    rr = 10 * o
    d.ellipse([px - rr, py - rr, px + rr, py + rr], outline=(255, 255, 255), width=3 * o)
    return np.asarray(img.resize((BOYUT, BOYUT), Image.LANCZOS))


def tondan_tikla(x, y):
    """Çember üzerindeki (x, y) tıklamasının tonu. Halka dışına/iç boşluğa tıklandıysa None."""
    dx, dy = x - BOYUT / 2, y - BOYUT / 2
    r = math.hypot(dx, dy)
    if r < R_IC - 4 or r > R_DIS + 14:
        return None
    return min(int(_aci(dx, dy) / 2), 179)

