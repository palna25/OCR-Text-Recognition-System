
import streamlit as st
import cv2
import pytesseract
import numpy as np
import time
import hashlib

from PIL import Image
from pytesseract import Output
from pytesseract.pytesseract import TesseractNotFoundError, TesseractError


# =========================================================
# CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="OCR Studio — Intelligent Text Extraction",
    page_icon="✳",
    layout="wide",
    initial_sidebar_state="expanded"
)

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "ocr_result": None,
    "editable_ocr_text": "",
    "file_hash": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# DESIGN SYSTEM
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --ink: #17243b;
    --muted: #7c899e;
    --soft: #a5afbf;
    --line: #e8edf3;
    --surface: #ffffff;
    --canvas: #f5f7fb;
    --teal: #268c83;
    --teal-dark: #176c67;
    --teal-soft: #e9f6f3;
    --violet: #7767d8;
    --violet-soft: #f0edff;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: var(--ink);
}

.stApp {
    background: var(--canvas);
}

header[data-testid="stHeader"] {
    display: none;
}

#MainMenu, footer {
    visibility: hidden;
}

.block-container {
    max-width: 1540px;
    padding: 1.4rem 2.2rem 1.5rem;
}

[data-testid="stVerticalBlock"] {
    gap: 0.75rem;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: #fff;
    border-right: 1px solid var(--line);
}

section[data-testid="stSidebar"] > div {
    padding: 1.5rem 1.1rem;
}

.brand-mark {
    width: 38px;
    height: 38px;
    border-radius: 12px;
    background: linear-gradient(135deg, #268c83, #5b78c8);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-size: 19px;
    font-weight: 800;
    box-shadow: 0 5px 14px rgba(38,140,131,0.2);
    margin-bottom: 13px;
}

.sidebar-brand {
    font-family: 'Manrope', sans-serif;
    font-size: 20px;
    font-weight: 800;
    color: var(--ink);
    letter-spacing: -0.7px;
}

.sidebar-caption {
    font-size: 10px;
    color: #97a2b3;
    letter-spacing: 1.4px;
    font-weight: 700;
    margin-top: 2px;
    margin-bottom: 25px;
}

.sidebar-label {
    color: #8290a5;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.1px;
    text-transform: uppercase;
    margin: 14px 0 8px;
}

.sidebar-info {
    background: #f7f9fc;
    border: 1px solid #edf0f5;
    border-radius: 10px;
    padding: 11px;
    margin-bottom: 8px;
}

.sidebar-info strong {
    display: block;
    font-size: 12px;
    color: #34435b;
    margin-bottom: 3px;
}

.sidebar-info span {
    font-size: 10px;
    color: #8a96a8;
}

/* Main hero */

.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(115deg, #172c42 0%, #214e59 60%, #287e79 100%);
    border-radius: 18px;
    padding: 27px 30px;
    color: white;
    margin-bottom: 19px;
    box-shadow: 0 10px 25px rgba(27, 59, 73, 0.10);
}

.hero:after {
    content: "";
    position: absolute;
    width: 240px;
    height: 240px;
    border-radius: 50%;
    border: 1px solid rgba(255,255,255,0.12);
    right: 8%;
    top: -125px;
    box-shadow: 0 0 0 28px rgba(255,255,255,0.025),
                0 0 0 58px rgba(255,255,255,0.02);
}

.hero-eyebrow {
    color: #a8d9d1;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 9px;
}

.hero-title {
    font-family: 'Manrope', sans-serif;
    font-size: 31px;
    line-height: 1.2;
    font-weight: 800;
    letter-spacing: -1.1px;
    color: #ffffff;
}

.hero-title span {
    color: #a8e2d5;
}

.hero-description {
    color: #d0e0e3;
    font-size: 12px;
    margin-top: 8px;
    max-width: 470px;
    line-height: 1.6;
}

.hero-meta {
    display: flex;
    align-items: center;
    gap: 9px;
    margin-top: 17px;
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.11);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 20px;
    padding: 6px 10px;
    font-size: 10px;
    font-weight: 600;
    color: #e5f4f1;
}

.hero-status {
    position: absolute;
    right: 28px;
    bottom: 27px;
    z-index: 1;
    background: rgba(255,255,255,0.11);
    border: 1px solid rgba(255,255,255,0.18);
    border-radius: 30px;
    padding: 8px 13px;
    color: #e8f8f3;
    font-size: 10px;
    font-weight: 700;
}

.status-dot {
    display: inline-block;
    width: 7px;
    height: 7px;
    background: #7be0ae;
    border-radius: 50%;
    margin-right: 6px;
}

/* Section headings */

.section-heading {
    font-family: 'Manrope', sans-serif;
    font-size: 17px;
    font-weight: 800;
    letter-spacing: -0.4px;
    color: var(--ink);
}

.section-subtitle {
    font-size: 11px;
    color: var(--muted);
    margin-top: 3px;
    margin-bottom: 9px;
}

.panel-heading {
    display: flex;
    align-items: center;
    gap: 9px;
    margin-bottom: 4px;
}

.panel-number {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 25px;
    height: 25px;
    background: var(--teal-soft);
    color: var(--teal-dark);
    border-radius: 8px;
    font-size: 10px;
    font-weight: 800;
}

.panel-title {
    font-family: 'Manrope', sans-serif;
    font-size: 14px;
    font-weight: 800;
    color: var(--ink);
}

.panel-description {
    font-size: 11px;
    color: var(--muted);
    margin: 0 0 13px 34px;
}

/* Streamlit containers */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 14px;
    box-shadow: 0 3px 12px rgba(24, 43, 71, 0.025);
}

/* Upload */

[data-testid="stFileUploader"] {
    background: #f9fbfd;
    border: 1px dashed #b9c9d5;
    border-radius: 11px;
    padding: 10px;
}

[data-testid="stFileUploader"]:hover {
    border-color: var(--teal);
    background: #f6fbfa;
}

[data-testid="stFileUploader"] section {
    padding: 7px;
}

/* Buttons */

.stButton > button,
.stDownloadButton > button {
    border-radius: 8px;
    min-height: 39px;
    font-family: 'DM Sans', sans-serif;
    font-size: 12px;
    font-weight: 700;
    transition: all 0.2s ease;
}

.stButton > button[kind="primary"] {
    background: var(--teal);
    border: 1px solid var(--teal);
    color: #fff;
}

.stButton > button[kind="primary"]:hover {
    background: var(--teal-dark);
    border-color: var(--teal-dark);
    box-shadow: 0 4px 12px rgba(38,140,131,0.18);
}

.stDownloadButton > button {
    background: #f3f6fa;
    border: 1px solid #e6ebf1;
    color: #43536a;
}

.stDownloadButton > button:hover {
    background: var(--teal-soft);
    color: var(--teal-dark);
    border-color: #c7e7df;
}

/* Inputs */

.stTextArea textarea {
    background: #fbfcfe;
    border: 1px solid #e5eaf0;
    border-radius: 10px;
    font-size: 12px;
    line-height: 1.65;
    color: #34435b;
}

.stTextArea textarea:focus {
    border-color: #75b8ad;
    box-shadow: 0 0 0 1px #75b8ad;
}

[data-testid="stSelectbox"] label,
[data-testid="stFileUploader"] label {
    font-size: 11px;
    font-weight: 700;
    color: #58677c;
}

/* Image preview */

[data-testid="stImage"] img {
    border-radius: 10px;
}

/* Metric cards */

[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid var(--line);
    border-radius: 11px;
    padding: 13px 14px;
    box-shadow: 0 3px 10px rgba(24,43,71,0.025);
}

[data-testid="stMetricLabel"] {
    font-size: 10px;
    color: #8794a8;
    font-weight: 700;
}

[data-testid="stMetricValue"] {
    color: var(--ink);
    font-family: 'Manrope', sans-serif;
    font-size: 23px;
    font-weight: 800;
}

/* Confidence card */

.confidence-card {
    background: white;
    border: 1px solid var(--line);
    border-radius: 13px;
    padding: 17px;
    height: 100%;
}

.confidence-number {
    font-family: 'Manrope', sans-serif;
    color: var(--ink);
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -1px;
}

.confidence-caption {
    color: var(--muted);
    font-size: 10px;
    margin-top: -2px;
}

.confidence-track {
    height: 8px;
    width: 100%;
    background: #edf1f5;
    border-radius: 30px;
    overflow: hidden;
    margin: 12px 0 8px;
}

.confidence-fill {
    height: 100%;
    border-radius: 30px;
    background: linear-gradient(90deg, #268c83, #69bda2);
}

.confidence-status {
    font-size: 10px;
    color: #268c83;
    font-weight: 700;
}

.breakdown-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11px;
    color: #64738a;
    padding: 7px 0;
    border-bottom: 1px solid #f0f2f6;
}

.breakdown-row:last-child {
    border-bottom: none;
}

.breakdown-row strong {
    color: var(--ink);
    font-size: 12px;
}

/* Empty states */

.empty-state {
    background: #f9fbfd;
    border: 1px dashed #d8e1ea;
    border-radius: 11px;
    padding: 28px 15px;
    text-align: center;
    margin-top: 10px;
}

.empty-icon {
    display: inline-flex;
    width: 47px;
    height: 47px;
    border-radius: 14px;
    align-items: center;
    justify-content: center;
    background: var(--teal-soft);
    font-size: 22px;
    margin-bottom: 11px;
}

.empty-title {
    color: #34435b;
    font-size: 12px;
    font-weight: 700;
}

.empty-description {
    color: #98a4b4;
    font-size: 10px;
    line-height: 1.6;
    max-width: 260px;
    margin: 6px auto 0;
}

/* Alerts and expanders */

div[data-testid="stAlert"] {
    border-radius: 10px;
    font-size: 12px;
}

details[data-testid="stExpander"] {
    background: white;
    border: 1px solid var(--line);
    border-radius: 11px;
}

/* Footer */

.app-footer {
    border-top: 1px solid #e5eaf0;
    margin-top: 24px;
    padding: 15px 0 4px;
    display: flex;
    justify-content: space-between;
    gap: 10px;
    color: #9aa5b4;
    font-size: 10px;
}

.app-footer strong {
    color: #68778d;
    font-weight: 700;
}

@media (max-width: 768px) {
    .block-container {
        padding: 1rem;
    }

    .hero {
        padding: 23px 19px;
    }

    .hero-title {
        font-size: 25px;
    }

    .hero-status {
        position: static;
        display: inline-block;
        margin-top: 15px;
    }

    .app-footer {
        flex-direction: column;
    }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("""
    <div class="brand-mark">✳</div>
    <div class="sidebar-brand">OCR Studio</div>
    <div class="sidebar-caption">IMAGE INTELLIGENCE</div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="sidebar-label">Processing configuration</div>',
        unsafe_allow_html=True
    )

    preprocessing = st.selectbox(
        "Image enhancement",
        ["Enhanced", "Basic", "None"],
        help="Enhanced enlarges and sharpens the image before recognition."
    )

    language_options = {
        "English": "eng",
        "Spanish": "spa",
        "French": "fra",
        "German": "deu"
    }

    selected_language = st.selectbox(
        "Recognition language",
        list(language_options.keys())
    )

    language_code = language_options[selected_language]

    st.markdown(
        '<div class="sidebar-label">Technology stack</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="sidebar-info">
        <strong>◈ OpenCV</strong>
        <span>Image enhancement & preprocessing</span>
    </div>
    <div class="sidebar-info">
        <strong>✳ Tesseract OCR</strong>
        <span>Text recognition & confidence analysis</span>
    </div>
    <div class="sidebar-info">
        <strong>▤ Python</strong>
        <span>Processing and application logic</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.caption("ACADEMIC PROJECT · OCR")


# =========================================================
# HERO HEADER
# =========================================================

st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">IMAGE TEXT RECOGNITION · WORKSPACE</div>
    <div class="hero-title">
        Turn images into <span>editable text.</span>
    </div>
    <div class="hero-description">
        Extract text, review recognition quality and export your results
        — all from one simple workspace.
    </div>
    <div class="hero-meta">
        <span class="hero-tag">OpenCV</span>
        <span class="hero-tag">Tesseract OCR</span>
        <span class="hero-tag">Text analytics</span>
    </div>
    <div class="hero-status">
        <span class="status-dot"></span> Workspace ready
    </div>
</div>
""", unsafe_allow_html=True)


# =========================================================
# WORKSPACE HEADING
# =========================================================

st.markdown("""
<div class="section-heading">Your workspace</div>
<div class="section-subtitle">
    Upload an image to begin the recognition process.
</div>
""", unsafe_allow_html=True)


# =========================================================
# MAIN WORKSPACE
# =========================================================

left_col, right_col = st.columns([0.94, 1.06], gap="medium")


# ---------------------------------------------------------
# LEFT: IMAGE UPLOAD
# ---------------------------------------------------------

with left_col:

    with st.container(border=True):

        st.markdown("""
        <div class="panel-heading">
            <span class="panel-number">01</span>
            <span class="panel-title">Source image</span>
        </div>
        <div class="panel-description">
            Upload the image you want to convert.
        </div>
        """, unsafe_allow_html=True)

        uploaded_file = st.file_uploader(
            "Choose an image",
            type=["jpg", "jpeg", "png"],
            label_visibility="collapsed",
            help="Supported formats: JPG, JPEG and PNG."
        )

        if uploaded_file is not None:

            image_bytes = uploaded_file.getvalue()
            current_hash = hashlib.md5(image_bytes).hexdigest()

            if current_hash != st.session_state.file_hash:
                st.session_state.file_hash = current_hash
                st.session_state.ocr_result = None
                st.session_state.editable_ocr_text = ""

            try:
                image = Image.open(uploaded_file).convert("RGB")
                image_array = np.array(image)

                image_height, image_width = image_array.shape[:2]

                st.image(
                    image,
                    width="stretch"
                )

                info_col1, info_col2 = st.columns(2)

                info_col1.caption(
                    f"**File:** {uploaded_file.name}"
                )

                info_col2.caption(
                    f"**Dimensions:** {image_width} × {image_height}"
                )

                st.markdown(
                    '<div class="sidebar-label">Current configuration</div>',
                    unsafe_allow_html=True
                )

                st.caption(
                    f"{preprocessing} enhancement · {selected_language}"
                )

                if st.button(
                    "✳  Extract text from image",
                    type="primary",
                    use_container_width=True
                ):

                    with st.spinner("Processing image and recognizing text..."):

                        start_time = time.time()

                        # Convert RGB to BGR
                        cv_image = cv2.cvtColor(
                            image_array,
                            cv2.COLOR_RGB2BGR
                        )

                        # Preprocessing
                        if preprocessing == "Enhanced":

                            resized = cv2.resize(
                                cv_image,
                                None,
                                fx=2,
                                fy=2,
                                interpolation=cv2.INTER_CUBIC
                            )

                            gray = cv2.cvtColor(
                                resized,
                                cv2.COLOR_BGR2GRAY
                            )

                            kernel = np.array([
                                [0, -1, 0],
                                [-1, 5, -1],
                                [0, -1, 0]
                            ])

                            sharpened = cv2.filter2D(
                                gray,
                                -1,
                                kernel
                            )

                            processed_image = cv2.threshold(
                                sharpened,
                                0,
                                255,
                                cv2.THRESH_BINARY + cv2.THRESH_OTSU
                            )[1]

                        elif preprocessing == "Basic":

                            gray = cv2.cvtColor(
                                cv_image,
                                cv2.COLOR_BGR2GRAY
                            )

                            processed_image = cv2.threshold(
                                gray,
                                0,
                                255,
                                cv2.THRESH_BINARY + cv2.THRESH_OTSU
                            )[1]

                        else:

                            processed_image = cv2.cvtColor(
                                cv_image,
                                cv2.COLOR_BGR2GRAY
                            )

                        # Extract text
                        extracted_text = pytesseract.image_to_string(
                            processed_image,
                            lang=language_code
                        )

                        # Confidence data
                        ocr_data = pytesseract.image_to_data(
                            processed_image,
                            lang=language_code,
                            output_type=Output.DICT
                        )

                        confidence_values = []

                        for confidence in ocr_data["conf"]:
                            try:
                                score = float(confidence)

                                if score >= 0:
                                    confidence_values.append(score)

                            except (ValueError, TypeError):
                                continue

                        average_confidence = (
                            sum(confidence_values) / len(confidence_values)
                            if confidence_values else 0
                        )

                        high_confidence = sum(
                            1 for value in confidence_values
                            if value >= 80
                        )

                        medium_confidence = sum(
                            1 for value in confidence_values
                            if 50 <= value < 80
                        )

                        low_confidence = sum(
                            1 for value in confidence_values
                            if value < 50
                        )

                        processing_time = time.time() - start_time

                        st.session_state.ocr_result = {
                            "text": extracted_text,
                            "processed_image": processed_image,
                            "average_confidence": average_confidence,
                            "confidence_values": confidence_values,
                            "high_confidence": high_confidence,
                            "medium_confidence": medium_confidence,
                            "low_confidence": low_confidence,
                            "processing_time": processing_time,
                            "preprocessing": preprocessing,
                            "language": selected_language,
                            "filename": uploaded_file.name
                        }

                        st.session_state.editable_ocr_text = extracted_text

                    st.rerun()

            except Exception as error:
                st.error(f"Unable to open this image: {error}")

        else:

            st.markdown("""
            <div class="empty-state">
                <div class="empty-icon">▧</div>
                <div class="empty-title">Your image goes here</div>
                <div class="empty-description">
                    Drag and drop an image or browse your files.
                    Supported formats: JPG, JPEG and PNG.
                </div>
            </div>
            """, unsafe_allow_html=True)


# ---------------------------------------------------------
# RIGHT: EXTRACTED TEXT
# ---------------------------------------------------------

with right_col:

    with st.container(border=True):

        st.markdown("""
        <div class="panel-heading">
            <span class="panel-number">02</span>
            <span class="panel-title">Recognized content</span>
        </div>
        <div class="panel-description">
            Review, edit and export the extracted text.
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.ocr_result is not None:

            result = st.session_state.ocr_result

            st.markdown("""
            <div style="
                display:flex;
                justify-content:space-between;
                align-items:center;
                margin-bottom:9px;
            ">
                <span style="font-size:10px;color:#8290a5;font-weight:700;">
                    EXTRACTION COMPLETE
                </span>
                <span style="
                    font-size:10px;
                    color:#268c83;
                    background:#e9f6f3;
                    padding:5px 9px;
                    border-radius:20px;
                    font-weight:700;
                ">● Ready</span>
            </div>
            """, unsafe_allow_html=True)

            st.caption(f"Source: {result['filename']}")

            edited_text = st.text_area(
                "Extracted text",
                key="editable_ocr_text",
                height=300,
                label_visibility="collapsed",
                placeholder="Recognized text will appear here..."
            )

            download_col1, download_col2 = st.columns(2)

            with download_col1:
                st.download_button(
                    "↓  Download TXT",
                    data=edited_text,
                    file_name="extracted_text.txt",
                    mime="text/plain",
                    use_container_width=True
                )

            with download_col2:
                st.download_button(
                    "↓  Export result",
                    data=edited_text,
                    file_name="ocr_result.txt",
                    mime="text/plain",
                    use_container_width=True
                )

        else:

            st.markdown("""
            <div class="empty-state" style="padding:42px 15px;">
                <div class="empty-icon">▤</div>
                <div class="empty-title">Your extracted text will appear here</div>
                <div class="empty-description">
                    Once you upload an image and run OCR,
                    the recognized text will be ready for editing and export.
                </div>
            </div>
            """, unsafe_allow_html=True)


# =========================================================
# ANALYTICS
# =========================================================

if st.session_state.ocr_result is not None:

    result = st.session_state.ocr_result
    current_text = st.session_state.editable_ocr_text

    word_count = len(current_text.split())
    character_count = len(current_text)
    line_count = len([
        line for line in current_text.splitlines()
        if line.strip()
    ])

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="section-heading">Recognition insights</div>
    <div class="section-subtitle">
        A quick overview of your extracted content and recognition quality.
    </div>
    """, unsafe_allow_html=True)

    # Metrics

    metric1, metric2, metric3, metric4 = st.columns(4)

    metric1.metric("Total words", word_count)
    metric2.metric("Characters", character_count)
    metric3.metric("Text lines", line_count)
    metric4.metric(
        "Processing time",
        f"{result['processing_time']:.2f}s"
    )

    st.markdown("<br>", unsafe_allow_html=True)

    confidence_col, breakdown_col = st.columns([1, 1.15])

    # Confidence score

    with confidence_col:

        confidence = result["average_confidence"]

        if confidence >= 80:
            confidence_status = "Strong recognition"
        elif confidence >= 50:
            confidence_status = "Moderate recognition"
        else:
            confidence_status = "Needs review"

        st.markdown(f"""
        <div class="confidence-card">
            <div class="panel-heading">
                <span class="panel-number">✳</span>
                <span class="panel-title">Recognition confidence</span>
            </div>
            <div class="confidence-number">{confidence:.1f}%</div>
            <div class="confidence-caption">
                Average Tesseract word confidence
            </div>
            <div class="confidence-track">
                <div class="confidence-fill"
                    style="width:{min(max(confidence, 0), 100)}%;">
                </div>
            </div>
            <div class="confidence-status">● {confidence_status}</div>
        </div>
        """, unsafe_allow_html=True)

    # Confidence breakdown

    with breakdown_col:

        st.markdown(f"""
        <div class="confidence-card">
            <div class="panel-heading">
                <span class="panel-number">03</span>
                <span class="panel-title">Word confidence breakdown</span>
            </div>
            <div class="breakdown-row">
                <span>🟢 High · 80–100%</span>
                <strong>{result['high_confidence']}</strong>
            </div>
            <div class="breakdown-row">
                <span>🟡 Medium · 50–79%</span>
                <strong>{result['medium_confidence']}</strong>
            </div>
            <div class="breakdown-row">
                <span>🔴 Low · Below 50%</span>
                <strong>{result['low_confidence']}</strong>
            </div>
            <div style="
                color:#9aa5b4;
                font-size:10px;
                margin-top:12px;
            ">
                Based on Tesseract's word-level confidence scores.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.caption(
        "Confidence scores are estimates and do not guarantee "
        "that every recognized word is correct."
    )

    # Processed image

    with st.expander("View processed image and technical details"):

        st.image(
            result["processed_image"],
            caption="Image supplied to Tesseract OCR",
            width="stretch"
        )

        detail1, detail2, detail3 = st.columns(3)

        detail1.write(
            f"**Enhancement:** {result['preprocessing']}"
        )

        detail2.write(
            f"**Language:** {result['language']}"
        )

        detail3.write(
            f"**Time:** {result['processing_time']:.2f} seconds"
        )

else:

    st.markdown("""
    <div style="
        background:#f0f4f8;
        border:1px solid #e5ebf1;
        border-radius:10px;
        padding:13px 15px;
        color:#78869a;
        font-size:11px;
        margin-top:15px;
    ">
        ✳ Your recognition insights and confidence analysis
        will appear here after text extraction.
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# FOOTER
# =========================================================

st.markdown("""
<div class="app-footer">
    <span><strong>OCR Studio</strong> · Image Text Recognition</span>
    <span>Powered by OpenCV & Tesseract OCR</span>
</div>
""", unsafe_allow_html=True)
