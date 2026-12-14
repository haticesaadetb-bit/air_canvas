"""Çizim tahtası: üst buton şeridi, tuval katmanı, silgi, yumuşatma, nesne renginde yazma."""
import cv2
import numpy as np

BAR_H = 60  # üstteki buton şeridinin yüksekliği (piksel)

# (şerit yazısı, çizim rengi BGR). cv2.putText Türkçe karakter çizemediği için ASCII.
# "Nesne" düğmesinin rengi sabit değildir (None): takip edilen nesnenin o anki rengi kullanılır.
BUTONLAR = [
    ("Nesne", None),
    ("Mavi", (255, 80, 0)),
    ("Kirmizi", (0, 0, 255)),
    ("Sari", (0, 220, 255)),
    ("Mor", (200, 0, 150)),
    ("Silgi", (60, 60, 60)),
    ("Temizle", (150, 150, 150)),
]


def buton_bul(x, y, genislik):
    """(x, y) hangi butonun içinde? Şeridin dışındaysa None."""
    if y >= BAR_H:
        return None
    return min(int(x / (genislik / len(BUTONLAR))), len(BUTONLAR) - 1)


def seridi_ciz(img, aktif, nesne_rengi=None):
    bw = img.shape[1] // len(BUTONLAR)
    for i, (isim, renk) in enumerate(BUTONLAR):
        if renk is None:                                   # "Nesne": canlı renk örneği
            renk = nesne_rengi if nesne_rengi is not None else (90, 90, 90)
        x0 = i * bw
        cv2.rectangle(img, (x0, 0), (x0 + bw, BAR_H), renk, -1)
        if i == aktif:
            cv2.rectangle(img, (x0 + 2, 2), (x0 + bw - 2, BAR_H - 2), (255, 255, 255), 3)
        b, g, r = renk
        yazi = (0, 0, 0) if (0.114 * b + 0.587 * g + 0.299 * r) > 160 else (255, 255, 255)
        cv2.putText(img, isim, (x0 + 6, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.55, yazi, 2)


class CizimTahtasi:
    def __init__(self):
        self.tuval = None        # çizimlerin tutulduğu katman (kameradan ayrı)
        self.onceki = None       # bir önceki karedeki nokta
        self.yumusak = None      # yumuşatılmış işaretçi konumu
        self.aktif = 0           # seçili buton (0 = Nesne rengi)
        self.kalem = 5           # kalem kalınlığı
        self.silgi = 30          # silgi yarıçapı
        self.alfa = 0.4          # yeni ölçümün ağırlığı (küçük = daha yumuşak ama gecikmeli)
        self.nesne_rengi = None  # takip edilen nesnenin (yumuşatılmış) rengi, BGR

    def temizle(self):
        if self.tuval is not None:
            self.tuval[:] = 0
        self.onceki = None

    def guncelle(self, kare_shape, nokta, nesne_rengi=None):
        """Bir karelik çizim mantığı.
        nokta: işaretçinin (x, y) konumu ya da None. nesne_rengi: o karede ölçülen nesne rengi (BGR)."""
        if self.tuval is None or self.tuval.shape != kare_shape:
            self.tuval = np.zeros(kare_shape, np.uint8)
        if nesne_rengi is not None:            # renk ölçümü de titreyebilir: %20 yeni, %80 eski
            if self.nesne_rengi is None:
                self.nesne_rengi = nesne_rengi
            else:
                self.nesne_rengi = tuple(int(0.8 * o + 0.2 * n) for o, n in zip(self.nesne_rengi, nesne_rengi))
        if nokta is None:                      # nesne kayboldu: çizgi zincirini kopar
            self.onceki = self.yumusak = None
            return
        if self.yumusak is None:
            self.yumusak = nokta
        else:                                  # üstel yumuşatma
            a = self.alfa
            self.yumusak = (int((1 - a) * self.yumusak[0] + a * nokta[0]),
                            int((1 - a) * self.yumusak[1] + a * nokta[1]))
        secilen = buton_bul(self.yumusak[0], self.yumusak[1], kare_shape[1])
        if secilen is not None:                # şeridin içindeyiz: çizme, buton seç
            if BUTONLAR[secilen][0] == "Temizle":
                self.temizle()
            else:
                self.aktif = secilen
            self.onceki = None
            return
        isim, renk = BUTONLAR[self.aktif]      # çizim alanındayız
        if renk is None:                       # "Nesne" modu: nesnenin rengiyle yaz
            renk = self.nesne_rengi
        if isim == "Silgi":
            cv2.circle(self.tuval, self.yumusak, self.silgi, (0, 0, 0), -1)
        elif self.onceki is not None and renk is not None:
            cv2.line(self.tuval, self.onceki, self.yumusak, renk, self.kalem)
        self.onceki = self.yumusak

    def birlestir(self, kare):
        """Tuvali kameranın üstüne bindirir ve buton şeridini çizer."""
        sonuc = kare.copy()
        if self.tuval is not None:
            cizili = self.tuval.any(axis=2)
            sonuc[cizili] = self.tuval[cizili]
        seridi_ciz(sonuc, self.aktif, self.nesne_rengi)
        return sonuc

    def beyaz_zeminli(self):
        """Kaydetmek için: beyaz zemin üzerinde sadece çizim."""
        if self.tuval is None:
            return None
        beyaz = np.full_like(self.tuval, 255)
        cizili = self.tuval.any(axis=2)
        beyaz[cizili] = self.tuval[cizili]
        return beyaz

