# 🛍️ PixelShop AI · E-Ticaret Ürün Görseli Optimizasyonu

Ürün fotoğraflarını tek tıkla profesyonel e-ticaret standartlarına dönüştüren yapay zeka destekli platform.

## 🚀 Özellikler

- **Arka Plan Kaldırma** — rembg AI motoru ile hassas segmentasyon
- **CLAHE Kontrast İyileştirme** — Studio kalitesinde ışık optimizasyonu
- **Gürültü Azaltma** — Gaussian + Unsharp masking
- **Renk Normalizasyonu** — HSV tabanlı doğal renk koruması
- **Merkez Kompozisyon** — 800×800 e-ticaret standardı
- **Gemini AI Analizi** — Ürün kategorisi ve optimizasyon önerileri

## 📦 Kurulum

```bash
# 1. Sanal ortam oluştur
python -m venv venv
venv\Scripts\activate

# 2. Bağımlılıkları yükle
pip install -r requirements.txt

# 3. API anahtarını ayarla
copy .env.example .env
# .env dosyasını düzenleyip GEMINI_API_KEY ekle

# 4. Uygulamayı başlat
streamlit run app.py
```

## 🔑 Gemini API Anahtarı (Opsiyonel)

Gemini AI analizi için:
1. [Google AI Studio](https://aistudio.google.com/app/apikey) adresine git
2. API anahtarı oluştur
3. `.env` dosyasına ekle: `GEMINI_API_KEY=your_key_here`

> API anahtarı olmadan uygulama çalışmaya devam eder — AI analizi devre dışı kalır.

## 🔬 İşleme Pipeline'ı

```
Görsel Yükleme
      ↓
Arka Plan Kaldırma  (rembg)
      ↓
CLAHE Kontrast      (OpenCV)
      ↓
Keskinleştirme      (Unsharp Mask)
      ↓
Renk Normalizasyonu (HSV)
      ↓
Merkez Kompozisyon  (800×800)
      ↓
AI Analizi          (Gemini)
      ↓
PNG İndirme
```

## 📐 Teknik Detaylar

| Parametre | Değer |
|-----------|-------|
| Çıktı Boyutu | 800×800 piksel |
| Format | PNG (kayıpsız) |
| CLAHE Clip Limit | 2.0 |
| CLAHE Grid | 8×8 |
| Padding Oranı | %8 |

## 🛠️ Teknoloji Yığını

- **Frontend**: Streamlit
- **Görüntü İşleme**: OpenCV, Pillow
- **AI Segmentasyon**: rembg (ONNX)
- **AI Analizi**: Google Gemini 1.5 Flash
