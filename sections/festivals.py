import streamlit as st
import json
import os

st.header("🎉 Festivals of Telangana & Andhra Pradesh")

# Load data from JSON
data_path = os.path.join(os.path.dirname(__file__), "..", "data", "festivals.json")
with open(data_path, "r", encoding="utf-8") as f:
    data = json.load(f)

# Select state
state = st.selectbox("Select State", list(data.keys()))

# Select district
district = st.selectbox("Select District", list(data[state].keys()))

# Show festivals
st.subheader(f"Festivals in {district}, {state}:")
for fest in data[state][district]:
    st.markdown(f"- 🎊 {fest}")
