# Air Canvas: Teknik Rapor

Öğrenci: ____________________  Öğrenci No: ____________________
Ders: Görüntü İşleme Teknikleri

Baskıya uygun rapor `outputs/proje_dosyasi.pdf`, düzenlenebilir kopyası `.docx` içindedir.

## Amaç ve yöntem
Webcam önündeki renkli nesne HSV aralığıyla ayrılır. 7×7 Gaussian bulanıklaştırma, `inRange`, eliptik kernel ile opening/closing ve en büyük dış kontur (alan ≥400 px²) kullanılır. Merkez `cv2.moments` ile alınır; üstel yumuşatma varsayılan α=0.6’dır. Python, OpenCV, NumPy, Pillow ve Tkinter kullanılır.

## Mimari
`app.py` arayüz ve kamera döngüsünü; `src/renk.py` kalibrasyon, maske ve konturu; `src/cizim.py` tuval ve yumuşatmayı; `src/cember.py` renk çemberini yönetir. Akış ve mimari görselleri `outputs/` altındadır.

## Ekler ve sınırlar
Otomatik HSV kalibrasyonu, renk seçimi, silgi, PNG kaydı, FPS ve kamera ayarları vardır. Kalman, iki renkli takip ve meanShift/CamShift uygulanmamıştır. Işık değişimi ve aynı renkli nesneler izlemeyi etkiler.

Çalıştırma: `pip install -r requirements.txt`, ardından `python app.py`. GitHub: https://github.com/haticesaadetb-bit/air_canvas

