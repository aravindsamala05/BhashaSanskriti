import streamlit as st
from deep_translator import GoogleTranslator
from gtts import gTTS
import tempfile
import os

st.header("🗣️ Voice Translate (Text to Audio)")

# ----------------------------
# ✅ Language mapping
# ----------------------------
languages = {
    "Hindi": "hi",
    "Telugu": "te",
    "Tamil": "ta",
    "English": "en",
    "Others": "en"  # default to English
}

# ----------------------------
# ✅ UI: select language and enter text
# ----------------------------
target_choice = st.selectbox(
    "Select target language",
    list(languages.keys()),
    index=0
)
target_lang = languages[target_choice]

user_text = st.text_area("✏️ Type anything you want to translate and speak:")

# ----------------------------
# ✅ Translate and generate audio
# ----------------------------
if st.button("🎧 Translate & Speak"):
    if user_text.strip():
        try:
            # Translate typed text
            translated_text = GoogleTranslator(source='auto', target=target_lang).translate(user_text)
            st.success(f"🌐 **Translated Text:** {translated_text}")

            # Generate speech audio
            tts = gTTS(translated_text, lang=target_lang)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tts_audio:
                tts.save(tts_audio.name)
                tts_audio_path = tts_audio.name

            # Play the audio
            audio_bytes = open(tts_audio_path, "rb").read()
            st.audio(audio_bytes, format="audio/mp3")

            # Cleanup
            os.remove(tts_audio_path)

        except Exception as e:
            st.error(f"❌ Error: {e}")
    else:
        st.error("❌ Please type some text first.")
