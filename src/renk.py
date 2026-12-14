"""Renk işleme: ton aralığı, maske, morfolojik temizleme, işaretçi bulma, spektrum.

Tüm renk seçimi tek bir mantığa dayanır:
    merkez (H, 0-179)  +  tolerans (±H)  +  S alt sınırı  +  V alt sınırı
Kırmızı gibi 0/179 sınırını aşan renkler için aralık otomatik ikiye bölünür.
"""
import cv2
import numpy as np

# Hazır renkler: ad -> (merkez ton, tolerans). OpenCV'de H değeri 0-179 arasıdır.
# Aralıklar birbirini kesmeyecek şekilde seçildi (testler/test_renkler.py bunu doğrular).
ON_AYARLAR = {
    "Kırmızı": (0, 10),     # 170-179 ve 0-10
    "Turuncu": (16, 5),     # 11-21
    "Sarı": (28, 6),        # 22-34
    "Yeşil": (57, 22),      # 35-79
    "Turkuaz": (89, 8),     # 81-97
    "Mavi": (114, 16),      # 98-130
    "Mor": (143, 11),       # 132-154
    "Pembe": (162, 7),      # 155-169
}


def ton_araliklari(merkez, tolerans):
    """Merkez ± tolerans aralığını (lo, hi) listesi olarak döndürür.
    0'ın altına ya da 179'un üstüne taşarsa iki parçaya böler (kırmızı için gerekli)."""
    lo, hi = merkez - tolerans, merkez + tolerans
    if lo < 0:
        return [(0, hi), (180 + lo, 179)]
    if hi > 179:
        return [(lo, 179), (0, hi - 180)]
    return [(lo, hi)]


def maske_olustur(bgr, merkez, tolerans, s_min, v_min):
    """BGR kareden, seçilen renge uyan pikselleri beyaz yapan ikili maske üretir."""
    bulanik = cv2.GaussianBlur(bgr, (7, 7), 0)
    hsv = cv2.cvtColor(bulanik, cv2.COLOR_BGR2HSV)
    maske = np.zeros(hsv.shape[:2], np.uint8)
    for lo, hi in ton_araliklari(merkez, tolerans):
        alt = np.array([lo, s_min, v_min], np.uint8)
        ust = np.array([hi, 255, 255], np.uint8)
        maske |= cv2.inRange(hsv, alt, ust)
    return maske


def maske_temizle(maske, kernel_yaricap, tekrar):
    """Opening (gürültüyü sil) + closing (delikleri doldur). Kernel boyutu = 2*yarıçap+1."""
    if tekrar <= 0 or kernel_yaricap <= 0:
        return maske
    k = 2 * kernel_yaricap + 1
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    temiz = cv2.morphologyEx(maske, cv2.MORPH_OPEN, kernel, iterations=tekrar)
    return cv2.morphologyEx(temiz, cv2.MORPH_CLOSE, kernel, iterations=tekrar)


def isaretci_bul(maske, min_alan=400):
    """En büyük konturun ağırlık merkezi (x, y). Yoksa ya da çok küçükse None."""
    konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not konturlar:
        return None
    en_buyuk = max(konturlar, key=cv2.contourArea)
    if cv2.contourArea(en_buyuk) < min_alan:
        return None
    m = cv2.moments(en_buyuk)
    return int(m["m10"] / m["m00"]), int(m["m01"] / m["m00"])


def ton_ortalamasi(h):
    """Dairesel ton ortalaması. Kırmızıda 175 ve 3 gibi değerlerin ortalaması 89 değil ~179 olmalı,
    bu yüzden tonları açı gibi düşünüp (H*2 derece) sin/cos ortalamasını alıyoruz."""
    aci = np.deg2rad(h.astype(float) * 2)
    ort = np.arctan2(np.sin(aci).mean(), np.cos(aci).mean())
    return int(round(np.rad2deg(ort) / 2)) % 180


def otomatik_kalibre(bgr, x, y, r=7):
    """(x, y) çevresindeki bölgeye bakıp takip ayarlarını önerir:
    (merkez ton, tolerans, S alt sınırı, V alt sınırı). Nokta renksizse None.

    Hazır renkler ortalama bir nesne içindir; gerçek nesnenin rengi ışığa göre kayar.
    Bu fonksiyon ayarları nesnenin o anki görünen rengine göre uyarlar."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    parca = hsv[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].reshape(-1, 3).astype(int)
    h, s, v = parca[:, 0], parca[:, 1], parca[:, 2]
    if np.median(s) < 40:
        return None
    merkez = ton_ortalamasi(h)
    sapma = np.abs((h - merkez + 90) % 180 - 90)          # merkezden dairesel uzaklık
    tolerans = int(np.clip(np.percentile(sapma, 90) + 8, 10, 25))
    s_min = int(np.clip(np.percentile(s, 10) * 0.6, 30, 150))
    v_min = int(np.clip(np.percentile(v, 10) * 0.6, 30, 150))
    return merkez, tolerans, s_min, v_min


def nesne_rengi(bgr, maske, nokta, yaricap=40):
    """Takip edilen nesnenin rengini (BGR) bulur; çizgi bu renkte çizilir.

    İşaretçinin çevresindeki maske piksellerinin dairesel ortalama tonu alınır, ardından
    tam doygun ve parlak yapılır. Böylece loş ışıkta soluk görünen nesne bile canlı renkte yazar.
    Yeterli piksel yoksa None."""
    x, y = nokta
    y0, y1 = max(0, y - yaricap), min(maske.shape[0], y + yaricap + 1)
    x0, x1 = max(0, x - yaricap), min(maske.shape[1], x + yaricap + 1)
    bolge = maske[y0:y1, x0:x1] > 0
    if bolge.sum() < 20:
        return None
    hsv = cv2.cvtColor(bgr[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
    ton = ton_ortalamasi(hsv[..., 0][bolge])
    b, g, r = cv2.cvtColor(np.uint8([[[ton, 255, 255]]]), cv2.COLOR_HSV2BGR)[0, 0]
    return int(b), int(g), int(r)


def ton_hex(ton):
    """Bir ton değerinin tam doygun halini '#rrggbb' olarak verir (buton rengi için)."""
    b, g, r = cv2.cvtColor(np.uint8([[[ton, 255, 255]]]), cv2.COLOR_HSV2BGR)[0, 0]
    return f"#{int(r):02x}{int(g):02x}{int(b):02x}"

