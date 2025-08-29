import streamlit as st
import requests

# Setup
st.set_page_config(page_title="Learn | BhashaSanskriti", layout="wide")
st.markdown("## 🎓 Learn & Interact with Indian Culture")
st.markdown("Explore traditions, answer quizzes, and even let our AI spin a cultural tale!")

# === 1. Culture AI Chat ===
st.markdown("### 🤖 Ask the Culture AI")

user_query = st.text_input("Ask something like *What is Ugadi?* or *Tell me about Manipuri dance*")

if user_query:
    with st.spinner("Thinking..."):
        # Send to Hugging Face model (e.g., Mistral-7B-Instruct)
        api_url = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.1"
        headers = {"Authorization": "Bearer YOUR_HUGGINGFACE_API_KEY"}
        payload = {"inputs": user_query}

        response = requests.post(api_url, headers=headers, json=payload)
        if response.status_code == 200:
            output = response.json()
            st.success(output[0]['generated_text'])
        else:
            st.error("AI failed to respond. Check API key or try again later.")

# === 2. Cultural Fun Fact ===
st.markdown("---")
st.markdown("### 🌟 Fun Fact of the Day")
facts = [
    "India is home to over 19,500 spoken languages and dialects.",
    "Warli paintings from Maharashtra date back to 2500 BCE.",
    "The tradition of yoga began over 5,000 years ago in India.",
    "Pongal is a Tamil harvest festival thanking the Sun God.",
    "Bihu is celebrated in Assam with traditional dance and music."
]
import random
if st.button("🔄 Generate Fun Fact"):
    st.info(random.choice(facts))

# === 3. Cultural Quiz ===
st.markdown("---")
st.markdown("### 🧠 Take a Quick Culture Quiz")

questions = [
    {
        "q": "Which Indian classical dance form originates from Kerala?",
        "options": ["Kathak", "Odissi", "Bharatanatyam", "Mohiniyattam"],
        "answer": "Mohiniyattam"
    },
    {
        "q": "Which state celebrates Baisakhi as a harvest festival?",
        "options": ["Punjab", "Goa", "Maharashtra", "Odisha"],
        "answer": "Punjab"
    },
    {
        "q": "What is the traditional attire of a Manipuri dancer?",
        "options": ["Saree", "Patiala Suit", "Kumil", "Lehenga"],
        "answer": "Kumil"
    },
]

for q in questions:
    st.markdown(f"**❓ {q['q']}**")
    user_ans = st.radio("Choose one:", q['options'], key=q['q'])
    if st.button(f"Check Answer: {q['q']}", key="btn_" + q['q']):
        if user_ans == q['answer']:
            st.success("✅ Correct!")
        else:
            st.error(f"❌ Oops! The correct answer is **{q['answer']}**.")

# === 4. AI Story Generator ===
st.markdown("---")
st.markdown("### 🧵 Let AI Tell You a Cultural Story")

themes = ["Folk Tale", "Festival Memory", "Traditional Game", "Tribal Legend"]
selected_theme = st.selectbox("Pick a story theme", themes)
story_prompt = st.text_input("Add your own twist (optional)", placeholder="e.g., about a girl who celebrates Holi in Himachal")

if st.button("🪄 Generate Story"):
    full_prompt = f"Write a short Indian cultural story in the theme of {selected_theme}. {story_prompt}"
    with st.spinner("Composing story..."):
        payload = {"inputs": full_prompt}
        response = requests.post(api_url, headers=headers, json=payload)
        if response.status_code == 200:
            story = response.json()[0]["generated_text"]
            st.markdown("#### 📖 AI Story")
            st.write(story)
        else:
            st.error("Failed to generate story. Try again later.")
