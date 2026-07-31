import streamlit as st
from openai import OpenAI
from datetime import datetime

st.set_page_config(
    page_title="Robiul AI",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ==================== কাস্টম CSS ====================
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(180deg, #0b0b10 0%, #12121a 100%);
    }
    h1 {
        background: linear-gradient(90deg, #a78bfa, #22d3ee, #818cf8);
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: shine 4s linear infinite;
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }
    @keyframes shine {
        to { background-position: 200% center; }
    }
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #13131a 0%, #0e0e14 100%);
        border-right: 1px solid #1f1f2e;
    }
    .admin-title {
        font-size: 1.35rem;
        font-weight: 700;
        background: linear-gradient(90deg, #a78bfa, #22d3ee);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.3rem;
    }
    .admin-sub {
        font-size: 0.8rem;
        color: #6b7280;
        margin-bottom: 1.2rem;
    }
    .metric-box {
        background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 100%);
        border: 1px solid #312e81;
        border-radius: 12px;
        padding: 14px;
        text-align: center;
        margin-bottom: 12px;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #22d3ee;
    }
    .metric-label {
        font-size: 0.75rem;
        color: #94a3b8;
        margin-top: 2px;
    }
    .status-on {
        display: inline-block;
        background: rgba(34, 197, 94, 0.15);
        color: #4ade80;
        font-size: 0.75rem;
        padding: 4px 10px;
        border-radius: 20px;
        border: 1px solid rgba(34, 197, 94, 0.3);
        margin-bottom: 12px;
    }
    .status-off {
        display: inline-block;
        background: rgba(239, 68, 68, 0.15);
        color: #f87171;
        font-size: 0.75rem;
        padding: 4px 10px;
        border-radius: 20px;
        border: 1px solid rgba(239, 68, 68, 0.3);
        margin-bottom: 12px;
    }
    .stTextInput > div > div > input {
        background: #12121a !important;
        border: 1px solid #2a2a3a !important;
        border-radius: 10px !important;
        color: #e2e8f0 !important;
    }
    .stButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        border: none !important;
    }
    div[data-testid="stChatMessage"] {
        background: #16161f;
        border-radius: 14px;
        border: 1px solid #1f1f2e;
    }
</style>
""", unsafe_allow_html=True)

# ==================== কনফিগ ====================
ADMIN_PASSWORD = "robiul123"

# API Key Streamlit Secrets থেকে নেবে (সব ইউজারের জন্য এক)
def get_api_key():
    try:
        return st.secrets["GROQ_API_KEY"]
    except:
        return None

if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_messages" not in st.session_state:
    st.session_state.total_messages = 0
if "start_time" not in st.session_state:
    st.session_state.start_time = datetime.now().strftime("%Y-%m-%d %H:%M")
if "model" not in st.session_state:
    st.session_state.model = "llama-3.3-70b-versatile"
if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

api_key = get_api_key()

# ==================== সাইডবার ====================
with st.sidebar:
    st.markdown('<div class="admin-title">⚡ Robiul Admin</div>', unsafe_allow_html=True)
    st.markdown('<div class="admin-sub">Control Panel</div>', unsafe_allow_html=True)

    if not st.session_state.admin_logged_in:
        st.markdown('<div class="status-off">● Locked</div>', unsafe_allow_html=True)
        st.markdown("#### 🔑 Login")
        password = st.text_input("Password", type="password", placeholder="Admin password", label_visibility="collapsed")
        if st.button("Unlock Panel", use_container_width=True):
            if password == ADMIN_PASSWORD:
                st.session_state.admin_logged_in = True
                st.rerun()
            else:
                st.error("Wrong password")
    else:
        st.markdown('<div class="status-on">● Online</div>', unsafe_allow_html=True)

        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-value">{st.session_state.total_messages}</div>
            <div class="metric-label">Messages this session</div>
        </div>
        """, unsafe_allow_html=True)
        st.caption(f"Started: {st.session_state.start_time}")

        st.markdown("---")
        st.markdown("#### 🧠 AI Settings")

        # API Key স্ট্যাটাস
        if api_key:
            st.success("API Key connected ✓")
        else:
            st.error("API Key missing! Secrets-এ সেট করো")

        models = [
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "llama-3.1-70b-versatile",
            "gemma2-9b-it",
            "mixtral-8x7b-32768",
            "llama3-70b-8192",
            "llama3-8b-8192"
        ]
        try:
            idx = models.index(st.session_state.model)
        except:
            idx = 0
        st.session_state.model = st.selectbox("Model", models, index=idx)

        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑️ Clear", use_container_width=True):
                st.session_state.messages = []
                st.session_state.total_messages = 0
                st.rerun()
        with col2:
            if st.button("🔒 Logout", use_container_width=True):
                st.session_state.admin_logged_in = False
                st.rerun()

        st.markdown("---")
        st.caption("Key সেট করতে: Manage app → Settings → Secrets")

# ==================== মেইন চ্যাট ====================
st.markdown("# 🤖 Robiul AI")
st.caption("Powered by Groq • Fast & Free")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Type your message..."):
    if not api_key:
        st.error("⚠️ API Key সেট করা নেই। Admin → Streamlit Secrets-এ GROQ_API_KEY যোগ করো।")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.total_messages += 1

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                client = OpenAI(
                    api_key=api_key,
                    base_url="https://api.groq.com/openai/v1"
                )
                response = client.chat.completions.create(
                    model=st.session_state.model,
                    messages=st.session_state.messages,
                    temperature=0.7,
                )
                reply = response.choices[0].message.content
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error(f"Error:\n\n{e}")
