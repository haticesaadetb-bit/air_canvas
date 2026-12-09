"""Webcam'den notebook icin tek bir kare kaydeder.

Kullanim: python kare_kaydet.py
  Bosluk (space) tusu = kareyi samples/ornek.jpg olarak kaydet
  q = cikis
"""
import os

import cv2

os.makedirs("samples", exist_ok=True)
cap = cv2.VideoCapture(0)
while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    cv2.imshow("Kare kaydet (bosluk = kaydet, q = cikis)", frame)
    tus = cv2.waitKey(1) & 0xFF
    if tus == ord(" "):
        cv2.imwrite("samples/ornek.jpg", frame)
        print("Kaydedildi: samples/ornek.jpg")
    elif tus == ord("q"):
        break
cap.release()
cv2.destroyAllWindows()
