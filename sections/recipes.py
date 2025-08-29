import streamlit as st
import json
import os

st.header("🍲 Recipes of Telangana & Andhra Pradesh")

# Load data from JSON
data_path = os.path.join(os.path.dirname(__file__), "..", "data", "recipes.json")
with open(data_path, "r", encoding="utf-8") as f:
    recipes = json.load(f)

# Select state
state = st.selectbox("Select State", list(recipes.keys()))

# Select district
district = st.selectbox("Select District", list(recipes[state].keys()))

# Show recipes
st.subheader(f"Recipes in {district}, {state}:")
for item in recipes[state][district]:
    st.markdown(f"- 🍛 {item}")
