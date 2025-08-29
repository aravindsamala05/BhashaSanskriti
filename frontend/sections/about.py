import streamlit as st
import os
from PIL import Image

# -------------------------------------------------
# ✅ Page Title and Intro
# -------------------------------------------------
st.set_page_config(page_title="About | BhashaSanskriti")

st.title("ℹ️ About BhashaSanskriti")

st.markdown(
    """
    Welcome to **BhashaSanskriti** – a multilingual, multimodal AI-powered platform  
    designed to preserve and explore India’s rich cultural heritage.  

    ### 🌐 Features
    ✅ AI Chat Assistant to answer heritage-related questions  
    ✅ Voice-to-voice translation in Indian languages and dialects  
    ✅ Contribute cultural data (text, images, audio, video)  
    ✅ Explore educational resources curated by AI  
    """
)

# -------------------------------------------------
# ✅ Load and Display Team Photo
# -------------------------------------------------
image_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'team_photo.jpg')
image_path = os.path.abspath(image_path)

if os.path.exists(image_path):
    image_team = Image.open(image_path)
    # ✅ Use updated parameter
    st.image(image_team, caption="🤝 Our Team", use_container_width=True)
else:
    st.error(
        "❌ team_photo.jpg not found in frontend/assets folder.\n"
        "➡️ Please place an image named 'team_photo.jpg' in the 'frontend/assets' directory."
    )

# -------------------------------------------------
# ✅ Additional Information
# -------------------------------------------------
st.markdown(
    """
    ### ✨ Vision
    To make India’s diverse heritage easily accessible and interactive for everyone.

    ### 💡 How you can help
    You can upload your own cultural contributions — whether it’s a folk song,  
    a local proverb, or photos of art and architecture.  
    Together we build a community-driven archive of our heritage. 💛
    """
)
