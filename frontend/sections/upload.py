import streamlit as st
from streamlit_lottie import st_lottie
import requests

# Lottie loader
def load_lottieurl(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()

lottie_culture = load_lottieurl("https://lottie.host/63cdd3d7-57ff-4659-b0de-6b9ecf92bca4/2yxAlZf84d.json")

# Page Config
st.set_page_config(page_title="Contribute | BhashaSanskriti", layout="centered")

# Page Styling
st.markdown("""
    <style>
        .main {
            background-color: #FDF6F0;
        }
        div.stButton > button {
            background-color: #10B981;
            color: white;
            font-weight: bold;
            border-radius: 8px;
            padding: 0.5em 2em;
            font-size: 1rem;
        }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown("## 🌺 Contribute to BhashaSanskriti")
st.markdown("### 📣 Share your regional **stories**, **recipes**, **songs**, or **traditions** with the world!")

if lottie_culture:
    st_lottie(lottie_culture, speed=1, height=250, key="culture_anim")

# Category
st.markdown("#### 🗂️ Select Category")
category = st.selectbox(
    "Choose the type of heritage you're sharing:",
    ["Festival", "Traditional Game", "Local Recipe", "Folklore", "Oral Story", "Tribal Practice", "Other"]
)

# Language
language = st.text_input("🌐 Language/Dialect", placeholder="e.g., Konkani, Bodo, Tulu...")

# Text contribution
with st.expander("📜 Add Text Contribution (optional)"):
    text_data = st.text_area("Write or paste here:", height=200, placeholder="Describe the story, festival, or tradition...")

# File uploads
with st.expander("🎧 Upload Audio"):
    audio = st.file_uploader("Upload audio file", type=["mp3", "wav", "m4a"])

with st.expander("🖼️ Upload Image"):
    image = st.file_uploader("Upload image", type=["jpg", "jpeg", "png"])

with st.expander("🎥 Upload Video"):
    video = st.file_uploader("Upload video", type=["mp4", "mov", "avi"])

# Submit button
if st.button("📤 Submit Contribution"):
    if category and language and (text_data or audio or image or video):
        st.success("✅ Thank you for your contribution! 🌸")
    else:
        st.error("⚠️ Please provide at least one form of content (text, audio, image, or video).")
