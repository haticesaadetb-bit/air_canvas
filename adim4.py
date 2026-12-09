import cv2
import numpy as np


def bos(x):
    pass


MIN_ALAN = 400   # bundan küçük konturlar gürültü sayılır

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

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)

    hsv = cv2.cvtColor(cv2.GaussianBlur(frame, (7, 7), 0), cv2.COLOR_BGR2HSV)

    alt = np.array([cv2.getTrackbarPos(n, "Ayarlar") for n in ("H alt", "S alt", "V alt")])
    ust = np.array([cv2.getTrackbarPos(n, "Ayarlar") for n in ("H ust", "S ust", "V ust")])
    maske = cv2.inRange(hsv, alt, ust)

    k = 2 * cv2.getTrackbarPos("Kernel", "Ayarlar") + 1
    tekrar = cv2.getTrackbarPos("Tekrar", "Ayarlar")
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    temiz = cv2.morphologyEx(maske, cv2.MORPH_OPEN, kernel, iterations=tekrar)
    temiz = cv2.morphologyEx(temiz, cv2.MORPH_CLOSE, kernel, iterations=tekrar)

    # --- Yeni kısım: kontur bul, merkezi işaretle ---
    konturlar, _ = cv2.findContours(temiz, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if konturlar:
        en_buyuk = max(konturlar, key=cv2.contourArea)
        if cv2.contourArea(en_buyuk) > MIN_ALAN:
            m = cv2.moments(en_buyuk)
            cx = int(m["m10"] / m["m00"])
            cy = int(m["m01"] / m["m00"])
            cv2.drawContours(frame, [en_buyuk], -1, (0, 255, 255), 2)
            cv2.circle(frame, (cx, cy), 8, (0, 0, 255), -1)

    cv2.imshow("Kamera", frame)
    cv2.imshow("Temiz maske", temiz)

    tus = cv2.waitKey(1) & 0xFF
    if tus == ord("q"):
        break
    elif tus == ord("p"):
        print("alt =", alt.tolist(), " ust =", ust.tolist(), " kernel =", k, " tekrar =", tekrar)

cap.release()
cv2.destroyAllWindows()