import streamlit as st

# Set page config
st.set_page_config(page_title="BhashaSanskriti", layout="wide")

# --- Sidebar ---
st.sidebar.title("Menu")
menu = st.sidebar.radio(
    "Go to",
    ["Home", "Assist", "Explore", "Learn", "Upload", "Voice Translate"]
)

# --- Top Right Login/Signup ---
col1, col2, col3 = st.columns([6, 1, 1])
with col3:
    login_button = st.button("🔐 Login / Signup")

# --- Main Area ---
st.title("📜 About BhashaSanskriti")

if menu == "Home":
    st.subheader("Welcome to Home!")
    st.write("This is the open page you wanted.")
    # simulate stepwise reveal
    if st.button("Show Assist"):
        st.session_state.show_assist = True
    if st.session_state.get("show_assist", False):
        st.write("➡️ Assist Section Content")
        if st.button("Show Explore"):
            st.session_state.show_explore = True
    if st.session_state.get("show_explore", False):
        st.write("➡️ Explore Section Content")
        if st.button("Show Learn"):
            st.session_state.show_learn = True
    if st.session_state.get("show_learn", False):
        st.write("➡️ Learn Section Content")
        if st.button("Show Upload"):
            st.session_state.show_upload = True
    if st.session_state.get("show_upload", False):
        st.write("➡️ Upload Section Content")
        if st.button("Show Voice Translate"):
            st.session_state.show_voice = True
    if st.session_state.get("show_voice", False):
        st.write("➡️ Voice Translate Section Content")

elif menu == "Assist":
    st.header("🎙️ Assist Page")
    st.write("Assist features here…")

elif menu == "Explore":
    st.header("🌐 Explore Page")
    st.write("Explore features here…")

elif menu == "Learn":
    st.header("📖 Learn Page")
    st.write("Learn features here…")

elif menu == "Upload":
    st.header("📤 Upload Page")
    st.write("Upload features here…")

elif menu == "Voice Translate":
    st.header("🗣️ Voice Translate Page")
    st.write("Voice Translate features here…")

# --- Bottom Center Contact Button ---
st.markdown("<br><br><center>", unsafe_allow_html=True)
if st.button("📩 Contact"):
    st.info("Contact us at: support@bhashasanskriti.com")
