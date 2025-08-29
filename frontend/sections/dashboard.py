import streamlit as st
import requests
from streamlit_lottie import st_lottie
import random

# Load Lottie animation
def load_lottie_url(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()

st.set_page_config(page_title="Dashboard | BhashaSanskriti", layout="wide")

# Title + Animation
st.markdown("""
    <style>
    .title {
        font-size: 2.5rem;
        font-weight: 700;
        text-align: center;
        margin-top: 0;
        margin-bottom: 0.5rem;
        color: #4B0082;
        font-family: 'Segoe UI', sans-serif;
    }
    .subtitle {
        font-size: 1.1rem;
        text-align: center;
        color: #444;
        margin-bottom: 2rem;
    }
    .metric-box {
        background-color: #f9f9f9;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        box-shadow: 2px 2px 8px rgba(0,0,0,0.05);
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="title">📊 Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Monitor your contributions and explore India\'s rich linguistic and cultural diversity.</div>', unsafe_allow_html=True)

# Lottie Animation
lottie_dash = load_lottie_url("https://assets10.lottiefiles.com/packages/lf20_u4yrau.json")
st_lottie(lottie_dash, speed=1, height=200, key="dashboard_lottie")

# Simulated data (replace with real data from backend or database)
languages_uploaded = random.randint(12, 35)
total_contributions = random.randint(100, 250)
text_count = random.randint(20, 80)
audio_count = random.randint(10, 40)
image_count = random.randint(15, 50)
video_count = random.randint(5, 20)

# Stats display
st.markdown("### 📈 Contribution Overview")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Contributions", total_contributions)
with col2:
    st.metric("Text Entries", text_count)
with col3:
    st.metric("Audio Clips", audio_count)
with col4:
    st.metric("Languages", languages_uploaded)

# Tabs for deeper view
tab1, tab2 = st.tabs(["📂 Category View", "🌐 Region View"])

with tab1:
    st.markdown("#### 🗂 Contributions by Category")
    st.bar_chart({
        "Count": [text_count, audio_count, image_count, video_count]
    }, x=["Text", "Audio", "Image", "Video"])

with tab2:
    st.markdown("#### 🌎 Contributions by Region (Sample)")
    regions = ["Assam", "Tamil Nadu", "Punjab", "Kerala", "Odisha"]
    region_data = [random.randint(5, 20) for _ in regions]
    st.bar_chart({
        "Region": regions,
        "Contributions": region_data
    })

# Optional: Role-based greeting
st.markdown("---")
user_role = st.selectbox("Select your role", ["Contributor", "Admin"])
if user_role == "Contributor":
    st.info("Thanks for your valuable contributions! 🎉")
else:
    st.warning("Admin access granted. Manage submissions and approvals.")

