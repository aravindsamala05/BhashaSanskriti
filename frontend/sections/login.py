import streamlit as st

st.header("🔐 Login / Signup")

# Create tabs for Login and Signup
tab1, tab2 = st.tabs(["Login", "Signup"])

# ---------------------------
# ✅ LOGIN TAB
# ---------------------------
with tab1:
    st.subheader("Login to your account")
    login_username = st.text_input("Username", key="login_username")
    login_password = st.text_input("Password", type="password", key="login_password")

    if st.button("Login"):
        # 👉 Add your auth logic here
        if login_username.strip() != "" and login_password.strip() != "":
            st.success(f"✅ Welcome back, {login_username}!")
        else:
            st.error("❌ Please enter both username and password.")

# ---------------------------
# ✅ SIGNUP TAB
# ---------------------------
with tab2:
    st.subheader("Create a new account")
    signup_name = st.text_input("Full Name", key="signup_name")
    signup_email = st.text_input("Email", key="signup_email")
    signup_username = st.text_input("Choose a Username", key="signup_username")
    signup_password = st.text_input("Choose a Password", type="password", key="signup_password")

    if st.button("Sign Up"):
        # 👉 Add signup logic here
        if signup_name and signup_email and signup_username and signup_password:
            st.success(f"✅ Account created successfully for {signup_username}!")
        else:
            st.error("❌ Please fill in all details.")
