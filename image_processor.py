"""
E-ticaret Ürün Görseli İşleme Pipeline'ı
Rembg + OpenCV + Renk Normalizasyonu ile profesyonel e-ticaret görseli üretir.
"""

import cv2
import numpy as np
from PIL import Image
from rembg import remove
import io


TARGET_SIZE = 800
PADDING_RATIO = 0.08  # Ürün etrafındaki boşluk oranı


def pil_to_cv2(pil_image: Image.Image) -> np.ndarray:
    """PIL görüntüsünü OpenCV formatına çevirir."""
    if pil_image.mode == "RGBA":
        return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGBA2BGRA)
    return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)


def cv2_to_pil(cv2_image: np.ndarray) -> Image.Image:
    """OpenCV görüntüsünü PIL formatına çevirir."""
    if len(cv2_image.shape) == 3 and cv2_image.shape[2] == 4:
        return Image.fromarray(cv2.cvtColor(cv2_image, cv2.COLOR_BGRA2RGBA))
    return Image.fromarray(cv2.cvtColor(cv2_image, cv2.COLOR_BGR2RGB))


def remove_background(pil_image: Image.Image) -> Image.Image:
    """
    Adım 1 & 2: Ürün segmentasyonu ve arka plan kaldırma.
    rembg kütüphanesi ile yapay zeka destekli arka plan temizleme.
    """
    img_bytes = io.BytesIO()
    pil_image.save(img_bytes, format="PNG")
    img_bytes.seek(0)

    result_bytes = remove(img_bytes.read())
    result_image = Image.open(io.BytesIO(result_bytes)).convert("RGBA")
    return result_image


def apply_clahe_enhancement(rgb_array: np.ndarray) -> np.ndarray:
    """
    Adım 3: CLAHE algoritması ile ışık ve kontrast optimizasyonu.
    LAB renk uzayında uygulanarak doğal görünüm korunur.
    """
    lab = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2LAB)
    l, a, b = cv2.split(lab)

    # CLAHE - Adaptive Histogram Equalization
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l_enhanced = clahe.apply(l)

    lab_enhanced = cv2.merge([l_enhanced, a, b])
    enhanced = cv2.cvtColor(lab_enhanced, cv2.COLOR_LAB2RGB)
    return enhanced


def apply_sharpening(rgb_array: np.ndarray) -> np.ndarray:
    """
    Adım 4: Gürültü azaltma ve keskinleştirme filtresi.
    Ürün detaylarını netleştirir.
    """
    # Hafif bulanıklaştırma (gürültü azaltma)
    blurred = cv2.GaussianBlur(rgb_array, (3, 3), 0)

    # Unsharp masking ile keskinleştirme
    kernel = np.array([
        [0, -0.5, 0],
        [-0.5, 3, -0.5],
        [0, -0.5, 0]
    ])
    sharpened = cv2.filter2D(rgb_array, -1, kernel)

    # Hafifçe uygula - doğal görünüm korunur
    result = cv2.addWeighted(rgb_array, 0.4, sharpened, 0.6, 0)
    return np.clip(result, 0, 255).astype(np.uint8)


def normalize_colors(rgb_array: np.ndarray) -> np.ndarray:
    """
    Renk uzayı normalizasyonu.
    Beyaz dengesi ve doygunluk optimizasyonu.
    """
    # HSV'de doygunluk artışı
    hsv = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.05, 0, 255)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 1.02, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)


def center_on_canvas(rgba_image: Image.Image) -> Image.Image:
    """
    Adım 5: Ürünü merkez kompozisyona yerleştirme.
    800x800 beyaz kanvas üzerinde ürünü ortalar.
    """
    # Alpha kanalından ürün sınırlarını tespit et
    alpha = np.array(rgba_image.split()[3])
    rows = np.any(alpha > 10, axis=1)
    cols = np.any(alpha > 10, axis=0)

    if not rows.any() or not cols.any():
        # Şeffaf görüntü ise boş kanvas döndür
        canvas = Image.new("RGB", (TARGET_SIZE, TARGET_SIZE), (255, 255, 255))
        return canvas

    rmin, rmax = np.where(rows)[0][[0, -1]]
    cmin, cmax = np.where(cols)[0][[0, -1]]

    # Ürünü kırp
    cropped = rgba_image.crop((cmin, rmin, cmax + 1, rmax + 1))
    w, h = cropped.size

    # Padding hesapla
    padding = int(TARGET_SIZE * PADDING_RATIO)
    available = TARGET_SIZE - 2 * padding

    # En-boy oranını koruyarak ölçekle
    scale = min(available / w, available / h)
    new_w = int(w * scale)
    new_h = int(h * scale)

    resized = cropped.resize((new_w, new_h), Image.LANCZOS)

    # Beyaz kanvas oluştur
    canvas = Image.new("RGBA", (TARGET_SIZE, TARGET_SIZE), (255, 255, 255, 255))

    # Merkeze yapıştır
    paste_x = (TARGET_SIZE - new_w) // 2
    paste_y = (TARGET_SIZE - new_h) // 2
    canvas.paste(resized, (paste_x, paste_y), resized)

    # RGB'ye dönüştür (beyaz arka plan ile birleştir)
    final = Image.new("RGB", (TARGET_SIZE, TARGET_SIZE), (255, 255, 255))
    final.paste(canvas.convert("RGB"), mask=canvas.split()[3])
    return final


def add_subtle_shadow(rgb_image: Image.Image) -> Image.Image:
    """
    Ürünün altına profesyonel studio gölgesi ekler.
    """
    img_array = np.array(rgb_image)
    h, w = img_array.shape[:2]

    # Gölge gradyanı oluştur
    shadow_height = int(h * 0.04)
    shadow_y_start = h - shadow_height - int(h * 0.05)
    shadow_y_end = shadow_y_start + shadow_height

    shadow_y_start = max(0, shadow_y_start)
    shadow_y_end = min(h, shadow_y_end)

    # Elips şekli gölge için alpha maskesi
    for y in range(shadow_y_start, shadow_y_end):
        alpha = 1 - (y - shadow_y_start) / max(shadow_y_end - shadow_y_start, 1)
        shadow_alpha = int(alpha * 25)
        img_array[y, w // 4:3 * w // 4] = np.clip(
            img_array[y, w // 4:3 * w // 4].astype(int) - shadow_alpha,
            0, 255
        ).astype(np.uint8)

    return Image.fromarray(img_array)


def process_product_image(pil_image: Image.Image) -> Image.Image:
    """
    Ana işleme pipeline'ı.
    Tüm adımları sırasıyla uygular.

    Pipeline:
    1. Arka plan kaldırma (rembg)
    2. Işık & kontrast iyileştirme (CLAHE)
    3. Gürültü azaltma & keskinleştirme
    4. Renk normalizasyonu
    5. Merkez kompozisyon (800x800)
    6. Studio gölge efekti

    Returns:
        PIL.Image: İşlenmiş 800x800 ürün görseli
    Raises:
        Exception: İşleme başarısız olursa
    """
    # 1. Arka plan kaldır
    rgba_image = remove_background(pil_image)

    # 2. RGB kanalında işleme yap
    rgb_array = np.array(rgba_image.convert("RGB"))
    alpha_array = np.array(rgba_image.split()[3])

    # 3. CLAHE kontrast iyileştirme
    rgb_enhanced = apply_clahe_enhancement(rgb_array)

    # 4. Keskinleştirme & gürültü azaltma
    rgb_sharpened = apply_sharpening(rgb_enhanced)

    # 5. Renk normalizasyonu
    rgb_normalized = normalize_colors(rgb_sharpened)

    # Alpha kanalını yeniden birleştir
    result_rgba = Image.fromarray(rgb_normalized)
    result_rgba.putalpha(Image.fromarray(alpha_array))

    # 6. Merkez kompozisyon
    centered = center_on_canvas(result_rgba)

    # 7. Hafif gölge
    final = add_subtle_shadow(centered)

    return final
