# Air Canvas: Renk Takipli Sanal Çizim Tahtası

Webcam önünde hareket ettirilen renkli nesnenin merkezini izleyerek havada çizim yapar. Python ve OpenCV kullanır; derin öğrenme veya hazır model yoktur.

![Maske işleme örneği](outputs/demo.gif)

## Özellikler
- HSV kaydırıcıları ve nesneye tıklayarak otomatik kalibrasyon
- Maske ve opening/closing morfolojik temizleme
- En büyük yeterli konturun ağırlık merkeziyle takip
- Hazır renkler, renk çemberi, silgi, temizleme ve PNG kaydı
- Üstel yumuşatma, FPS, pozlama/parlaklık ayarı ve Jupyter notebook

## Kurulum
Python 3.10+ önerilir.
```bash
python -m venv .venv
.venv\Scripts\activate   # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Kamera izni gerekir.

## Kullanım
Renk sekmesinden hazır renk seç veya kameradaki nesneye tıklayıp kalibre et. Maskede hedef beyaz, arka plan siyah görünmelidir. Üst şeritten renk/silgi seç; **Kaydet** ya da `s` ile PNG oluştur. `c` temizler, `q` çıkar.

## Örnekler
| Ham maske | Temiz maske |
|---|---|
| ![Ham](outputs/ham_maske.png) | ![Temiz](outputs/temiz_maske.png) |

## Proje yapısı
`app.py`: arayüz; `src/renk.py`: maske ve kontur; `src/cizim.py`: tuval; `src/cember.py`: renk çemberi; `notebook.ipynb`: adım adım yöntemler; `testler/`: kontroller.

## Sınırlamalar
Aynı renkte nesneler karışabilir; ışık değişiminde kalibrasyon gerekebilir. Siyah, beyaz ve gri ton tabanlı takibe uygun değildir. Kalman, iki renkli takip ve meanShift/CamShift karşılaştırması uygulanmamıştır.

Teknik rapor: `outputs/proje_dosyasi.pdf` / `.docx` · Sunum: `outputs/sunum.pptx` · Notlar: `outputs/sunum_notlari.md`

GitHub: https://github.com/haticesaadetb-bit/air_canvas

