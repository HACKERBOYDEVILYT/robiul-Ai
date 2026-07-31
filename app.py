import streamlit as st
from openai import OpenAI
from datetime import datetime
import urllib.parse
import io

st.set_page_config(
    page_title="Robiul AI",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ==================== CSS ====================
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
    }
    .admin-sub { font-size: 0.8rem; color: #6b7280; margin-bottom: 1rem; }
    .metric-box {
        background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 100%);
        border: 1px solid #312e81;
        border-radius: 12px;
        padding: 14px;
        text-align: center;
        margin-bottom: 12px;
    }
    .metric-value { font-size: 1.8rem; font-weight: 700; color: #22d3ee; }
    .metric-label { font-size: 0.75rem; color: #94a3b8; }
    .status-on {
        display: inline-block;
        background: rgba(34, 197, 94, 0.15);
        color: #4ade80;
        font-size: 0.75rem;
        padding: 4px 10px;
        border-radius: 20px;
        border: 1px solid rgba(34, 197, 94, 0.3);
        margin-bottom: 10px;
    }
    .status-off {
        display: inline-block;
        background: rgba(239, 68, 68, 0.15);
        color: #f87171;
        font-size: 0.75rem;
        padding: 4px 10px;
        border-radius: 20px;
        border: 1px solid rgba(239, 68, 68, 0.3);
        margin-bottom: 10px;
    }
    .stButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    div[data-testid="stChatMessage"] {
        background: #16161f;
        border-radius: 14px;
        border: 1px solid #1f1f2e;
    }
</style>
""", unsafe_allow_html=True)

# ==================== Config ====================
ADMIN_PASSWORD = "robiul123"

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

def get_client():
    return OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")

def transcribe_audio(audio_file):
    """Groq Whisper দিয়ে অডিও থেকে টেক্সট"""
    client = get_client()
    transcription = client.audio.transcriptions.create(
        model="whisper-large-v3",
        file=audio_file,
        language="bn"  # বাংলা প্রায়োরিটি, ইংরেজিও চলবে
    )
    return transcription.text

def chat_reply(user_text):
    """AI থেকে উত্তর নেওয়া"""
    client = get_client()
    messages = st.session_state.messages + [{"role": "user", "content": user_text}]
    response = client.chat.completions.create(
        model=st.session_state.model,
        messages=messages,
        temperature=0.7,
    )
    return response.choices[0].message.content

# ==================== Sidebar ====================
with st.sidebar:
    st.markdown('<div class="admin-title">⚡ Robiul Admin</div>', unsafe_allow_html=True)
    st.markdown('<div class="admin-sub">Control Panel</div>', unsafe_allow_html=True)

    if not st.session_state.admin_logged_in:
        st.markdown('<div class="status-off">● Locked</div>', unsafe_allow_html=True)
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

        st.markdown("---")
        st.markdown("#### 🧠 AI Settings")

        if api_key:
            st.success("Groq API connected ✓")
        else:
            st.error("API Key missing in Secrets")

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
        st.session_state.model = st.selectbox("Chat Model", models, index=idx)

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

# ==================== Main ====================
st.markdown("# 🤖 Robiul AI")
st.caption("Chat • Voice • Image • File")

mode = st.radio("Mode", ["Chat", "Image Generator"], horizontal=True, label_visibility="collapsed")

if mode == "Chat":
    # ----- Chat History -----
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg.get("type") == "image":
                st.image(msg["content"], use_container_width=True)
            else:
                st.markdown(msg["content"])

    # ----- Extra Inputs: File + Mic -----
    with st.expander("📎 File / 🎤 Voice", expanded=False):
        col_a, col_b = st.columns(2)

        with col_a:
            uploaded_file = st.file_uploader(
                "Gallery / File",
                type=["png", "jpg", "jpeg", "webp", "gif", "pdf", "txt"],
                label_visibility="collapsed"
            )
            if uploaded_file:
                if uploaded_file.type.startswith("image/"):
                    st.image(uploaded_file, caption="Selected image", use_container_width=True)
                    if st.button("Send Image", use_container_width=True):
                        # ছবি চ্যাটে দেখাও
                        st.session_state.messages.append({
                            "role": "user",
                            "content": uploaded_file,
                            "type": "image"
                        })
                        st.session_state.total_messages += 1
                        # AI কে বলো ছবি এসেছে
                        reply = chat_reply("User sent an image. Please respond politely and ask what they want to know about it.")
                        st.session_state.messages.append({"role": "assistant", "content": reply})
                        st.rerun()
                else:
                    st.info(f"File ready: {uploaded_file.name}")
                    if st.button("Send File", use_container_width=True):
                        st.session_state.messages.append({
                            "role": "user",
                            "content": f"📄 Sent a file: **{uploaded_file.name}**"
                        })
                        st.session_state.total_messages += 1
                        reply = chat_reply(f"User sent a file named {uploaded_file.name}. Acknowledge it.")
                        st.session_state.messages.append({"role": "assistant", "content": reply})
                        st.rerun()

        with col_b:
            st.markdown("**🎤 Voice Message**")
            audio_data = st.audio_input("Record your voice")
            if audio_data is not None:
                st.audio(audio_data)
                if st.button("Send Voice", use_container_width=True, type="primary"):
                    if not api_key:
                        st.error("API Key missing")
                    else:
                        with st.spinner("Listening & converting..."):
                            try:
                                # Whisper transcription
                                text = transcribe_audio(audio_data)
                                st.success(f"You said: {text}")

                                st.session_state.messages.append({"role": "user", "content": f"🎤 {text}"})
                                st.session_state.total_messages += 1

                                reply = chat_reply(text)
                                st.session_state.messages.append({"role": "assistant", "content": reply})
                                st.rerun()
                            except Exception as e:
                                st.error(f"Voice error: {e}")

    # ----- Normal Text Chat -----
    if prompt := st.chat_input("Type message or use Voice/File above..."):
        if not api_key:
            st.error("⚠️ API Key missing in Secrets")
            st.stop()

        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.total_messages += 1

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    reply = chat_reply(prompt)
                    st.markdown(reply)
                    st.session_state.messages.append({"role": "assistant", "content": reply})
                except Exception as e:
                    st.error(f"Error: {e}")

else:
    # ========== IMAGE GENERATOR ==========
    st.markdown("### 🎨 Image Generator")
    st.caption("Flux model • Enhanced faces")

    prompt = st.text_area(
        "Describe the image",
        placeholder="A beautiful woman with detailed face, soft lighting, 8k, ultra realistic",
        height=100
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        width = st.selectbox("Width", [1024, 1280, 1536], index=0)
    with col2:
        height = st.selectbox("Height", [1024, 1280, 1536], index=0)
    with col3:
        enhance = st.checkbox("Enhance Face", value=True)

    if st.button("🚀 Generate Image", use_container_width=True, type="primary"):
        if not prompt.strip():
            st.warning("Write a description first")
        else:
            with st.spinner("Generating... (10-20 sec)"):
                final_prompt = prompt
                if enhance:
                    final_prompt += ", highly detailed face, perfect eyes, sharp focus, 8k, ultra realistic"
                encoded = urllib.parse.quote(final_prompt)
                image_url = f"https://image.pollinations.ai/prompt/{encoded}?width={width}&height={height}&model=flux&nologo=true&enhance=true"
                try:
                    st.image(image_url, use_container_width=True)
                    st.success("Done!")
                    st.markdown(f"[Download]({image_url})")
                except Exception as e:
                    st.error(f"Failed: {e}")
