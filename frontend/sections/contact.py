import streamlit as st
import requests
from streamlit_lottie import st_lottie

# Load Lottie animation
def load_lottie_url(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()

st.set_page_config(page_title="Contact Us | BhashaSanskriti", layout="centered")

# Custom styling
st.markdown("""
    <style>
    .main-title {
        font-size: 3rem;
        font-weight: bold;
        color: #FF6F61;
        text-align: center;
        margin-bottom: 0.5rem;
        font-family: 'Segoe UI', sans-serif;
    }
    .subtitle {
        text-align: center;
        font-size: 1.2rem;
        color: #555;
        margin-bottom: 2rem;
        font-family: 'Segoe UI', sans-serif;
    }
    .social-icons img {
        width: 32px;
        margin-right: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# Lottie animation
lottie_contact = load_lottie_url("https://assets10.lottiefiles.com/packages/lf20_puciaact.json")

st.markdown('<div class="main-title">Get in Touch</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">We’d love to hear from you! Reach out with any questions or suggestions.</div>', unsafe_allow_html=True)

# Layout
col1, col2 = st.columns([1, 1])
with col1:
    st_lottie(lottie_contact, speed=1, height=300, key="contact")
with col2:
    with st.form("contact_form"):
        name = st.text_input("👤 Your Name")
        email = st.text_input("📧 Your Email")
        message = st.text_area("💬 Message", height=150)
        submit = st.form_submit_button("📨 Send Message")

        if submit:
            if name and email and message:
                st.success("✅ Thank you! Your message has been sent.")
                # Here, you could optionally send this to your backend or save it
            else:
                st.error("❌ Please fill out all fields.")

# Divider
st.markdown("---")

# Social media links
st.markdown("""
<div class="social-icons" style="text-align:center;">
    <a href="mailto:bhashasanskriti@support.in" target="_blank"><img src="https://img.icons8.com/color/48/000000/apple-mail.png"/></a>
    <a href="https://github.com/NithishKumarSNK" target="_blank"><img src="https://img.icons8.com/color/48/000000/github--v1.png"/></a>
    <a href="https://www.linkedin.com/in/yourprofile" target="_blank"><img src="https://img.icons8.com/color/48/000000/linkedin.png"/></a>
    <a href="https://www.instagram.com/yourprofile" target="_blank"><img src="https://img.icons8.com/color/48/000000/instagram-new.png"/></a>
</div>
""", unsafe_allow_html=True)

st.markdown("<p style='text-align:center; margin-top:10px;'>📮 You can also email us at <strong>bhashasanskriti@support.in</strong></p>", unsafe_allow_html=True)
