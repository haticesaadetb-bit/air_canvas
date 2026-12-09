import time

import cv2
import numpy as np


def bos(x):
    pass


MIN_ALAN = 400
BAR_H = 60          # üstteki buton şeridinin yüksekliği
KALEM = 5           # kalem kalınlığı
SILGI = 30          # silgi yarıçapı

# (isim, çizim rengi BGR)
BUTONLAR = [
    ("Mavi", (255, 80, 0)),
    ("Kirmizi", (0, 0, 255)),
    ("Sari", (0, 220, 255)),
    ("Mor", (200, 0, 150)),
    ("Silgi", (60, 60, 60)),
    ("Temizle", (150, 150, 150)),
]


def buton_bul(x, y, genislik):
    """(x, y) noktası hangi butonun içinde? Şeridin dışındaysa None."""
    if y >= BAR_H:
        return None
    return min(int(x / (genislik / len(BUTONLAR))), len(BUTONLAR) - 1)


def seridi_ciz(img, aktif):
    bw = img.shape[1] // len(BUTONLAR)
    for i, (isim, renk) in enumerate(BUTONLAR):
        x0 = i * bw
        cv2.rectangle(img, (x0, 0), (x0 + bw, BAR_H), renk, -1)
        if i == aktif:
            cv2.rectangle(img, (x0 + 2, 2), (x0 + bw - 2, BAR_H - 2), (255, 255, 255), 3)
        cv2.putText(img, isim, (x0 + 8, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)


cap = cv2.VideoCapture(0)

cv2.namedWindow("Ayarlar")
cv2.createTrackbar("H alt", "Ayarlar", 30, 179, bos)
cv2.createTrackbar("S alt", "Ayarlar", 50, 255, bos)
cv2.createTrackbar("V alt", "Ayarlar", 70, 255, bos)
cv2.createTrackbar("H ust", "Ayarlar", 62, 179, bos)
cv2.createTrackbar("S ust", "Ayarlar", 255, 255, bos)
cv2.createTrackbar("V ust", "Ayarlar", 255, 255, bos)
cv2.createTrackbar("Kernel", "Ayarlar", 1, 10, bos)
cv2.createTrackbar("Tekrar", "Ayarlar", 1, 5, bos)

tuval = None        # çizimlerin tutulduğu katman
onceki = None       # bir önceki karedeki nokta
yumusak = None      # titremeyi azaltmak için yumuşatılmış nokta
aktif = 0           # seçili buton

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    if tuval is None:
        tuval = np.zeros_like(frame)

    hsv = cv2.cvtColor(cv2.GaussianBlur(frame, (7, 7), 0), cv2.COLOR_BGR2HSV)
    alt = np.array([cv2.getTrackbarPos(n, "Ayarlar") for n in ("H alt", "S alt", "V alt")])
    ust = np.array([cv2.getTrackbarPos(n, "Ayarlar") for n in ("H ust", "S ust", "V ust")])
    maske = cv2.inRange(hsv, alt, ust)

    k = 2 * cv2.getTrackbarPos("Kernel", "Ayarlar") + 1
    tekrar = cv2.getTrackbarPos("Tekrar", "Ayarlar")
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    temiz = cv2.morphologyEx(maske, cv2.MORPH_OPEN, kernel, iterations=tekrar)
    temiz = cv2.morphologyEx(temiz, cv2.MORPH_CLOSE, kernel, iterations=tekrar)

    # --- nesnenin merkezini bul ---
    nokta = None
    konturlar, _ = cv2.findContours(temiz, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if konturlar:
        en_buyuk = max(konturlar, key=cv2.contourArea)
        if cv2.contourArea(en_buyuk) > MIN_ALAN:
            m = cv2.moments(en_buyuk)
            nokta = (int(m["m10"] / m["m00"]), int(m["m01"] / m["m00"]))

    # --- çizim mantığı ---
    if nokta is None:
        onceki = None
        yumusak = None
    else:
        # üstel yumuşatma: yeni nokta %40, eski nokta %60
        if yumusak is None:
            yumusak = nokta
        else:
            yumusak = (int(0.6 * yumusak[0] + 0.4 * nokta[0]),
                       int(0.6 * yumusak[1] + 0.4 * nokta[1]))

        secilen = buton_bul(yumusak[0], yumusak[1], frame.shape[1])
        if secilen is not None:                      # şeridin içindeyiz
            if BUTONLAR[secilen][0] == "Temizle":
                tuval[:] = 0
            else:
                aktif = secilen
            onceki = None
        else:                                        # çizim alanındayız
            isim, renk = BUTONLAR[aktif]
            if isim == "Silgi":
                cv2.circle(tuval, yumusak, SILGI, (0, 0, 0), -1)
            elif onceki is not None:
                cv2.line(tuval, onceki, yumusak, renk, KALEM)
            onceki = yumusak
        cv2.circle(frame, yumusak, 8, (255, 255, 255), 2)   # "kalem ucu" göstergesi

    # --- tuvali kameranın üstüne bindir ---
    cizili = cv2.cvtColor(tuval, cv2.COLOR_BGR2GRAY) > 0
    sonuc = frame.copy()
    sonuc[cizili] = tuval[cizili]
    seridi_ciz(sonuc, aktif)

    cv2.imshow("Air Canvas", sonuc)
    cv2.imshow("Temiz maske", temiz)

    tus = cv2.waitKey(1) & 0xFF
    if tus == ord("q"):
        break
    elif tus == ord("c"):
        tuval[:] = 0
    elif tus == ord("s"):
        beyaz = np.full_like(tuval, 255)
        beyaz[cizili] = tuval[cizili]
        dosya = f"cizim_{int(time.time())}.png"
        cv2.imwrite(dosya, beyaz)
        print("Kaydedildi:", dosya)

cap.release()
cv2.destroyAllWindows()