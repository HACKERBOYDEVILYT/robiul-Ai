import streamlit as st
from openai import OpenAI
from datetime import datetime

st.set_page_config(
    page_title="Robiul AI",
    page_icon="🤖",
    layout="centered"
)

st.markdown("""
<style>
    .stApp { background: #0f0f13; }
    h1 {
        background: linear-gradient(90deg, #a29bfe, #00cec9, #6c5ce7);
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: shine 3s linear infinite;
        font-weight: 700 !important;
    }
    @keyframes shine {
        to { background-position: 200% center; }
    }
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_messages" not in st.session_state:
    st.session_state.total_messages = 0
if "start_time" not in st.session_state:
    st.session_state.start_time = datetime.now().strftime("%Y-%m-%d %H:%M")

with st.sidebar:
    st.markdown("### ⚙️ Settings")
    api_key = st.text_input("Groq API Key", type="password", placeholder="gsk_...")
    model = st.selectbox(
        "Model",
        [
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "llama-3.1-70b-versatile",
            "gemma2-9b-it",
            "mixtral-8x7b-32768",
            "llama3-70b-8192",
            "llama3-8b-8192"
        ],
        index=0
    )

    st.markdown("---")
    st.markdown("### 📊 ব্যবহারের হিসাব")
    st.metric("এই সেশনে মোট মেসেজ", st.session_state.total_messages)
    st.caption(f"সেশন শুরু: {st.session_state.start_time}")

    st.markdown("---")
    st.caption("ফ্রি API Key নাও → [console.groq.com](https://console.groq.com)")

    if st.button("🗑️ চ্যাট ক্লিয়ার করো"):
        st.session_state.messages = []
        st.rerun()

st.markdown("# 🤖 Robiul AI")
st.caption("Powered by Groq")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("কিছু লিখো..."):
    if not api_key:
        st.error("👈 বাম পাশে Groq API Key দাও")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.total_messages += 1
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Robiul ভাবছে..."):
            try:
                client = OpenAI(
                    api_key=api_key,
                    base_url="https://api.groq.com/openai/v1"
                )
                response = client.chat.completions.create(
                    model=model,
                    messages=st.session_state.messages,
                    temperature=0.7,
                )
                reply = response.choices[0].message.content
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error(f"সমস্যা হয়েছে:\n\n{e}")
