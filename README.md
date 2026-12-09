# Air Canvas: Renk Takipli Sanal Çizim Tahtası

Webcam önünde renkli bir nesneyi (kalem kapağı, top vb.) hareket ettirerek havada çizim yapmayı sağlayan uygulama. Python ve OpenCV ile yazıldı. Derin öğrenme ya da hazır model kullanılmadı, tamamen klasik görüntü işleme yöntemleriyle çalışır.

![Demo](outputs/demo.gif)

## Özellikler
- HSV kaydırıcılarıyla renk kalibrasyonu
- Maske oluşturma ve morfolojik temizleme (opening + closing)
- En büyük konturun merkezini takip ederek çizgi çizme
- Ekrandaki butonlarla renk seçimi, silgi ve temizleme
- Üstel yumuşatma ile titreme azaltma
- Çizimi beyaz zeminde PNG olarak kaydetme

## Kurulum
Python 3.10 veya üzeri gerekir.

```bash
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Kullanım
```bash
python air_canvas.py
```

1. **Ayarlar** penceresindeki kaydırıcılarla nesnenin rengini seç. "Temiz maske" penceresinde sadece nesne beyaz görünmeli. Varsayılan değerler yeşil nesne içindir.
2. Nesnenin ucunu üstteki renk kutularından birine götürerek renk seç.
3. Nesneyi şeridin altında hareket ettirerek çiz.
4. **Silgi** kutusu çizimi siler, **Temizle** kutusu her şeyi siler.

| Tuş | İşlev |
|---|---|
| `s` | Çizimi PNG olarak kaydet |
| `c` | Tuvali temizle |
| `p` | HSV ayarlarını terminale yazdır |
| `q` | Çıkış |

> Kamera açılmazsa kodda `cv2.VideoCapture(0)` yerine `cv2.VideoCapture(0, cv2.CAP_DSHOW)` dene.

## Notebook
`notebook.ipynb`, yöntemleri tek bir kare üzerinde adım adım gösterir. Kendi karen için:
```bash
python kare_kaydet.py
```
Bosluk tuşuyla `samples/ornek.jpg` kaydedilir. Dosya yoksa notebook sentetik bir kare kullanır.

## Ekran görüntüleri
<!-- Kendi ekran görüntülerini outputs/ klasörüne koyup buraya ekle -->
| Ham maske | Temiz maske | Çizim |
|---|---|---|
| ![](outputs/ham_maske.png) | ![](outputs/temiz_maske.png) | ![](outputs/cizim.png) |

## Yöntem özeti
1. Kare BGR'den HSV'ye çevrilir (Gaussian bulanıklaştırma sonrası).
2. `cv2.inRange` ile renk maskesi oluşturulur.
3. Opening ve closing ile maske temizlenir.
4. `cv2.findContours` ile en büyük kontur bulunur, `cv2.moments` ile merkezi hesaplanır.
5. Merkez noktalar arasına ayrı bir tuval katmanında çizgi çizilir ve kameranın üstüne bindirilir.

Ayrıntılar için `rapor.md` dosyasına bak.

## Bilinen sınırlamalar
- Sahnede takip edilen renkte başka nesne varsa o da yakalanır.
- Siyah, beyaz ve gri nesneler HSV ile kararlı takip edilemez.
- Işık koşulları değişince HSV aralığının yeniden ayarlanması gerekebilir.

## Dosyalar
```
air_canvas.py       ana uygulama
kare_kaydet.py      notebook için kare kaydı
notebook.ipynb      adım adım yöntemler
rapor.md            teknik rapor
samples/            örnek kare
outputs/            ekran görüntüleri, demo GIF
```
