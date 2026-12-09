import cv2

def tikla(olay, x, y, bayrak, param):
    if olay == cv2.EVENT_LBUTTONDOWN:
        hsv = cv2.cvtColor(param["kare"], cv2.COLOR_BGR2HSV)
        print("Tıklanan piksel HSV =", hsv[y, x].tolist())

cap = cv2.VideoCapture(0)
veri = {"kare": None}
cv2.namedWindow("Olcum")
cv2.setMouseCallback("Olcum", tikla, veri)

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    veri["kare"] = frame
    cv2.imshow("Olcum", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()