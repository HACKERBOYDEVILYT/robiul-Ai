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

DEFAULT_API_KEY = "sk-RgX4cJYVY19xrznd5foXVstzRhlKc8V4NyE2kD6rjNtJKwK3"

if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_messages" not in st.session_state:
    st.session_state.total_messages = 0
if "start_time" not in st.session_state:
    st.session_state.start_time = datetime.now().strftime("%Y-%m-%d %H:%M")

with st.sidebar:
    st.markdown("### ⚙️ Settings")
    api_key = st.text_input("AgentRouter API Key", value=DEFAULT_API_KEY, type="password")
    model = st.selectbox(
        "Model",
        ["gpt-5", "gpt-5.5", "gpt-5.6", "chatgpt-5.6", "claude-opus-4-6", "deepseek-v3", "glm-5.2", "gpt-4o", "gpt-4o-mini"],
        index=0
    )

    st.markdown("---")
    st.markdown("### 📊 ব্যবহারের হিসাব")
    st.metric("এই সেশনে মোট মেসেজ", st.session_state.total_messages)
    st.caption(f"সেশন শুরু: {st.session_state.start_time}")

    if st.button("🗑️ চ্যাট ক্লিয়ার করো"):
        st.session_state.messages = []
        st.rerun()

st.markdown("# 🤖 Robiul AI")
st.caption("Powered by AgentRouter")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("কিছু লিখো..."):
    if not api_key:
        st.error("API Key দাও")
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
                    base_url="https://agentrouter.org/v1"
                )
                response = client.chat.completions.create(
                    model=model,
                    messages=st.session_state.messages,
                    temperature=0.7,
                )

                # নিরাপদভাবে রেসপন্স নেওয়া
                if hasattr(response, "choices") and len(response.choices) > 0:
                    reply = response.choices[0].message.content
                else:
                    reply = f"অস্বাভাবিক রেসপন্স এসেছে:\n\n{response}"

                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})

            except Exception as e:
                error_msg = str(e)
                st.error(f"সমস্যা হয়েছে:\n\n{error_msg}")
                # ডিবাগের জন্য পুরো এরর দেখানো
                st.code(error_msg)
