"""Renk takipli sanal cizim tahtasi (Air Canvas) - Python + OpenCV.

Tuslar:  q = cikis | s = kaydet | c = temizle | p = HSV degerlerini yazdir
Fare:    Goruntude nesneye sol tiklayinca HSV araligi otomatik ayarlanir.
Ustteki butonlara nesneyle (kalem ucuyla) girerek renk/silgi/temizle secilir.
"""
import time

import cv2
import numpy as np

BAR_H = 60
BUTTONS = [  # (isim, BGR renk)
    ("Mavi", (255, 80, 0)),
    ("Yesil", (0, 200, 0)),
    ("Kirmizi", (0, 0, 255)),
    ("Sari", (0, 220, 255)),
    ("Silgi", (60, 60, 60)),
    ("Temizle", (150, 150, 150)),
]
MIN_AREA = 400  # px^2, bundan kucuk konturlar yok sayilir


# ---------- Saf fonksiyonlar (test edilebilir) ----------
def make_mask(frame_bgr, lo, hi):
    hsv = cv2.cvtColor(cv2.GaussianBlur(frame_bgr, (7, 7), 0), cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array(lo), np.array(hi))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k, iterations=2)    # gurultu sil
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k, iterations=2)   # delik doldur
    return mask


def find_pointer(mask, min_area=MIN_AREA):
    """En buyuk konturun merkezi (x, y) ya da None."""
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return None
    c = max(cnts, key=cv2.contourArea)
    if cv2.contourArea(c) < min_area:
        return None
    m = cv2.moments(c)
    return int(m["m10"] / m["m00"]), int(m["m01"] / m["m00"])


def range_from_click(frame_bgr, x, y, r=5, margin=(12, 60, 60)):
    """Tiklanan bolgenin ortalama HSV'sinden alt/ust sinir uret."""
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    patch = hsv[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].reshape(-1, 3)
    h, s, v = np.median(patch, axis=0).astype(int)
    lo = (max(0, h - margin[0]), max(0, s - margin[1]), max(0, v - margin[2]))
    hi = (min(179, h + margin[0]), 255, 255)
    return lo, hi


def button_at(x, y, width):
    if y >= BAR_H:
        return None
    return min(int(x / (width / len(BUTTONS))), len(BUTTONS) - 1)


def draw_bar(img, active):
    w = img.shape[1]
    bw = w // len(BUTTONS)
    for i, (name, col) in enumerate(BUTTONS):
        x0 = i * bw
        cv2.rectangle(img, (x0, 0), (x0 + bw, BAR_H), col, -1)
        if i == active:
            cv2.rectangle(img, (x0 + 2, 2), (x0 + bw - 2, BAR_H - 2), (255, 255, 255), 3)
        cv2.putText(img, name, (x0 + 10, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)


# ---------- Ana dongu ----------
def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise SystemExit("Kamera acilamadi.")
    win = "Air Canvas"
    cv2.namedWindow(win)
    lo, hi = [35, 80, 60], [85, 255, 255]  # varsayilan: yesil
    for name, val, mx in [("H low", lo[0], 179), ("S low", lo[1], 255), ("V low", lo[2], 255),
                          ("H high", hi[0], 179), ("S high", hi[1], 255), ("V high", hi[2], 255)]:
        cv2.createTrackbar(name, win, val, mx, lambda _: None)

    click = {"pt": None}
    cv2.setMouseCallback(win, lambda e, x, y, f, p: click.update(pt=(x, y)) if e == cv2.EVENT_LBUTTONDOWN else None)

    canvas = None
    prev, smooth, active = None, None, 0
    erase_r, pen_r = 30, 5

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)  # ayna etkisi
        if canvas is None:
            canvas = np.zeros_like(frame)

        if click["pt"]:
            lo, hi = range_from_click(frame, *click["pt"])
            for n, v in zip(["H low", "S low", "V low", "H high", "S high", "V high"], [*lo, *hi]):
                cv2.setTrackbarPos(n, win, int(v))
            click["pt"] = None
        lo = [cv2.getTrackbarPos(n, win) for n in ("H low", "S low", "V low")]
        hi = [cv2.getTrackbarPos(n, win) for n in ("H high", "S high", "V high")]

        mask = make_mask(frame, lo, hi)
        pt = find_pointer(mask)

        if pt is None:
            prev = smooth = None
        else:
            # basit ustel yumusatma (titremeyi azaltir) -> grup eki icin Kalman ile degistir
            smooth = pt if smooth is None else (int(0.6 * smooth[0] + 0.4 * pt[0]),
                                                int(0.6 * smooth[1] + 0.4 * pt[1]))
            btn = button_at(smooth[0], smooth[1], frame.shape[1])
            if btn is not None:
                if BUTTONS[btn][0] == "Temizle":
                    canvas[:] = 0
                else:
                    active = btn
                prev = None
            else:
                name, col = BUTTONS[active]
                if name == "Silgi":
                    cv2.circle(canvas, smooth, erase_r, (0, 0, 0), -1)
                elif prev is not None:
                    cv2.line(canvas, prev, smooth, col, pen_r)
                prev = smooth
            cv2.circle(frame, smooth, 8, (255, 255, 255), 2)

        # canvas'i kameranin ustune bindir
        gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
        draw = gray > 0
        out = frame.copy()
        out[draw] = canvas[draw]
        draw_bar(out, active)

        cv2.imshow(win, out)
        cv2.imshow("Maske", mask)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("c"):
            canvas[:] = 0
        elif key == ord("p"):
            print("lo =", lo, " hi =", hi)
        elif key == ord("s"):
            white = np.full_like(canvas, 255)
            white[draw] = canvas[draw]
            fn = f"cizim_{int(time.time())}.png"
            cv2.imwrite(fn, white)
            print("Kaydedildi:", fn)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
