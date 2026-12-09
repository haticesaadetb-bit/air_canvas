import cv2
import numpy as np


def bos(x):
    pass


cap = cv2.VideoCapture(0)

cv2.namedWindow("Ayarlar")
cv2.createTrackbar("H alt", "Ayarlar", 35, 179, bos)
cv2.createTrackbar("S alt", "Ayarlar", 80, 255, bos)
cv2.createTrackbar("V alt", "Ayarlar", 60, 255, bos)
cv2.createTrackbar("H ust", "Ayarlar", 85, 179, bos)
cv2.createTrackbar("S ust", "Ayarlar", 255, 255, bos)
cv2.createTrackbar("V ust", "Ayarlar", 255, 255, bos)

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    h_alt = cv2.getTrackbarPos("H alt", "Ayarlar")
    s_alt = cv2.getTrackbarPos("S alt", "Ayarlar")
    v_alt = cv2.getTrackbarPos("V alt", "Ayarlar")
    h_ust = cv2.getTrackbarPos("H ust", "Ayarlar")
    s_ust = cv2.getTrackbarPos("S ust", "Ayarlar")
    v_ust = cv2.getTrackbarPos("V ust", "Ayarlar")

    alt = np.array([h_alt, s_alt, v_alt])
    ust = np.array([h_ust, s_ust, v_ust])

    maske = cv2.inRange(hsv, alt, ust)
    sonuc = cv2.bitwise_and(frame, frame, mask=maske)

    cv2.imshow("Kamera", frame)
    cv2.imshow("Maske", maske)
    cv2.imshow("Sonuc", sonuc)

    tus = cv2.waitKey(1) & 0xFF
    if tus == ord("q"):
        break
    elif tus == ord("p"):
        print("alt =", [h_alt, s_alt, v_alt], " ust =", [h_ust, s_ust, v_ust])

cap.release()
cv2.destroyAllWindows()