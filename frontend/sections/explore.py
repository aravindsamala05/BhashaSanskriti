import streamlit as st
import json
import os

st.header("🔎 Explore Cultural Data")

# Tabs for Festivals and Recipes
tab1, tab2 = st.tabs(["🎉 Festivals", "🍲 Recipes"])

# ================= FESTIVALS TAB =================
with tab1:
    st.subheader("Festivals of Telangana & Andhra Pradesh")

    # ✅ Data folder is inside frontend/data
    fest_path = os.path.join(os.path.dirname(__file__), "..", "data", "festivals.json")
    fest_path = os.path.abspath(fest_path)  # get absolute path

    try:
        with open(fest_path, "r", encoding="utf-8") as f:
            fest_data = json.load(f)

        state = st.selectbox("Select State", list(fest_data.keys()), key="fest_state")
        district = st.selectbox("Select District", list(fest_data[state].keys()), key="fest_district")

        st.markdown(f"### 🎊 Festivals in {district}, {state}")
        for fest in fest_data[state][district]:
            st.markdown(f"- {fest}")

    except Exception as e:
        st.error(f"❌ Could not load festival data: {e}")

# ================= RECIPES TAB =================
with tab2:
    st.subheader("Recipes of Telangana & Andhra Pradesh")

    rec_path = os.path.join(os.path.dirname(__file__), "..", "data", "recipes.json")
    rec_path = os.path.abspath(rec_path)  # get absolute path

    try:
        with open(rec_path, "r", encoding="utf-8") as f:
            rec_data = json.load(f)

        r_state = st.selectbox("Select State", list(rec_data.keys()), key="rec_state")
        r_district = st.selectbox("Select District", list(rec_data[r_state].keys()), key="rec_district")

        st.markdown(f"### 🍛 Recipes in {r_district}, {r_state}")
        for item in rec_data[r_state][r_district]:
            st.markdown(f"- {item}")

    except Exception as e:
        st.error(f"❌ Could not load recipe data: {e}")
