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
cv2.createTrackbar("Kernel", "Ayarlar", 2, 10, bos)
cv2.createTrackbar("Tekrar", "Ayarlar", 2, 5, bos)

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)

    bulanik = cv2.GaussianBlur(frame, (7, 7), 0)
    hsv = cv2.cvtColor(bulanik, cv2.COLOR_BGR2HSV)

    alt = np.array([cv2.getTrackbarPos("H alt", "Ayarlar"),
                    cv2.getTrackbarPos("S alt", "Ayarlar"),
                    cv2.getTrackbarPos("V alt", "Ayarlar")])
    ust = np.array([cv2.getTrackbarPos("H ust", "Ayarlar"),
                    cv2.getTrackbarPos("S ust", "Ayarlar"),
                    cv2.getTrackbarPos("V ust", "Ayarlar")])

    maske = cv2.inRange(hsv, alt, ust)

    k = 2 * cv2.getTrackbarPos("Kernel", "Ayarlar") + 1   # hep tek sayı: 1, 3, 5, ...
    tekrar = cv2.getTrackbarPos("Tekrar", "Ayarlar")
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))

    temiz = cv2.morphologyEx(maske, cv2.MORPH_OPEN, kernel, iterations=tekrar)
    temiz = cv2.morphologyEx(temiz, cv2.MORPH_CLOSE, kernel, iterations=tekrar)

    cv2.imshow("Kamera", frame)
    cv2.imshow("Ham maske", maske)
    cv2.imshow("Temiz maske", temiz)

    tus = cv2.waitKey(1) & 0xFF
    if tus == ord("q"):
        break
    elif tus == ord("p"):
        print("alt =", alt.tolist(), " ust =", ust.tolist(), " kernel =", k, " tekrar =", tekrar)
    elif tus == ord("k"):
        cv2.imwrite("outputs/ham_maske.png", maske)
        cv2.imwrite("outputs/temiz_maske.png", temiz)
        print("Maskeler kaydedildi")
cap.release()
cv2.destroyAllWindows()