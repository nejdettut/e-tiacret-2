"""
E-Ticaret AI Ürün Görseli Optimizasyon Sistemi
Streamlit tabanlı profesyonel e-ticaret görsel işleme uygulaması.
"""

import streamlit as st
from PIL import Image
import io
import time
import base64
from image_processor import process_product_image
from gemini_integration import analyze_product_image

# ──────────────────────────────────────────────────────────────────────────────
# Sayfa Yapılandırması
# ──────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PixelShop AI · Ürün Görseli Optimizasyonu",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ──────────────────────────────────────────────────────────────────────────────
# CSS Stil Sistemi
# ──────────────────────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Global Reset ── */
* { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #F8F9FC !important;
    color: #1A1D2E;
}

/* Streamlit arka plan */
.stApp {
    background: linear-gradient(145deg, #F0F4FF 0%, #F8F9FC 40%, #FFF5F0 100%) !important;
    min-height: 100vh;
}

/* Yan panel gizle */
section[data-testid="stSidebar"] { display: none !important; }

/* ── Header ── */
.hero-header {
    text-align: center;
    padding: 56px 20px 48px;
    animation: fadeInDown 0.7s ease both;
}
.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
    color: #fff;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    padding: 6px 18px;
    border-radius: 100px;
    margin-bottom: 24px;
}
.hero-title {
    font-size: clamp(32px, 5vw, 52px) !important;
    font-weight: 800 !important;
    line-height: 1.15 !important;
    letter-spacing: -1.5px !important;
    color: #1A1D2E !important;
    margin-bottom: 16px !important;
    -webkit-text-fill-color: #1A1D2E !important;
}
.hero-title span {
    color: #6366F1 !important;
    -webkit-text-fill-color: #6366F1 !important;
}
.hero-sub {
    font-size: 17px !important;
    color: #4B5563 !important;
    -webkit-text-fill-color: #4B5563 !important;
    font-weight: 400 !important;
    max-width: 560px !important;
    margin: 0 auto !important;
    line-height: 1.75 !important;
}

/* ── Kart Bileşeni ── */
.card {
    background: #FFFFFF;
    border: 1px solid #E8ECF4;
    border-radius: 20px;
    padding: 28px;
    box-shadow: 0 2px 8px rgba(99,102,241,0.06),
                0 8px 32px rgba(0,0,0,0.04);
    transition: box-shadow 0.3s ease, transform 0.3s ease;
    animation: fadeInUp 0.6s ease both;
}
.card:hover {
    box-shadow: 0 4px 16px rgba(99,102,241,0.12),
                0 16px 48px rgba(0,0,0,0.06);
    transform: translateY(-2px);
}
.card-title {
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: #9CA3AF;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* ── Upload Alanı ── */
.upload-zone {
    border: 2px dashed #C7D2FE;
    border-radius: 16px;
    padding: 48px 24px;
    text-align: center;
    background: linear-gradient(135deg, #F5F3FF 0%, #EEF2FF 100%);
    transition: all 0.3s ease;
    cursor: pointer;
}
.upload-zone:hover {
    border-color: #6366F1;
    background: linear-gradient(135deg, #EDE9FE 0%, #E0E7FF 100%);
}
.upload-icon {
    font-size: 48px;
    margin-bottom: 16px;
    display: block;
}
.upload-text {
    font-size: 16px;
    font-weight: 600;
    color: #4338CA;
    margin-bottom: 8px;
}
.upload-hint {
    font-size: 13px;
    color: #9CA3AF;
}

/* Streamlit uploader override */
[data-testid="stFileUploader"] {
    background: transparent !important;
}
[data-testid="stFileUploader"] section {
    border: 2px dashed #C7D2FE !important;
    border-radius: 16px !important;
    background: linear-gradient(135deg, #F5F3FF 0%, #EEF2FF 100%) !important;
    padding: 32px !important;
    transition: all 0.3s ease !important;
}
[data-testid="stFileUploader"] section:hover {
    border-color: #6366F1 !important;
    background: linear-gradient(135deg, #EDE9FE 0%, #E0E7FF 100%) !important;
}
[data-testid="stFileUploader"] label { display: none !important; }

/* ── Görsel Önizleme Kutusu ── */
.preview-box {
    background: #F8F9FC;
    border-radius: 16px;
    padding: 16px;
    text-align: center;
    border: 1px solid #E8ECF4;
    min-height: 320px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}
.preview-empty {
    color: #D1D5DB;
    font-size: 64px;
    margin-bottom: 12px;
}
.preview-empty-text {
    color: #D1D5DB;
    font-size: 14px;
    font-weight: 500;
}

/* ── Buton ── */
.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 50%, #A855F7 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 16px 32px !important;
    font-size: 16px !important;
    font-weight: 700 !important;
    letter-spacing: 0.3px !important;
    font-family: 'Inter', sans-serif !important;
    cursor: pointer !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 20px rgba(99,102,241,0.4) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 32px rgba(99,102,241,0.5) !important;
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 50%, #9333EA 100%) !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
}

/* ── Download Butonu ── */
.download-btn a {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    width: 100%;
    background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 16px 32px !important;
    font-size: 16px !important;
    font-weight: 700 !important;
    font-family: 'Inter', sans-serif !important;
    text-decoration: none !important;
    cursor: pointer !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 20px rgba(16,185,129,0.4) !important;
}
.download-btn a:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 32px rgba(16,185,129,0.5) !important;
}

/* ── İstatistik Kartı ── */
.stat-card {
    background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
    border-radius: 16px;
    padding: 20px;
    text-align: center;
    color: white;
    box-shadow: 0 4px 20px rgba(99,102,241,0.3);
}
.stat-value {
    font-size: 28px;
    font-weight: 800;
    line-height: 1;
    margin-bottom: 6px;
}
.stat-label {
    font-size: 12px;
    font-weight: 500;
    opacity: 0.85;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

/* ── AI Analiz Etiketi ── */
.ai-tag {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #F0FDF4;
    color: #15803D;
    border: 1px solid #BBF7D0;
    border-radius: 100px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 600;
    margin: 4px 4px 4px 0;
}
.ai-tag-purple {
    background: #F5F3FF;
    color: #6D28D9;
    border-color: #DDD6FE;
}

/* ── Progress & Spinner override ── */
.stProgress > div > div > div {
    background: linear-gradient(135deg, #6366F1 0%, #A855F7 100%) !important;
    border-radius: 100px !important;
}
.stSpinner > div {
    border-top-color: #6366F1 !important;
}

/* ── Bildirim ── */
.success-banner {
    background: linear-gradient(135deg, #ECFDF5 0%, #F0FDF4 100%);
    border: 1px solid #A7F3D0;
    border-left: 4px solid #10B981;
    border-radius: 12px;
    padding: 16px 20px;
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 14px;
    font-weight: 500;
    color: #065F46;
    margin: 16px 0;
}
.error-banner {
    background: #FFF5F5;
    border: 1px solid #FED7D7;
    border-left: 4px solid #EF4444;
    border-radius: 12px;
    padding: 16px 20px;
    font-size: 14px;
    font-weight: 500;
    color: #991B1B;
    margin: 16px 0;
}

/* ── Pipeline Adımları ── */
.pipeline-step {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 0;
    border-bottom: 1px solid #F3F4F6;
    font-size: 14px;
    color: #374151;
    font-weight: 500;
}
.pipeline-step:last-child { border-bottom: none; }
.step-icon {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
    color: white;
    font-size: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

/* ── Footer ── */
.footer {
    text-align: center;
    padding: 40px 20px;
    color: #9CA3AF;
    font-size: 13px;
    font-weight: 500;
    border-top: 1px solid #F3F4F6;
    margin-top: 60px;
}
.footer span { color: #6366F1; }

/* ── Animasyonlar ── */
@keyframes fadeInDown {
    from { opacity: 0; transform: translateY(-24px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(24px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50%       { opacity: 0.6; }
}
.animate-pulse { animation: pulse 2s infinite; }

/* ── Görüntü tam genişlik ── */
[data-testid="stImage"] img {
    border-radius: 12px !important;
    width: 100% !important;
    object-fit: contain !important;
}

/* ── Divider ── */
hr { border: none; border-top: 1px solid #F3F4F6; margin: 8px 0; }

/* ── Boşluk yönetimi ── */
.block-container {
    padding-top: 0 !important;
    padding-bottom: 40px !important;
    max-width: 1200px !important;
}
</style>
""",
    unsafe_allow_html=True,
)


# ──────────────────────────────────────────────────────────────────────────────
# Yardımcı Fonksiyonlar
# ──────────────────────────────────────────────────────────────────────────────
def image_to_bytes(pil_image: Image.Image, fmt: str = "PNG") -> bytes:
    buf = io.BytesIO()
    pil_image.save(buf, format=fmt, optimize=True)
    return buf.getvalue()


def bytes_to_base64(data: bytes) -> str:
    return base64.b64encode(data).decode()


def render_download_button(img_bytes: bytes, filename: str):
    b64 = bytes_to_base64(img_bytes)
    href = f'data:image/png;base64,{b64}'
    st.markdown(
        f'''<div class="download-btn">
                <a href="{href}" download="{filename}">
                    ⬇️ &nbsp; PNG Olarak İndir (800×800)
                </a>
            </div>''',
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────────────────────────────────────
# Session State
# ──────────────────────────────────────────────────────────────────────────────
if "processed_image" not in st.session_state:
    st.session_state.processed_image = None
if "original_image" not in st.session_state:
    st.session_state.original_image = None
if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "processing_time" not in st.session_state:
    st.session_state.processing_time = None


# ──────────────────────────────────────────────────────────────────────────────
# Hero Header
# ──────────────────────────────────────────────────────────────────────────────
st.markdown(
    """
<div class="hero-header">
    <div class="hero-badge">✦ &nbsp; Yapay Zeka Destekli</div>
    <h1 class="hero-title">E-Ticaret Ürün Görseli<br><span>Optimizasyonu</span></h1>
    <p class="hero-sub">
        Ürün fotoğrafınızı saniyeler içinde profesyonel studio standartlarına taşıyın.
        Tek tıkla. Sıfır tasarım bilgisi.
    </p>
</div>
""",
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────────────────────────────────────
# Ana Layout: Sol → Yükleme & Kontroller | Sağ → Sonuç
# ──────────────────────────────────────────────────────────────────────────────
col_left, col_right = st.columns([1, 1], gap="large")

# ── SOL KOLON ────────────────────────────────────────────────────────────────
with col_left:
    # Yükleme Kartı
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown(
        '<p class="card-title">📁 &nbsp; Görsel Yükle</p>',
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Ürün görseli seçin",
        type=["jpg", "jpeg", "png", "webp", "bmp"],
        help="JPG, PNG, WEBP veya BMP formatında ürün fotoğrafı yükleyebilirsiniz.",
        label_visibility="collapsed",
    )

    if uploaded_file:
        st.session_state.original_image = Image.open(uploaded_file).convert("RGB")
        # Orijinal önizleme
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            '<p class="card-title">🖼️ &nbsp; Orijinal Görsel</p>',
            unsafe_allow_html=True,
        )
        st.image(st.session_state.original_image, use_column_width=True)

        # Dosya bilgisi
        w, h = st.session_state.original_image.size
        file_kb = len(uploaded_file.getvalue()) / 1024
        st.markdown(
            f"""<div style="display:flex; gap:12px; margin-top:12px; flex-wrap:wrap;">
                    <span class="ai-tag ai-tag-purple">📐 {w}×{h} px</span>
                    <span class="ai-tag ai-tag-purple">💾 {file_kb:.1f} KB</span>
                    <span class="ai-tag ai-tag-purple">📄 {uploaded_file.type.split('/')[1].upper()}</span>
                </div>""",
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    # İşleme Butonu
    if uploaded_file:
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("🚀 \u00a0 AI ile Optimize Et", key="process_btn"):
            with col_right:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.markdown(
                    '<p class="card-title">⚡ &nbsp; İşleniyor...</p>',
                    unsafe_allow_html=True,
                )

                progress_bar = st.progress(0)
                status_text = st.empty()

                steps = [
                    (10, "🔍 Görüntü analiz ediliyor..."),
                    (25, "✂️ Arka plan kaldırılıyor..."),
                    (50, "💡 CLAHE ile kontrast artırılıyor..."),
                    (65, "🔬 Gürültü azaltılıyor..."),
                    (80, "🎯 Kompozisyon ayarlanıyor..."),
                    (90, "🤖 AI analizi yapılıyor..."),
                    (100, "✅ Tamamlandı!"),
                ]

                start_time = time.time()

                try:
                    # Adım 1-5: Görüntü işleme
                    for pct, msg in steps[:-2]:
                        progress_bar.progress(pct)
                        status_text.markdown(f"<p style='color:#6366F1; font-weight:600;'>{msg}</p>", unsafe_allow_html=True)
                        time.sleep(0.15)

                    processed = process_product_image(st.session_state.original_image)
                    st.session_state.processed_image = processed

                    # Adım 6: AI analizi
                    progress_bar.progress(90)
                    status_text.markdown(
                        "<p style='color:#6366F1; font-weight:600;'>🤖 AI analizi yapılıyor...</p>",
                        unsafe_allow_html=True,
                    )
                    analysis = analyze_product_image(st.session_state.original_image)
                    st.session_state.analysis = analysis

                    progress_bar.progress(100)
                    status_text.markdown(
                        "<p style='color:#10B981; font-weight:700;'>✅ Tamamlandı!</p>",
                        unsafe_allow_html=True,
                    )
                    st.session_state.processing_time = round(time.time() - start_time, 1)

                except Exception as e:
                    st.session_state.processed_image = None
                    status_text.markdown(
                        f'<div class="error-banner">❌ Görüntü işleme başarısız oldu. Lütfen tekrar deneyin.</div>',
                        unsafe_allow_html=True,
                    )

                st.markdown("</div>", unsafe_allow_html=True)

    # Pipeline Bilgi Kartı
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown(
        '<p class="card-title">🔬 &nbsp; İşleme Pipeline\'ı</p>',
        unsafe_allow_html=True,
    )
    pipeline_steps = [
        ("1", "Görüntü Yükleme & Analiz"),
        ("2", "Ürün Segmentasyonu"),
        ("3", "Arka Plan Kaldırma (rembg AI)"),
        ("4", "CLAHE Kontrast Optimizasyonu"),
        ("5", "Gürültü Azaltma & Keskinleştirme"),
        ("6", "Merkez Kompozisyon"),
        ("7", "800×800 E-ticaret Formatı"),
    ]
    for num, label in pipeline_steps:
        st.markdown(
            f"""<div class="pipeline-step">
                    <div class="step-icon">{num}</div>
                    <span>{label}</span>
                </div>""",
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)


# ── SAĞ KOLON ────────────────────────────────────────────────────────────────
with col_right:
    # Sonuç Görseli
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown(
        '<p class="card-title">✨ &nbsp; Optimize Edilmiş Görsel</p>',
        unsafe_allow_html=True,
    )

    if st.session_state.processed_image is not None:
        img = st.session_state.processed_image
        st.image(img, use_column_width=True)

        # Başarı banneri
        st.markdown(
            f'<div class="success-banner">✅ &nbsp; Görsel başarıyla optimize edildi · {st.session_state.processing_time or "-"} saniye</div>',
            unsafe_allow_html=True,
        )

        # İstatistikler
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                '<div class="stat-card"><div class="stat-value">800²</div><div class="stat-label">Piksel</div></div>',
                unsafe_allow_html=True,
            )
        with c2:
            score = st.session_state.analysis.get("quality_score", 90) if st.session_state.analysis else 90
            st.markdown(
                f'<div class="stat-card"><div class="stat-value">{score}</div><div class="stat-label">Kalite Puanı</div></div>',
                unsafe_allow_html=True,
            )
        with c3:
            st.markdown(
                '<div class="stat-card"><div class="stat-value">PNG</div><div class="stat-label">Format</div></div>',
                unsafe_allow_html=True,
            )

        # AI Analiz Sonuçları
        if st.session_state.analysis:
            st.markdown("<br>", unsafe_allow_html=True)
            analysis = st.session_state.analysis
            category = analysis.get("category", "Genel Ürün")
            suggestions = analysis.get("suggestions", [])
            optimizations = analysis.get("optimizations", [])

            st.markdown(
                f'<p class="card-title">🤖 &nbsp; AI Analiz Raporu</p>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<span class="ai-tag">📦 {category}</span>',
                unsafe_allow_html=True,
            )
            st.markdown("<br>", unsafe_allow_html=True)

            if optimizations:
                st.markdown(
                    "<p style='font-size:13px; font-weight:600; color:#6B7280; margin-bottom:10px;'>UYGULANAN OPTİMİZASYONLAR</p>",
                    unsafe_allow_html=True,
                )
                for opt in optimizations:
                    st.markdown(f'<span class="ai-tag">✓ {opt}</span>', unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)

            if suggestions:
                st.markdown(
                    "<p style='font-size:13px; font-weight:600; color:#6B7280; margin-bottom:10px;'>AI ÖNERİLERİ</p>",
                    unsafe_allow_html=True,
                )
                for sug in suggestions:
                    st.markdown(
                        f'<div class="pipeline-step"><div class="step-icon" style="background:linear-gradient(135deg,#10B981,#059669)">→</div><span style="font-size:13px;">{sug}</span></div>',
                        unsafe_allow_html=True,
                    )

        # İndirme Butonu
        st.markdown("<br>", unsafe_allow_html=True)
        img_bytes = image_to_bytes(st.session_state.processed_image)
        render_download_button(img_bytes, "pixelshop_optimize_urun.png")

    else:
        # Boş durum
        st.markdown(
            """<div class="preview-box">
                <div class="preview-empty animate-pulse">🖼️</div>
                <p class="preview-empty-text">Optimize edilmiş görsel burada görünecek</p>
            </div>""",
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# Footer
# ──────────────────────────────────────────────────────────────────────────────
st.markdown(
    """<div class="footer">
        Yapay zeka destekli görsel optimizasyon · <span>rembg</span> · <span>OpenCV CLAHE</span> · <span>Gemini AI</span>
        <br><br>
        <span>PixelShop AI</span> · E-Ticaret Görsel Optimizasyon Platformu
    </div>""",
    unsafe_allow_html=True,
)
