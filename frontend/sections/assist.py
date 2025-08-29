import streamlit as st
from streamlit_lottie import st_lottie
import requests

# -------------------------------------------------
# ✅ Helper to load Lottie animation from URL
# -------------------------------------------------
def load_lottieurl(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()

# -------------------------------------------------
# ✅ Page Setup
# -------------------------------------------------
st.set_page_config(page_title="AI Assist Tools | BhashaSanskriti")

st.title("🧠 AI Assist Tools")
st.write(
    "Use AI to transcribe, translate, summarize, or get answers in your language"
)

# -------------------------------------------------
# ✅ Lottie Animation
# -------------------------------------------------
# Using a public Lottie animation URL
ai_lottie = load_lottieurl("https://assets8.lottiefiles.com/packages/lf20_t24tpvcu.json")

# Show animation if loaded
if ai_lottie:
    st_lottie(ai_lottie, height=250)
else:
    st.error("❌ Could not load the Lottie animation. Please check the URL or JSON file.")

# -------------------------------------------------
# ✅ Tool Sections
# -------------------------------------------------
st.subheader("🎙️ Audio Transcription")
st.write("Upload audio and get text transcription in your selected language.")

st.subheader("🌐 Translate")
st.write("Translate uploaded content into various Indian languages and dialects.")

st.subheader("📝 Summarize")
st.write("Summarize uploaded text or audio for quick insights.")

st.subheader("🤖 Multilingual Q&A")
st.write("Ask questions in your language and get AI-powered answers.")

# -------------------------------------------------
# ✅ File Upload Section
# -------------------------------------------------
st.markdown("### 📂 Upload Audio")
uploaded_audio = st.file_uploader("Upload audio file (.mp3, .wav)", type=["mp3", "wav"])

if uploaded_audio:
    st.success(f"✅ File uploaded: {uploaded_audio.name}")

st.info("Limit 200MB per file • Supported formats: MP3, WAV")

spoken_lang = st.selectbox("Spoken Language", ["Hindi", "Telugu", "Tamil", "Bengali"])
st.write(f"Selected language: **{spoken_lang}**")

st.button("Process")
