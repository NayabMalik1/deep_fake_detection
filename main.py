import streamlit as st
import tensorflow as tf
import numpy as np
from PIL import Image
import os
import time


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="VERITAS — DeepFake Detection",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# DESIGN SYSTEM
# ------------------------------------------------------------
# Identity: a forensic analysis console, not a generic AI demo.
# Palette   : near-black slate lab background, cyan "scan" accent,
#             emerald = REAL verdict, rose = FAKE verdict.
# Type      : "Space Grotesk" for display/headlines (technical,
#             geometric), "Inter" for body copy, "JetBrains Mono"
#             for all data points, confidence scores, labels.
# Signature : the upload dropzone doubles as a "scanner bed" with
#             a sweeping scan-line and corner brackets, echoed in
#             the analysis state and result verdict badge.
# ============================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --bg: #0a0e17;
    --surface: #121a2b;
    --surface-2: #182238;
    --border: #26304a;
    --border-soft: #1c2438;
    --text: #eef1f8;
    --text-dim: #8b93ac;
    --text-faint: #5b6482;
    --accent: #22e5c9;
    --accent-dim: rgba(34, 229, 201, 0.12);
    --real: #34d399;
    --real-dim: rgba(52, 211, 153, 0.10);
    --fake: #fb7185;
    --fake-dim: rgba(251, 113, 133, 0.10);
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 15% 0%, rgba(34,229,201,0.05), transparent 40%),
        var(--bg);
}

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1180px;
}

/* ---------------- Sidebar ---------------- */

[data-testid="stSidebar"] {
    background-color: #080b13;
    border-right: 1px solid var(--border-soft);
}

[data-testid="stSidebar"] * {
    color: var(--text);
}

.brand-mark {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 22px;
    font-weight: 700;
    letter-spacing: 0.5px;
    color: var(--text);
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 2px;
}

.brand-mark span.dot {
    color: var(--accent);
}

.brand-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: var(--text-faint);
    margin-bottom: 26px;
}

.sidebar-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: var(--text-faint) !important;
    margin-top: 6px;
    margin-bottom: 10px;
}

[data-testid="stSidebar"] hr {
    border-color: var(--border-soft);
    margin: 18px 0;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    background: transparent;
    border-radius: 8px;
    padding: 2px 6px;
}

.status-chip {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    padding: 7px 12px;
    border-radius: 20px;
    border: 1px solid var(--border);
    background: var(--surface);
}

.status-chip .pulse {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--real);
    box-shadow: 0 0 0 0 rgba(52,211,153,0.6);
    animation: pulse 2s infinite;
}

.status-chip.err .pulse {
    background: var(--fake);
    animation: none;
    box-shadow: none;
}

@keyframes pulse {
    0%   { box-shadow: 0 0 0 0 rgba(52,211,153,0.55); }
    70%  { box-shadow: 0 0 0 7px rgba(52,211,153,0); }
    100% { box-shadow: 0 0 0 0 rgba(52,211,153,0); }
}

/* ---------------- Headings ---------------- */

.eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    gap: 8px;
}

.eyebrow::before {
    content: "";
    width: 18px;
    height: 1px;
    background: var(--accent);
    display: inline-block;
}

.page-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 42px;
    font-weight: 700;
    letter-spacing: -0.5px;
    color: var(--text);
    line-height: 1.15;
    margin-bottom: 8px;
}

.page-subtitle {
    color: var(--text-dim);
    font-size: 16px;
    max-width: 640px;
    margin-bottom: 34px;
    line-height: 1.55;
}

/* ---------------- Cards ---------------- */

.card {
    background: var(--surface);
    padding: 26px 28px;
    border-radius: 14px;
    border: 1px solid var(--border-soft);
    height: 100%;
}

.card h3, .card h4 {
    font-family: 'Space Grotesk', sans-serif;
    color: var(--text);
}

.metric-card {
    background: var(--surface);
    padding: 20px 22px;
    border-radius: 14px;
    border: 1px solid var(--border-soft);
    border-top: 2px solid var(--accent);
}

.metric-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    color: var(--text-faint);
    margin-bottom: 10px;
}

.metric-value {
    font-family: 'Space Grotesk', sans-serif;
    color: var(--text);
    font-size: 26px;
    font-weight: 700;
}

.step-row {
    display: flex;
    gap: 14px;
    align-items: flex-start;
    margin-bottom: 16px;
}

.step-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: var(--accent);
    background: var(--accent-dim);
    border: 1px solid rgba(34,229,201,0.3);
    width: 26px;
    height: 26px;
    min-width: 26px;
    border-radius: 7px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: 1px;
}

.step-text b {
    color: var(--text);
    font-size: 15px;
}

.step-text span {
    color: var(--text-dim);
    font-size: 13.5px;
    display: block;
    margin-top: 1px;
}

.class-tag {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    letter-spacing: 1px;
    padding: 3px 9px;
    border-radius: 6px;
    margin-bottom: 8px;
}

.class-tag.real { color: var(--real); background: var(--real-dim); border: 1px solid rgba(52,211,153,0.3); }
.class-tag.fake { color: var(--fake); background: var(--fake-dim); border: 1px solid rgba(251,113,133,0.3); }

/* ---------------- Upload dropzone (signature element) ---------------- */

.scan-frame {
    position: relative;
    border: 1px dashed var(--border);
    border-radius: 16px;
    padding: 4px;
    overflow: hidden;
}

.scan-frame::before,
.scan-frame::after {
    content: "";
    position: absolute;
    width: 22px;
    height: 22px;
    border-color: var(--accent);
    border-style: solid;
    opacity: 0.9;
    z-index: 2;
}

.scan-frame::before {
    top: 10px; left: 10px;
    border-width: 2px 0 0 2px;
    border-radius: 6px 0 0 0;
}

.scan-frame::after {
    bottom: 10px; right: 10px;
    border-width: 0 2px 2px 0;
    border-radius: 0 0 6px 0;
}

[data-testid="stFileUploaderDropzone"] {
    background: var(--surface) !important;
    border: none !important;
    border-radius: 12px !important;
}

[data-testid="stFileUploaderDropzone"] section {
    background: transparent !important;
}

[data-testid="stFileUploader"] small {
    color: var(--text-faint) !important;
    font-family: 'JetBrains Mono', monospace;
}

[data-testid="stFileUploaderDropzoneInstructions"] span {
    color: var(--text) !important;
    font-weight: 600;
}

/* ---------------- Result / verdict ---------------- */

.verdict-card {
    border-radius: 16px;
    padding: 30px 26px;
    text-align: center;
    border: 1px solid;
}

.verdict-card.real {
    background: linear-gradient(180deg, rgba(52,211,153,0.10), rgba(52,211,153,0.02));
    border-color: rgba(52,211,153,0.35);
}

.verdict-card.fake {
    background: linear-gradient(180deg, rgba(251,113,133,0.10), rgba(251,113,133,0.02));
    border-color: rgba(251,113,133,0.35);
}

.verdict-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 10px;
}

.verdict-word {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 44px;
    font-weight: 700;
    letter-spacing: 1px;
    line-height: 1;
    margin-bottom: 6px;
}

.verdict-card.real .verdict-label, .verdict-card.real .verdict-word { color: var(--real); }
.verdict-card.fake .verdict-label, .verdict-card.fake .verdict-word { color: var(--fake); }

.verdict-conf {
    font-family: 'JetBrains Mono', monospace;
    color: var(--text-dim);
    font-size: 14px;
}

.prob-row {
    display: flex;
    justify-content: space-between;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    color: var(--text-dim);
    margin-bottom: 6px;
}

.prob-bar-bg {
    width: 100%;
    height: 9px;
    border-radius: 5px;
    background: var(--surface-2);
    overflow: hidden;
    margin-bottom: 18px;
    border: 1px solid var(--border-soft);
}

.prob-bar-fill {
    height: 100%;
    border-radius: 5px;
}

/* ---------------- Misc ---------------- */

hr.divider {
    border: none;
    border-top: 1px solid var(--border-soft);
    margin: 30px 0;
}

.footer {
    text-align: center;
    color: var(--text-faint);
    padding: 40px 0 10px 0;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    letter-spacing: 0.5px;
}

.stButton > button {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 600;
    letter-spacing: 0.3px;
    border-radius: 10px !important;
    background: var(--accent) !important;
    color: #06110e !important;
    border: none !important;
    padding: 0.6rem 1rem !important;
}

.stButton > button:hover {
    filter: brightness(1.08);
}

[data-testid="stAlert"] {
    border-radius: 10px;
    font-family: 'Inter', sans-serif;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# MODEL PATH
# ============================================================

MODEL_PATH = os.path.join(
    "assets",
    "best_deepfake_efficientnet.keras"
)


# ============================================================
# LOAD MODEL
# ============================================================

@st.cache_resource
def load_model():

    if not os.path.exists(MODEL_PATH):
        return None

    model = tf.keras.models.load_model(MODEL_PATH)

    return model


model = load_model()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        '<div class="brand-mark">◆ VERITAS<span class="dot">.</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-sub">Face Authenticity Console</div>',
        unsafe_allow_html=True
    )

    st.markdown('<hr>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">Navigate</div>', unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Detection",
            "Analytics",
            "About"
        ],
        label_visibility="collapsed"
    )

    st.markdown('<hr>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">Model</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div style="font-family:'JetBrains Mono',monospace; font-size:13px; line-height:1.9; color:#c3c9dc;">
        Architecture &nbsp;·&nbsp; EfficientNetB0<br>
        Task &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;·&nbsp; Binary Classification<br>
        Input &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;·&nbsp; 160 × 160 RGB
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    if model is not None:
        st.markdown(
            '<div class="status-chip"><span class="pulse"></span>Model Online</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<div class="status-chip err"><span class="pulse"></span>Model Not Found</div>',
            unsafe_allow_html=True
        )


# ============================================================
# DASHBOARD
# ============================================================

if page == "Dashboard":

    st.markdown('<div class="eyebrow">System Overview</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-title">DeepFake Detection Console</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-subtitle">Upload a facial image and the model returns a REAL / FAKE '
        'verdict backed by a calibrated confidence score — built for fast, repeatable authenticity checks.</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        ("AI Model", "EfficientNet"),
        ("Classes", "2 — Real / Fake"),
        ("Input Size", "160 × 160"),
        ("Detection Type", "Binary"),
    ]

    for col, (label, value) in zip([col1, col2, col3, col4], metrics):
        with col:
            st.markdown(f"""
            <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height:26px'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("<h4>How It Works</h4>", unsafe_allow_html=True)

        steps = [
            ("Upload", "Provide a clear, front-facing image."),
            ("Preprocess", "Image is resized to 160 × 160 pixels."),
            ("Inference", "EfficientNet extracts and scores facial features."),
            ("Verdict", "System returns REAL or FAKE with a confidence score."),
        ]

        for i, (title, desc) in enumerate(steps, start=1):
            st.markdown(f"""
            <div class="step-row">
                <div class="step-num">{i:02d}</div>
                <div class="step-text"><b>{title}</b><span>{desc}</span></div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("<h4>Supported Classes</h4>", unsafe_allow_html=True)

        st.markdown("""
        <div class="class-tag real">REAL</div>
        <div style="color:#c3c9dc; font-size:14px; margin-bottom:18px; line-height:1.5;">
        An authentic, unaltered facial photograph.
        </div>
        <div class="class-tag fake">FAKE</div>
        <div style="color:#c3c9dc; font-size:14px; line-height:1.5;">
        An AI-generated or digitally manipulated face.
        </div>
        """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)

    st.info("Head to **Detection** in the sidebar to run an analysis on your own image.")


# ============================================================
# DETECTION PAGE
# ============================================================

elif page == "Detection":

    st.markdown('<div class="eyebrow">Live Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-title">Image Detection</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-subtitle">Upload a facial image below. The model runs entirely '
        'on-device and returns a verdict in seconds.</div>',
        unsafe_allow_html=True
    )

    if model is None:
        st.error(
            "Model file not found. Place `best_deepfake_efficientnet.keras` "
            "inside the `assets` folder to enable detection."
        )
        st.stop()

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("#### 📷 Source Image")
        st.markdown('<div class="scan-frame">', unsafe_allow_html=True)

        uploaded_file = st.file_uploader(
            "Upload Image",
            type=["jpg", "jpeg", "png", "webp"],
            help="Upload a clear, front-facing image for best results.",
            label_visibility="collapsed"
        )

        st.markdown('</div>', unsafe_allow_html=True)

        if uploaded_file is not None:
            image = Image.open(uploaded_file).convert("RGB")
            st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.image(image, use_container_width=True)
            st.markdown(
                f"<div style='font-family:JetBrains Mono,monospace; font-size:12px; "
                f"color:#8b93ac; margin-top:8px;'>FILE &nbsp;·&nbsp; {uploaded_file.name}</div>",
                unsafe_allow_html=True
            )
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            image = None

    with col2:
        st.markdown("#### 🤖 AI Verdict")

        if image is None:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(
                "<div style='color:#8b93ac; font-size:14.5px; line-height:1.6;'>"
                "Waiting for an image. Upload one on the left to run the authenticity check.</div>",
                unsafe_allow_html=True
            )
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            analyze = st.button("Analyze Image", type="primary", use_container_width=True)

            if analyze:
                with st.spinner("Scanning facial features..."):

                    time.sleep(0.4)

                    img = image.resize((160, 160))
                    img_array = np.array(img).astype("float32") / 255.0
                    img_array = np.expand_dims(img_array, axis=0)

                    prediction = model.predict(img_array, verbose=0)[0][0]

                # Model output: 0 = FAKE, 1 = REAL
                real_probability = float(prediction)
                fake_probability = 1 - real_probability

                if real_probability >= 0.5:
                    result = "REAL"
                    confidence = real_probability * 100
                else:
                    result = "FAKE"
                    confidence = fake_probability * 100

                verdict_class = "real" if result == "REAL" else "fake"

                st.markdown(f"""
                <div class="verdict-card {verdict_class}">
                    <div class="verdict-label">{"✓ Authenticity Confirmed" if result == "REAL" else "⚠ Manipulation Detected"}</div>
                    <div class="verdict-word">{result}</div>
                    <div class="verdict-conf">Confidence · {confidence:.2f}%</div>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)
                st.markdown("##### Prediction Breakdown")

                st.markdown(f"""
                <div class="prob-row"><span>REAL</span><span>{real_probability*100:.2f}%</span></div>
                <div class="prob-bar-bg">
                    <div class="prob-bar-fill" style="width:{real_probability*100:.2f}%; background:var(--real);"></div>
                </div>
                <div class="prob-row"><span>FAKE</span><span>{fake_probability*100:.2f}%</span></div>
                <div class="prob-bar-bg">
                    <div class="prob-bar-fill" style="width:{fake_probability*100:.2f}%; background:var(--fake);"></div>
                </div>
                """, unsafe_allow_html=True)

                st.caption("Prediction generated by the trained EfficientNet model.")
            else:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.markdown(
                    "<div style='color:#8b93ac; font-size:14.5px;'>"
                    "Image ready. Click <b style='color:#eef1f8;'>Analyze Image</b> to run the scan.</div>",
                    unsafe_allow_html=True
                )
                st.markdown('</div>', unsafe_allow_html=True)


# ============================================================
# ANALYTICS PAGE
# ============================================================

elif page == "Analytics":

    st.markdown('<div class="eyebrow">Model Internals</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-title">Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Architecture and interpretation details for the underlying model.</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    specs = [
        ("Architecture", "EfficientNetB0"),
        ("Classes", "Real / Fake"),
        ("Input", "160 × 160 RGB"),
    ]

    for col, (label, value) in zip([col1, col2, col3], specs):
        with col:
            st.markdown(f"""
            <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value" style="font-size:20px;">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
    <h4>Prediction Interpretation</h4>
    <div style="color:#c3c9dc; font-size:14.5px; line-height:1.7;">
    The model outputs a single probability between 0 and 1, read as follows:
    </div>
    <div style="margin-top:14px;">
        <span class="class-tag real">Probability ≥ 0.50 → REAL</span><br>
        <span class="class-tag fake">Probability &lt; 0.50 → FAKE</span>
    </div>
    <div style="color:#8b93ac; font-size:13.5px; margin-top:14px; line-height:1.6;">
    The confidence shown in Detection is the probability mass associated with the predicted class,
    not the raw model output.
    </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# ABOUT PAGE
# ============================================================

elif page == "About":

    st.markdown('<div class="eyebrow">Project Info</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-title">About VERITAS</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">AI-based Real vs Fake face classification system.</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1.3, 1], gap="large")

    with col1:
        st.markdown("""
        <div class="card">
        <h4>Overview</h4>
        <div style="color:#c3c9dc; font-size:14.5px; line-height:1.75;">
        VERITAS analyzes facial images using a deep learning classifier and returns
        a <b style="color:#eef1f8;">Real</b> or <b style="color:#eef1f8;">Fake</b> verdict, paired with a
        calibrated confidence score, so results are easy to trust and act on.
        </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="card">
        <h4>Stack</h4>
        <div style="font-family:'JetBrains Mono',monospace; font-size:13px; color:#c3c9dc; line-height:2;">
        Python<br>TensorFlow / Keras<br>EfficientNetB0<br>Streamlit<br>NumPy · Pillow
        </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
    <h4>Pipeline</h4>
    <div style="font-family:'JetBrains Mono',monospace; color:#22e5c9; font-size:14px; letter-spacing:0.3px;">
    Upload → Preprocess → EfficientNet → Prediction → Verdict
    </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# FOOTER
# ============================================================

st.markdown('<hr class="divider">', unsafe_allow_html=True)
st.markdown(
    '<div class="footer">VERITAS — DeepFake Detection System &nbsp;·&nbsp; Built with Python, TensorFlow &amp; Streamlit</div>',
    unsafe_allow_html=True
)