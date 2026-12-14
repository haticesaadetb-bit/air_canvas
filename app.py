"""Air Canvas v2: koyu temalı Tkinter arayüzü.

Sol: kamera + çizim. Sağ: sekmeler (Renk çemberi / Ayarlar / Kamera), maske önizlemesi, düğmeler.
Kısayollar: c = temizle, s = kaydet, q = çıkış.
"""
import time
import tkinter as tk
from tkinter import ttk

import cv2
import numpy as np
from PIL import Image, ImageTk

from src import cember, renk
from src.cizim import CizimTahtasi

VIDEO_G, VIDEO_Y = 640, 480
MASKE_G, MASKE_Y = 160, 120

# ---- Koyu tema renkleri ----
BG = "#12131a"       # pencere zemini
CARD = "#1c1e28"     # kart / panel zemini
CARD2 = "#2a2d3d"    # ikincil yüzey (kaydırıcı yolu, pasif sekme)
TEXT = "#e6e8f0"
MUTED = "#8b90a3"
ACCENT = "#6c8cff"
GOOD = "#3ddc97"
FONT = "Segoe UI"


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def pil_foto(img):
    """OpenCV (BGR ya da tek kanal) görüntüsünü Tkinter'ın gösterebileceği formata çevirir."""
    if img.ndim == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return ImageTk.PhotoImage(Image.fromarray(img))


def tema_kur(root):
    """ttk bileşenlerini koyu temaya boyar."""
    root.configure(bg=BG)
    st = ttk.Style(root)
    st.theme_use("clam")
    st.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(0, 0, 0, 0),
                 bordercolor=BG, lightcolor=BG, darkcolor=BG)
    st.configure("TNotebook.Tab", background=CARD2, foreground=MUTED, padding=(16, 7),
                 borderwidth=0, font=(FONT, 10, "bold"),
                 bordercolor=CARD2, lightcolor=CARD2, darkcolor=CARD2)
    st.map("TNotebook.Tab", bordercolor=[("selected", CARD)], lightcolor=[("selected", CARD)],
           darkcolor=[("selected", CARD)])
    st.map("TNotebook.Tab", background=[("selected", CARD)], foreground=[("selected", TEXT)])
    st.configure("Modern.Horizontal.TScale", background=ACCENT, troughcolor=CARD2, bordercolor=CARD,
                 lightcolor=ACCENT, darkcolor=ACCENT, gripcount=0)
    st.configure("Modern.TCheckbutton", background=CARD, foreground=TEXT, font=(FONT, 10))
    st.map("Modern.TCheckbutton", background=[("active", CARD)],
           indicatorcolor=[("selected", ACCENT), ("!selected", CARD2)])
    st.configure("Aksan.TButton", background=ACCENT, foreground="white", font=(FONT, 10, "bold"),
                 padding=(10, 8), borderwidth=0, focusthickness=0)
    st.map("Aksan.TButton", background=[("active", "#8aa3ff"), ("pressed", "#5873d9")])
    st.configure("Ikincil.TButton", background=CARD2, foreground=TEXT, font=(FONT, 10),
                 padding=(10, 8), borderwidth=0, focusthickness=0)
    st.map("Ikincil.TButton", background=[("active", "#383c52"), ("pressed", "#22253a")])


class Uygulama:
    def __init__(self, root):
        self.root = root
        root.title("Air Canvas")
        tema_kur(root)
        root.protocol("WM_DELETE_WINDOW", self.kapat)

        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)   # Windows; olmazsa varsayılan
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(0)
        # MJPG biçimi çoğu webcam'de 30 FPS'e izin verir (varsayılan biçim bazen 15 FPS'te kalır)
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, VIDEO_G)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, VIDEO_Y)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        # Önceki bir program pozlamayı elle bırakmış olabilir (sürücü ayarı hatırlar): otomatiğe dön
        self.cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.75)

        self.tahta = CizimTahtasi()
        self.son_kare = None
        self.fps = 0.0
        self.t_onceki = time.time()
        self.mesaj = ""
        self.t_kamera = 0.0
        self.t_islem = 0.0
        self.parlaklik = 0.0
        self.kare_no = 0

        # Ayar değişkenleri (başlangıç: yeşil)
        self.merkez = tk.IntVar(value=renk.ON_AYARLAR["Yeşil"][0])
        self.tolerans = tk.IntVar(value=renk.ON_AYARLAR["Yeşil"][1])
        self.s_min = tk.IntVar(value=60)
        self.v_min = tk.IntVar(value=50)
        self.kernel = tk.IntVar(value=1)
        self.tekrar = tk.IntVar(value=1)
        self.kalem = tk.IntVar(value=5)
        self.yumusatma = tk.IntVar(value=60)
        self.maske_goster = tk.BooleanVar(value=True)
        self.hizli_mod = tk.BooleanVar(value=True)          # pozlamayı elle kıs (test edilen iyi ayar)
        self.pozlama = tk.IntVar(value=-5)                   # -5 ≈ 31 ms: 30 FPS için sınır, bu kamerada iyi çalıştı
        self.yazilim_parlaklik = tk.IntVar(value=154)        # %100 = değişiklik yok; 154 bu kamerada iyi çalıştı

        self._pozlama_isi = None
        self._cember_bekliyor = False
        self.pozlama.trace_add("write", lambda *a: self.pozlama_planla())
        self.merkez.trace_add("write", lambda *a: self.cember_planla())
        self.tolerans.trace_add("write", lambda *a: self.cember_planla())

        self.cember_taban = cember.taban_olustur(hex_rgb(CARD))
        self.arayuz_kur()
        self.cember_guncelle()
        self.pozlama_uygula()      # hızlı mod açıksa pozlamayı hemen ayarla
        root.bind("<c>", lambda e: self.tahta.temizle())
        root.bind("<s>", lambda e: self.kaydet())
        root.bind("<q>", lambda e: self.kapat())
        self.dongu()

    # ------------------------------------------------------------ yardımcı bileşenler
    def etiket(self, ebeveyn, metin, **kw):
        kw.setdefault("bg", ebeveyn["bg"])
        kw.setdefault("fg", TEXT)
        kw.setdefault("font", (FONT, 10))
        return tk.Label(ebeveyn, text=metin, **kw)

    def slider(self, ebeveyn, etiket, degisken, a, b):
        """Etiket + değer + kaydırıcı. Tamsayı çalışır."""
        satir = tk.Frame(ebeveyn, bg=CARD)
        satir.pack(fill="x", pady=(0, 8))
        ust = tk.Frame(satir, bg=CARD)
        ust.pack(fill="x")
        self.etiket(ust, etiket).pack(side="left")
        deger = self.etiket(ust, str(degisken.get()), fg=ACCENT, font=(FONT, 10, "bold"))
        deger.pack(side="right")
        olcek = ttk.Scale(satir, from_=a, to=b, orient="horizontal", style="Modern.Horizontal.TScale")
        olcek.set(degisken.get())
        olcek.pack(fill="x", pady=(2, 0))

        def hareket(v):
            n = int(round(float(v)))
            if degisken.get() != n:
                degisken.set(n)
        olcek.configure(command=hareket)

        def degisti(*_):
            n = degisken.get()
            deger.configure(text=str(n))
            if int(round(olcek.get())) != n:
                olcek.set(n)
        degisken.trace_add("write", degisti)

    # ------------------------------------------------------------ arayüz
    def arayuz_kur(self):
        sol = tk.Frame(self.root, bg=BG)
        sol.grid(row=0, column=0, padx=(14, 7), pady=14, sticky="n")
        sag = tk.Frame(self.root, bg=BG)
        sag.grid(row=0, column=1, padx=(7, 14), pady=14, sticky="n")

        # --- Sol: başlık, kamera, durum ---
        baslik = tk.Frame(sol, bg=BG)
        baslik.pack(fill="x", pady=(0, 8))
        self.etiket(baslik, "Air Canvas", bg=BG, font=(FONT, 16, "bold")).pack(side="left")
        self.etiket(baslik, "  renk takipli sanal çizim tahtası", bg=BG, fg=MUTED).pack(side="left", pady=(5, 0))

        self.video = tk.Label(sol, bg=CARD, borderwidth=0, highlightthickness=1,
                              highlightbackground=CARD2, padx=0, pady=0)
        self.video.pack()
        self.video.bind("<Button-1>", self.video_tikla)

        durum = tk.Frame(sol, bg=BG)
        durum.pack(fill="x", pady=(8, 0))
        self.fps_lbl = self.etiket(durum, "FPS --", bg=BG, font=(FONT, 12, "bold"))
        self.fps_lbl.pack(side="left")
        self.bilgi_lbl = self.etiket(durum, "", bg=BG, fg=MUTED)
        self.bilgi_lbl.pack(side="left", padx=12)
        self.nesne_lbl = self.etiket(durum, "● Nesne yok", bg=BG, fg=MUTED, font=(FONT, 10, "bold"))
        self.nesne_lbl.pack(side="right")
        self.mesaj_lbl = self.etiket(sol, "", bg=BG, fg=ACCENT, justify="left", wraplength=VIDEO_G)
        self.mesaj_lbl.pack(anchor="w", pady=(2, 0))

        # --- Sağ: sekmeler ---
        sekmeler = ttk.Notebook(sag)
        sekmeler.pack(fill="x")
        renk_sek = tk.Frame(sekmeler, bg=CARD, padx=14, pady=12)
        ayar_sek = tk.Frame(sekmeler, bg=CARD, padx=14, pady=12)
        kamera_sek = tk.Frame(sekmeler, bg=CARD, padx=14, pady=12)
        sekmeler.add(renk_sek, text="Renk")
        sekmeler.add(ayar_sek, text="Ayarlar")
        sekmeler.add(kamera_sek, text="Kamera")

        # Renk sekmesi: hazır renkler + çember
        self.etiket(renk_sek, "Hazır renkler", fg=MUTED).pack(anchor="w")
        self.hazir_canvas = tk.Canvas(renk_sek, width=cember.BOYUT, height=44, bg=CARD, highlightthickness=0)
        self.hazir_canvas.pack(pady=(4, 8))
        self.etiket(renk_sek, "Renk çemberi (tıkla ya da sürükle)", fg=MUTED).pack(anchor="w")
        self.cember_canvas = tk.Canvas(renk_sek, width=cember.BOYUT, height=cember.BOYUT,
                                       bg=CARD, highlightthickness=0)
        self.cember_canvas.pack(pady=4)
        self.cember_img = self.cember_canvas.create_image(0, 0, anchor="nw")
        c = cember.BOYUT // 2
        self.cember_ad = self.cember_canvas.create_text(c, c - 8, text="", font=(FONT, 15, "bold"))
        self.cember_ton = self.cember_canvas.create_text(c, c + 14, text="", font=(FONT, 10))
        self.cember_canvas.bind("<Button-1>", self.cember_tikla)
        self.cember_canvas.bind("<B1-Motion>", self.cember_tikla)
        self.etiket(renk_sek, "Kameradaki nesneye tıkla: ton, S ve V\nsınırları otomatik ayarlanır.",
                    fg=MUTED, justify="left").pack(anchor="w", pady=(4, 0))

        # Ayarlar sekmesi
        self.slider(ayar_sek, "Ton toleransı (±H)", self.tolerans, 1, 40)
        self.slider(ayar_sek, "Minimum doygunluk (S)", self.s_min, 0, 255)
        self.slider(ayar_sek, "Minimum parlaklık (V)", self.v_min, 0, 255)
        self.slider(ayar_sek, "Kernel (boyut = 2k+1)", self.kernel, 0, 5)
        self.slider(ayar_sek, "Tekrar", self.tekrar, 0, 4)
        self.slider(ayar_sek, "Kalem kalınlığı", self.kalem, 1, 20)
        self.slider(ayar_sek, "Yumuşatma", self.yumusatma, 0, 90)

        # Kamera sekmesi
        ttk.Checkbutton(kamera_sek, text="Hızlı mod: pozlamayı elle kıs", style="Modern.TCheckbutton",
                        variable=self.hizli_mod, command=self.pozlama_uygula).pack(anchor="w", pady=(0, 10))
        self.slider(kamera_sek, "Pozlama (-7 hızlı ... -3 parlak)", self.pozlama, -7, -3)
        self.slider(kamera_sek, "Yazılım parlaklığı (%)", self.yazilim_parlaklik, 100, 400)
        self.etiket(kamera_sek, "FPS düşükse hızlı modu aç. Görüntü kararırsa\nışığı artır ya da yazılım parlaklığını yükselt.\n"
                                "Hedef: parlaklık 70-130, FPS ~30.", fg=MUTED, justify="left").pack(anchor="w")

        # --- Sağ alt: maske önizleme kartı ---
        kart = tk.Frame(sag, bg=CARD, padx=14, pady=12)
        kart.pack(fill="x", pady=10)
        # Başlangıçta siyah bir resim koyuyoruz: Label boyutu piksel olarak ancak resimle belirlenir
        self.maske_foto = pil_foto(np.zeros((MASKE_Y, MASKE_G), np.uint8))
        self.maske_lbl = tk.Label(kart, image=self.maske_foto, bg=CARD, borderwidth=0, highlightthickness=0)
        self.maske_lbl.pack(side="left")
        yan = tk.Frame(kart, bg=CARD)
        yan.pack(side="left", padx=12, anchor="n")
        self.etiket(yan, "Temiz maske", font=(FONT, 11, "bold")).pack(anchor="w")
        self.etiket(yan, "Sadece takip edilen\nnesne beyaz görünmeli.", fg=MUTED, justify="left").pack(anchor="w")
        ttk.Checkbutton(yan, text="Göster", style="Modern.TCheckbutton",
                        variable=self.maske_goster).pack(anchor="w", pady=(6, 0))

        # --- Düğmeler ---
        dugmeler = tk.Frame(sag, bg=BG)
        dugmeler.pack(fill="x")
        ttk.Button(dugmeler, text="Temizle", style="Ikincil.TButton",
                   command=self.tahta.temizle).pack(side="left", expand=True, fill="x", padx=(0, 4))
        ttk.Button(dugmeler, text="Kaydet", style="Aksan.TButton",
                   command=self.kaydet).pack(side="left", expand=True, fill="x", padx=4)
        ttk.Button(dugmeler, text="Çıkış", style="Ikincil.TButton",
                   command=self.kapat).pack(side="left", expand=True, fill="x", padx=(4, 0))

    # ------------------------------------------------------------ renk seçimi
    def secili_ad(self):
        """Mevcut ayar bir hazır renkle birebir aynıysa onun adı, değilse None."""
        ayar = (self.merkez.get(), self.tolerans.get())
        for ad, (m, t) in renk.ON_AYARLAR.items():
            if ayar == (m, t):
                return ad
        return None

    def hazirlari_ciz(self):
        cv = self.hazir_canvas
        cv.delete("all")
        secili = self.secili_ad()
        adlar = list(renk.ON_AYARLAR)
        adim = cember.BOYUT / len(adlar)
        for i, ad in enumerate(adlar):
            cx, cy = adim * (i + 0.5), 22
            r = 13
            oval = cv.create_oval(cx - r, cy - r, cx + r, cy + r, fill=renk.ton_hex(renk.ON_AYARLAR[ad][0]),
                                  outline="white" if ad == secili else CARD2, width=3 if ad == secili else 1)
            cv.tag_bind(oval, "<Button-1>", lambda e, a=ad: self.on_ayar_sec(a))
            cv.tag_bind(oval, "<Enter>", lambda e: cv.configure(cursor="hand2"))
            cv.tag_bind(oval, "<Leave>", lambda e: cv.configure(cursor=""))

    def cember_planla(self):
        """Birden fazla değişkenin art arda değişmesinde (ör. kalibrasyon) çemberi bir kez çizeriz."""
        if not self._cember_bekliyor:
            self._cember_bekliyor = True
            self.root.after_idle(self.cember_guncelle)

    def cember_guncelle(self):
        self._cember_bekliyor = False
        m, t = self.merkez.get(), self.tolerans.get()
        self.cember_foto = ImageTk.PhotoImage(Image.fromarray(cember.isaretle(self.cember_taban, m, t)))
        self.cember_canvas.itemconfig(self.cember_img, image=self.cember_foto)
        r, g, b = cv2.cvtColor(np.uint8([[[m, 255, 255]]]), cv2.COLOR_HSV2RGB)[0, 0]
        yazi = "#111111" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "#ffffff"
        self.cember_canvas.itemconfig(self.cember_ad, text=self.secili_ad() or "Özel", fill=yazi)
        self.cember_canvas.itemconfig(self.cember_ton, text=f"ton {m} ±{t}", fill=yazi)
        self.hazirlari_ciz()

    def on_ayar_sec(self, ad):
        merkez, tol = renk.ON_AYARLAR[ad]
        self.merkez.set(merkez)
        self.tolerans.set(tol)

    def cember_tikla(self, olay):
        ton = cember.tondan_tikla(olay.x, olay.y)
        if ton is not None:
            self.merkez.set(ton)

    def video_tikla(self, olay):
        """Kamera görüntüsündeki bir noktaya tıklayınca takip ayarlarını o nesneye göre kalibre eder."""
        if self.son_kare is None:
            return
        x = min(max(olay.x, 0), self.son_kare.shape[1] - 1)
        y = min(max(olay.y, 0), self.son_kare.shape[0] - 1)
        sonuc = renk.otomatik_kalibre(self.son_kare, x, y)
        if sonuc is None:
            self.mesaj = "Seçilen nokta renksiz (gri/beyaz/siyah). Canlı renkli bir nesneye tıkla."
            return
        merkez, tol, s_min, v_min = sonuc
        self.merkez.set(merkez)
        self.tolerans.set(tol)
        self.s_min.set(s_min)
        self.v_min.set(v_min)
        self.mesaj = f"Kalibre edildi: ton {merkez} ±{tol}, S≥{s_min}, V≥{v_min}"

    # ------------------------------------------------------------ kamera / dosya
    def pozlama_planla(self):
        """Kaydırıcı hareket ederken her adımda komut göndermeyiz; durunca 0.3 sn sonra bir kez uygularız."""
        if self._pozlama_isi is not None:
            self.root.after_cancel(self._pozlama_isi)
        self._pozlama_isi = self.root.after(300, self.pozlama_uygula)

    def pozlama_uygula(self):
        """Hızlı mod açıksa pozlamayı elle ayarlar, kapalıysa kameranın otomatik moduna döner."""
        if self.hizli_mod.get():
            self.cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)    # DirectShow'da 0.25 = elle
            self.cap.set(cv2.CAP_PROP_EXPOSURE, self.pozlama.get())
        else:
            self.cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.75)    # 0.75 = otomatik

    def kaydet(self):
        img = self.tahta.beyaz_zeminli()
        if img is None:
            return
        dosya = f"cizim_{int(time.time())}.png"
        cv2.imwrite(dosya, img)
        self.mesaj = f"Kaydedildi: {dosya}"

    def kapat(self):
        if self.hizli_mod.get():
            self.cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.75)   # kamerayı elle pozlamada bırakma
        self.cap.release()
        self.root.destroy()

    # ------------------------------------------------------------ ana döngü
    def dongu(self):
        t0 = time.perf_counter()
        ok, kare = self.cap.read()
        t1 = time.perf_counter()
        nokta = None
        if ok:
            kare = cv2.flip(kare, 1)
            kazanc = self.yazilim_parlaklik.get()
            if kazanc != 100:
                kare = cv2.convertScaleAbs(kare, alpha=kazanc / 100.0)
            self.parlaklik = 0.9 * self.parlaklik + 0.1 * float(kare[::8, ::8].mean())
            self.son_kare = kare
            maske = renk.maske_olustur(kare, self.merkez.get(), self.tolerans.get(),
                                       self.s_min.get(), self.v_min.get())
            temiz = renk.maske_temizle(maske, self.kernel.get(), self.tekrar.get())
            nokta = renk.isaretci_bul(temiz)

            self.tahta.kalem = self.kalem.get()
            self.tahta.alfa = 1.0 - self.yumusatma.get() / 100.0
            rengi = renk.nesne_rengi(kare, temiz, nokta) if nokta else None
            self.tahta.guncelle(kare.shape, nokta, rengi)
            sonuc = self.tahta.birlestir(kare)
            if self.tahta.yumusak is not None:
                cv2.circle(sonuc, self.tahta.yumusak, 8, (255, 255, 255), 2)

            self.video_foto = pil_foto(sonuc)
            self.video.configure(image=self.video_foto)
            if self.maske_goster.get():
                kucuk = cv2.resize(temiz, (MASKE_G, MASKE_Y), interpolation=cv2.INTER_AREA)
                self.maske_foto = pil_foto(kucuk)
                self.maske_lbl.configure(image=self.maske_foto)

            t2 = time.perf_counter()
            self.t_kamera = 0.9 * self.t_kamera + 0.1 * (t1 - t0) * 1000
            self.t_islem = 0.9 * self.t_islem + 0.1 * (t2 - t1) * 1000
            simdi = time.time()
            self.fps = 0.9 * self.fps + 0.1 / max(simdi - self.t_onceki, 1e-6)
            self.t_onceki = simdi

            self.kare_no += 1
            if self.kare_no % 4 == 0:      # yazıları her karede değil, 4 karede bir güncelle
                self.fps_lbl.configure(text=f"FPS {self.fps:.0f}")
                self.bilgi_lbl.configure(text=f"kamera {self.t_kamera:.0f} ms · işlem {self.t_islem:.0f} ms · "
                                              f"parlaklık {self.parlaklik:.0f}")
                self.nesne_lbl.configure(text="● Nesne bulundu" if nokta else "● Nesne yok",
                                         fg=GOOD if nokta else MUTED)
                self.mesaj_lbl.configure(text=self.mesaj)
        self.root.after(1, self.dongu)


if __name__ == "__main__":
    pencere = tk.Tk()
    Uygulama(pencere)
    pencere.mainloop()

