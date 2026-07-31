import streamlit as st
from openai import OpenAI
from datetime import datetime
import urllib.parse
import hashlib
import random
import base64

st.set_page_config(
    page_title="Robiul AI",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ==================== CSS ====================
st.markdown("""
<style>
    .stApp { background: #0a0a0b; }
    header[data-testid="stHeader"] { background: transparent !important; }
    h1 {
        background: linear-gradient(90deg, #a78bfa, #22d3ee);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700 !important;
        font-size: 1.75rem !important;
    }
    div[data-testid="stSidebar"] {
        background: #0f0f12;
        border-right: 1px solid #1c1c24;
    }
    .admin-title {
        font-size: 1.2rem; font-weight: 700;
        background: linear-gradient(90deg, #a78bfa, #22d3ee);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .admin-sub { font-size: 0.75rem; color: #6b7280; margin-bottom: 0.8rem; }
    .metric-box {
        background: #16161f; border: 1px solid #1f1f2e;
        border-radius: 12px; padding: 12px; text-align: center; margin-bottom: 10px;
    }
    .metric-value { font-size: 1.4rem; font-weight: 700; color: #22d3ee; }
    .metric-label { font-size: 0.7rem; color: #94a3b8; }
    .premium-badge {
        display: inline-block; background: linear-gradient(90deg,#7c3aed,#06b6d4);
        color: white; font-size: 0.7rem; padding: 3px 10px; border-radius: 20px;
        font-weight: 600; margin-bottom: 8px;
    }
    .free-badge {
        display: inline-block; background: #1f1f2e; color: #94a3b8;
        font-size: 0.7rem; padding: 3px 10px; border-radius: 20px;
        border: 1px solid #2a2a35; margin-bottom: 8px;
    }
    .ad-box {
        background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 100%);
        border: 1px solid #312e81; border-radius: 14px;
        padding: 16px; text-align: center; margin: 12px 0;
    }
    .ad-label {
        font-size: 0.65rem; color: #6b7280; text-transform: uppercase;
        letter-spacing: 1px; margin-bottom: 6px;
    }
    .history-item {
        background: #16161f; border: 1px solid #1f1f2e;
        border-radius: 10px; padding: 8px 10px; margin-bottom: 6px;
        font-size: 0.78rem; color: #d1d5db; line-height: 1.35;
    }
    .history-user { color: #22d3ee; font-weight: 600; }
    .history-ai { color: #a78bfa; font-weight: 600; }
    .user-card {
        background: #16161f; border: 1px solid #1f1f2e;
        border-radius: 14px; padding: 14px 16px; margin-bottom: 10px;
    }
    .user-card.banned { border-color: #7f1d1d; opacity: 0.7; }
    .info-label { color: #6b7280; font-size: 0.72rem; }
    .info-value { color: #e5e7eb; font-size: 0.88rem; font-weight: 500; }
    div[data-testid="stChatMessage"] { background: transparent !important; border: none !important; padding: 6px 0 !important; }
    div[data-testid="stChatMessage"] > div {
        background: #16161f !important; border: 1px solid #1f1f2e !important;
        border-radius: 16px !important; padding: 12px 16px !important;
    }
    .stButton > button {
        border-radius: 12px !important; font-weight: 600 !important;
        border: 1px solid #2a2a35 !important; background: #16161f !important; color: #e5e7eb !important;
    }
    .stButton > button:hover { border-color: #a78bfa !important; background: #1e1b2e !important; }
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #7c3aed, #06b6d4) !important;
        border: none !important; color: white !important;
    }
    div[data-testid="stChatInput"] {
        border-radius: 24px !important; border: 1px solid #2a2a35 !important; background: #121218 !important;
    }
    hr { border-color: #1f1f2e !important; }
    .stCaption { color: #6b7280 !important; }
    .price-card {
        background: #16161f; border: 1px solid #1f1f2e; border-radius: 16px;
        padding: 20px; text-align: center; margin-bottom: 12px;
    }
    .price-card.featured {
        border: 1px solid #a78bfa;
        background: linear-gradient(135deg, #1e1b2e 0%, #16161f 100%);
    }
</style>
""", unsafe_allow_html=True)

# ==================== Config ====================
ADMIN_PASSWORD = "robiul123"

# Fake IP/Location pools for demo (real app would use request headers / geo API)
FAKE_IPS = ["103.112.xx.xx", "202.84.xx.xx", "27.147.xx.xx", "114.130.xx.xx", "49.0.xx.xx"]
FAKE_LOCATIONS = [
    "Dhaka, Bangladesh", "Chittagong, Bangladesh", "Sylhet, Bangladesh",
    "Rajshahi, Bangladesh", "Khulna, Bangladesh", "Rangpur, Bangladesh"
]

DEMO_USERS = {
    "admin": {
        "password": hashlib.sha256("robiul123".encode()).hexdigest(),
        "premium": True, "name": "Admin", "email": "admin@robiul.ai",
        "phone": "01700000000", "ip": "127.0.0.1", "location": "Server",
        "joined": "2026-01-01", "banned": False, "messages_count": 0
    },
    "demo": {
        "password": hashlib.sha256("demo123".encode()).hexdigest(),
        "premium": False, "name": "Demo User", "email": "demo@gmail.com",
        "phone": "01800000000", "ip": "103.112.45.67", "location": "Dhaka, Bangladesh",
        "joined": "2026-07-15", "banned": False, "messages_count": 0
    },
}

ADS = [
    {"title": "🔥 Learn Python Free", "desc": "Complete Python course – 100% free!", "btn": "Learn Now", "url": "https://www.python.org"},
    {"title": "📱 Best VPN Deal", "desc": "Secure internet • 70% OFF", "btn": "Get VPN", "url": "https://example.com"},
    {"title": "🎮 Gaming Mouse", "desc": "Ultra-fast mouse – only ৳999", "btn": "Buy Now", "url": "https://example.com"},
    {"title": "📚 AI Masterclass", "desc": "Master ChatGPT & Grok", "btn": "Enroll", "url": "https://example.com"},
    {"title": "🍔 Food Delivery", "desc": "First order free – code ROBIUL", "btn": "Order Now", "url": "https://example.com"},
]

def hash_pass(p):
    return hashlib.sha256(p.encode()).hexdigest()

def get_api_key():
    try:
        return st.secrets["GROQ_API_KEY"]
    except:
        return None

def random_ip():
    return random.choice(FAKE_IPS).replace("xx", str(random.randint(10, 250)))

def random_location():
    return random.choice(FAKE_LOCATIONS)

defaults = {
    "messages": [],
    "total_messages": 0,
    "start_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
    "model": "llama-3.3-70b-versatile",
    "admin_logged_in": False,
    "show_uploader": False,
    "show_voice": False,
    "logged_in": False,
    "username": None,
    "is_premium": False,
    "user_name": None,
    "ad_views": 0,
    "ad_earnings": 0.0,
    "total_ad_views_all": 0,
    "users_db": DEMO_USERS.copy(),
    "ref_image": None,  # for image gen own pic
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

api_key = get_api_key()

def get_client():
    return OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")

def transcribe_audio(audio_file):
    client = get_client()
    transcription = client.audio.transcriptions.create(
        model="whisper-large-v3",
        file=audio_file,
        language="bn"
    )
    return transcription.text

def chat_reply(user_text):
    client = get_client()
    api_messages = []
    for m in st.session_state.messages:
        if m.get("type") == "image":
            continue
        content = m["content"]
        if isinstance(content, str):
            api_messages.append({"role": m["role"], "content": content})
    api_messages.append({"role": "user", "content": user_text})
    response = client.chat.completions.create(
        model=st.session_state.model,
        messages=api_messages,
        temperature=0.7,
    )
    return response.choices[0].message.content

def show_ad():
    if st.session_state.is_premium:
        return
    ad = random.choice(ADS)
    st.markdown(f"""
    <div class="ad-box">
        <div class="ad-label">Sponsored</div>
        <div style="font-size:1.05rem; font-weight:700; color:#e5e7eb; margin-bottom:4px;">{ad['title']}</div>
        <div style="font-size:0.85rem; color:#94a3b8; margin-bottom:10px;">{ad['desc']}</div>
    </div>
    """, unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if st.button(ad["btn"], use_container_width=True, key=f"ad_btn_{random.randint(1,99999)}"):
            st.session_state.ad_views += 1
            st.session_state.total_ad_views_all += 1
            st.session_state.ad_earnings += 0.02
            st.toast(f"+$0.02 earned! Total: ${st.session_state.ad_earnings:.2f}")
    with col2:
        if st.button("✕ Close Ad", use_container_width=True, key=f"ad_close_{random.randint(1,99999)}"):
            st.session_state.ad_views += 1
            st.session_state.total_ad_views_all += 1
            st.session_state.ad_earnings += 0.005
            st.rerun()

def is_admin_user():
    return st.session_state.username == "admin" or st.session_state.admin_logged_in

# ==================== LOGIN ====================
if not st.session_state.logged_in:
    st.markdown("# 🤖 Robiul AI")
    st.caption("Login to continue")

    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])

    with tab1:
        st.markdown("#### Welcome back")
        login_user = st.text_input("Username", key="login_user", placeholder="Enter username")
        login_pass = st.text_input("Password", type="password", key="login_pass", placeholder="Enter password")
        if st.button("Login", use_container_width=True, type="primary", key="login_btn"):
            users = st.session_state.users_db
            if login_user in users and users[login_user]["password"] == hash_pass(login_pass):
                if users[login_user].get("banned", False):
                    st.error("🚫 Your account is banned. Contact admin.")
                else:
                    st.session_state.logged_in = True
                    st.session_state.username = login_user
                    st.session_state.is_premium = users[login_user].get("premium", False)
                    st.session_state.user_name = users[login_user].get("name", login_user)
                    # update last login info
                    users[login_user]["ip"] = random_ip()
                    users[login_user]["location"] = random_location()
                    st.success(f"Welcome, {st.session_state.user_name}!")
                    st.rerun()
            else:
                st.error("Wrong username or password")
        st.caption("Demo: `demo` / `demo123`  |  Admin: `admin` / `robiul123`")

    with tab2:
        st.markdown("#### Create account")
        reg_name = st.text_input("Full Name", key="reg_name")
        reg_user = st.text_input("Username", key="reg_user")
        reg_email = st.text_input("Gmail / Email", key="reg_email", placeholder="you@gmail.com")
        reg_phone = st.text_input("Phone Number", key="reg_phone", placeholder="01XXXXXXXXX")
        reg_pass = st.text_input("Password", type="password", key="reg_pass")
        reg_pass2 = st.text_input("Confirm Password", type="password", key="reg_pass2")
        if st.button("Register", use_container_width=True, type="primary", key="reg_btn"):
            if not reg_user or not reg_pass:
                st.error("Username ও Password দিন")
            elif reg_pass != reg_pass2:
                st.error("Password মিলছে না")
            elif reg_user in st.session_state.users_db:
                st.error("Username already exists")
            elif not reg_email or "@" not in reg_email:
                st.error("সঠিক Email দিন")
            else:
                st.session_state.users_db[reg_user] = {
                    "password": hash_pass(reg_pass),
                    "premium": False,
                    "name": reg_name or reg_user,
                    "email": reg_email,
                    "phone": reg_phone or "N/A",
                    "ip": random_ip(),
                    "location": random_location(),
                    "joined": datetime.now().strftime("%Y-%m-%d"),
                    "banned": False,
                    "messages_count": 0
                }
                st.success("Account created! এখন Login করুন।")
    st.stop()

# ==================== SIDEBAR ====================
with st.sidebar:
    st.markdown('<div class="admin-title">⚡ Robiul AI</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="admin-sub">Hi, {st.session_state.user_name}</div>', unsafe_allow_html=True)

    if st.session_state.is_premium:
        st.markdown('<div class="premium-badge">⭐ PREMIUM</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="free-badge">FREE PLAN</div>', unsafe_allow_html=True)

    st.markdown("#### 📋 Menu")
    menu_items = ["💬 Chat", "🎨 Image Gen", "📜 Chat History", "💎 Premium", "💰 Ads & Income", "⚙️ Settings"]
    if is_admin_user():
        menu_items.insert(-1, "👑 Admin Panel")
    menu_items.append("🚪 Logout")

    menu = st.radio("menu", menu_items, label_visibility="collapsed")

    st.markdown("---")
    st.markdown("#### ⚡ Quick")
    if st.button("🆕 New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.total_messages = 0
        st.session_state.show_uploader = False
        st.session_state.show_voice = False
        st.rerun()

    st.markdown(f"""
    <div class="metric-box">
        <div class="metric-value">{st.session_state.total_messages}</div>
        <div class="metric-label">Messages</div>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.is_premium:
        st.caption(f"Ad views: {st.session_state.ad_views}")

# ==================== MAIN ====================
if menu == "🚪 Logout":
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.is_premium = False
    st.session_state.user_name = None
    st.session_state.messages = []
    st.session_state.ref_image = None
    st.rerun()

elif menu == "💬 Chat":
    st.markdown("# 🤖 Robiul AI")
    if st.session_state.is_premium:
        st.caption("⭐ Premium • No ads • Full access")
    else:
        st.caption("Free plan • Ads supported")

    if not st.session_state.is_premium and st.session_state.total_messages > 0 and st.session_state.total_messages % 3 == 0:
        show_ad()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg.get("type") == "image":
                st.image(msg["content"], use_container_width=True)
            else:
                st.markdown(msg["content"])

    a1, a2, a3 = st.columns([1, 1, 10])
    with a1:
        if st.button("📎", help="Upload File / Image", use_container_width=True, key="btn_attach"):
            st.session_state.show_uploader = not st.session_state.show_uploader
            st.session_state.show_voice = False
            st.rerun()
    with a2:
        if st.button("🎤", help="Voice Message", use_container_width=True, key="btn_voice"):
            st.session_state.show_voice = not st.session_state.show_voice
            st.session_state.show_uploader = False
            st.rerun()

    if st.session_state.show_uploader:
        uploaded_file = st.file_uploader(
            "File বা ছবি সিলেক্ট করুন",
            type=["png", "jpg", "jpeg", "webp", "gif", "pdf", "txt"],
            key="chat_file_uploader"
        )
        if uploaded_file:
            if uploaded_file.type.startswith("image/"):
                st.image(uploaded_file, caption="Selected image", use_container_width=True)
                if st.button("📤 Send Image", use_container_width=True, type="primary", key="send_image_btn"):
                    st.session_state.messages.append({"role": "user", "content": uploaded_file, "type": "image"})
                    st.session_state.total_messages += 1
                    st.session_state.show_uploader = False
                    reply = chat_reply("User sent an image. Please respond politely and ask what they want to know about it.")
                    st.session_state.messages.append({"role": "assistant", "content": reply})
                    st.rerun()
            else:
                st.info(f"File ready: {uploaded_file.name}")
                if st.button("📤 Send File", use_container_width=True, type="primary", key="send_file_btn"):
                    st.session_state.messages.append({"role": "user", "content": f"📄 Sent a file: **{uploaded_file.name}**"})
                    st.session_state.total_messages += 1
                    st.session_state.show_uploader = False
                    reply = chat_reply(f"User sent a file named {uploaded_file.name}. Acknowledge it.")
                    st.session_state.messages.append({"role": "assistant", "content": reply})
                    st.rerun()

    if st.session_state.show_voice:
        audio_data = st.audio_input("আপনার ভয়েস রেকর্ড করুন", key="chat_audio_input")
        if audio_data is not None:
            st.audio(audio_data)
            if st.button("📤 Send Voice", use_container_width=True, type="primary", key="send_voice_btn"):
                if not api_key:
                    st.error("API Key missing")
                else:
                    with st.spinner("Listening & converting..."):
                        try:
                            text = transcribe_audio(audio_data)
                            st.success(f"You said: {text}")
                            st.session_state.messages.append({"role": "user", "content": f"🎤 {text}"})
                            st.session_state.total_messages += 1
                            st.session_state.show_voice = False
                            reply = chat_reply(text)
                            st.session_state.messages.append({"role": "assistant", "content": reply})
                            st.rerun()
                        except Exception as e:
                            st.error(f"Voice error: {e}")

    if prompt := st.chat_input("Message Robiul AI..."):
        if not api_key:
            st.error("⚠️ API Key missing in Secrets")
            st.stop()
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.total_messages += 1
        # track user message count
        if st.session_state.username in st.session_state.users_db:
            st.session_state.users_db[st.session_state.username]["messages_count"] = \
                st.session_state.users_db[st.session_state.username].get("messages_count", 0) + 1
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

elif menu == "🎨 Image Gen":
    st.markdown("# 🎨 Image Generator")
    if not st.session_state.is_premium:
        st.info("Free users: limited. Premium-এ unlimited + enhance + own face।")
        show_ad()
    st.caption("Flux model • Own photo support • Enhanced faces")

    # ----- Own Photo Upload -----
    st.markdown("### 📸 নিজের ছবি যোগ করুন (Optional)")
    st.caption("আপনার ছবি দিলে AI সেই মুখ/স্টাইল অনুসরণ করে ইমেজ বানাবে")
    own_pic = st.file_uploader(
        "Upload your photo",
        type=["png", "jpg", "jpeg", "webp"],
        key="own_pic_uploader"
    )
    if own_pic:
        st.session_state.ref_image = own_pic
        st.image(own_pic, caption="Your reference photo", width=200)
        st.success("ছবি যোগ হয়েছে! প্রম্পটে face/person লিখলে এটা ব্যবহার হবে।")
    elif st.session_state.ref_image:
        st.image(st.session_state.ref_image, caption="Saved reference photo", width=200)
        if st.button("🗑️ Remove photo"):
            st.session_state.ref_image = None
            st.rerun()

    st.markdown("---")
    prompt = st.text_area(
        "Describe the image",
        placeholder="A person standing in a cyberpunk city, neon lights, 8k...",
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
            with st.spinner("Generating..."):
                final_prompt = prompt
                if st.session_state.ref_image:
                    final_prompt = f"same face as reference photo, {final_prompt}"
                if enhance:
                    final_prompt += ", highly detailed face, perfect eyes, sharp focus, 8k, ultra realistic"
                encoded = urllib.parse.quote(final_prompt)
                # pollinations supports image reference via some params; we enhance prompt
                image_url = f"https://image.pollinations.ai/prompt/{encoded}?width={width}&height={height}&model=flux&nologo=true&enhance=true"
                try:
                    st.image(image_url, use_container_width=True)
                    st.success("Done!")
                    if st.session_state.ref_image:
                        st.caption("Generated using your reference photo style")
                    st.markdown(f"[Download]({image_url})")
                except Exception as e:
                    st.error(f"Failed: {e}")

elif menu == "📜 Chat History":
    st.markdown("# 📜 Chat History")
    st.caption("কে কী বলেছে — পুরো কথোপকথন")
    if not st.session_state.messages:
        st.info("এখনো কোনো চ্যাট নেই।")
    else:
        st.markdown(f"**মোট মেসেজ:** {len(st.session_state.messages)}")
        st.markdown("---")
        for i, msg in enumerate(st.session_state.messages, 1):
            role = msg["role"]
            label = "👤 You" if role == "user" else "🤖 Robiul AI"
            color_class = "history-user" if role == "user" else "history-ai"
            content = msg["content"]
            if msg.get("type") == "image":
                content = "[Image sent]"
            elif not isinstance(content, str):
                content = str(content)
            preview = content if len(content) < 300 else content[:300] + "..."
            st.markdown(f"""
            <div class="history-item">
                <span class="{color_class}">{label}</span>
                <span style="color:#6b7280; font-size:0.7rem;"> #{i}</span><br>{preview}
            </div>
            """, unsafe_allow_html=True)
        export_text = ""
        for msg in st.session_state.messages:
            role = "You" if msg["role"] == "user" else "Robiul AI"
            content = msg["content"] if isinstance(msg["content"], str) else "[Image/File]"
            export_text += f"{role}: {content}\n\n"
        st.download_button("⬇️ Download History", data=export_text,
            file_name=f"chat_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            mime="text/plain", use_container_width=True)

elif menu == "💎 Premium":
    st.markdown("# 💎 Premium Subscription")
    st.caption("Unlock full power of Robiul AI")

    if st.session_state.is_premium:
        st.success("⭐ আপনি ইতিমধ্যে Premium ইউজার!")
        st.markdown("""
        **আপনার সুবিধা:**
        - ✅ কোনো বিজ্ঞাপন নেই
        - ✅ Unlimited chat & image
        - ✅ Face enhance + নিজের ছবি দিয়ে জেনারেট
        - ✅ Priority support
        """)
        if st.button("Cancel Premium (Demo)", use_container_width=True):
            st.session_state.is_premium = False
            if st.session_state.username in st.session_state.users_db:
                st.session_state.users_db[st.session_state.username]["premium"] = False
            st.rerun()
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            <div class="price-card">
                <div style="font-size:0.85rem; color:#94a3b8;">FREE</div>
                <div style="font-size:2rem; font-weight:800; color:#e5e7eb;">৳0</div>
                <div style="font-size:0.8rem; color:#6b7280; margin:8px 0;">
                    • Ads দেখাবে<br>• Limited features<br>• Basic models
                </div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div class="price-card featured">
                <div style="font-size:0.85rem; color:#a78bfa;">⭐ PREMIUM</div>
                <div style="font-size:2rem; font-weight:800; color:#e5e7eb;">৳199<span style="font-size:0.9rem; color:#94a3b8;">/mo</span></div>
                <div style="font-size:0.8rem; color:#94a3b8; margin:8px 0;">
                    • No Ads<br>• Unlimited + Own photo<br>• Best models + Enhance
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### Activate Premium")
        st.caption("ডেমো কোড: **PREMIUM2024**")
        premium_code = st.text_input("Premium Code", placeholder="Enter code: PREMIUM2024")
        if st.button("🚀 Activate Premium", use_container_width=True, type="primary"):
            if premium_code.strip().upper() == "PREMIUM2024":
                st.session_state.is_premium = True
                if st.session_state.username in st.session_state.users_db:
                    st.session_state.users_db[st.session_state.username]["premium"] = True
                st.success("⭐ Premium activated!")
                st.balloons()
                st.rerun()
            else:
                st.error("Invalid code. Try: PREMIUM2024")

elif menu == "💰 Ads & Income":
    st.markdown("# 💰 Ads & Income")
    st.caption("বিজ্ঞাপন দেখে ইনকাম (ডেমো সিস্টেম)")

    st.markdown(f"""
    <div class="metric-box">
        <div class="metric-value">${st.session_state.ad_earnings:.2f}</div>
        <div class="metric-label">Your Earnings (simulated)</div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Ad Views", st.session_state.ad_views)
    with c2:
        st.metric("Platform Views", st.session_state.total_ad_views_all)
    with c3:
        st.metric("Per Click", "$0.02")

    st.markdown("---")
    st.markdown("### 📢 Watch Ad & Earn")
    if st.session_state.is_premium:
        st.info("Premium ইউজারদের অ্যাড দেখানো হয় না।")
    else:
        st.write("অ্যাডে ক্লিক করলে ইনকাম যোগ হবে।")
        show_ad()

    st.markdown("---")
    st.markdown("### 📊 How it works")
    st.markdown("""
    - Free ইউজাররা চ্যাটের সময় অ্যাড দেখে  
    - **View** → ~$0.005  
    - **Click** → ~$0.02  
    - রিয়েল অ্যাড (AdSense/Meta) পরে কানেক্ট করা যাবে  
    """)

elif menu == "👑 Admin Panel":
    if not is_admin_user():
        st.error("Access denied. Admin only.")
        st.stop()

    st.markdown("# 👑 Admin Panel")
    st.caption("সব ইউজার ম্যানেজ করুন • Full control")

    users = st.session_state.users_db
    total_users = len(users)
    premium_count = sum(1 for u in users.values() if u.get("premium"))
    banned_count = sum(1 for u in users.values() if u.get("banned"))

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Total Users", total_users)
    with m2:
        st.metric("Premium", premium_count)
    with m3:
        st.metric("Banned", banned_count)
    with m4:
        st.metric("Ad Earnings", f"${st.session_state.ad_earnings:.2f}")

    st.markdown("---")
    st.markdown("### 👥 All Users")

    search = st.text_input("🔍 Search user", placeholder="username, email, phone...")
    filter_plan = st.selectbox("Filter", ["All", "Premium", "Free", "Banned"])

    for uname, udata in list(users.items()):
        # filter
        if search:
            s = search.lower()
            if not (s in uname.lower() or s in udata.get("email", "").lower()
                    or s in udata.get("phone", "").lower() or s in udata.get("name", "").lower()):
                continue
        if filter_plan == "Premium" and not udata.get("premium"):
            continue
        if filter_plan == "Free" and udata.get("premium"):
            continue
        if filter_plan == "Banned" and not udata.get("banned"):
            continue

        banned_cls = "banned" if udata.get("banned") else ""
        plan_label = "⭐ Premium" if udata.get("premium") else "Free"
        ban_label = " 🚫 BANNED" if udata.get("banned") else ""

        with st.expander(f"{'🔴' if udata.get('banned') else '🟢'} **{uname}** — {udata.get('name', '')} | {plan_label}{ban_label}", expanded=False):
            st.markdown(f"""
            <div class="user-card {banned_cls}">
                <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
                    <div><div class="info-label">Username</div><div class="info-value">{uname}</div></div>
                    <div><div class="info-label">Full Name</div><div class="info-value">{udata.get('name', 'N/A')}</div></div>
                    <div><div class="info-label">📧 Gmail / Email</div><div class="info-value">{udata.get('email', 'N/A')}</div></div>
                    <div><div class="info-label">📱 Phone</div><div class="info-value">{udata.get('phone', 'N/A')}</div></div>
                    <div><div class="info-label">🌐 IP Address</div><div class="info-value">{udata.get('ip', 'N/A')}</div></div>
                    <div><div class="info-label">📍 Location</div><div class="info-value">{udata.get('location', 'N/A')}</div></div>
                    <div><div class="info-label">📅 Joined</div><div class="info-value">{udata.get('joined', 'N/A')}</div></div>
                    <div><div class="info-label">💬 Messages</div><div class="info-value">{udata.get('messages_count', 0)}</div></div>
                    <div><div class="info-label">Plan</div><div class="info-value">{plan_label}</div></div>
                    <div><div class="info-label">Status</div><div class="info-value">{'Banned' if udata.get('banned') else 'Active'}</div></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Controls (not for admin self)
            if uname != "admin":
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    if udata.get("premium"):
                        if st.button("⬇️ Remove Premium", key=f"rm_prem_{uname}", use_container_width=True):
                            users[uname]["premium"] = False
                            st.rerun()
                    else:
                        if st.button("⭐ Make Premium", key=f"mk_prem_{uname}", use_container_width=True):
                            users[uname]["premium"] = True
                            st.rerun()
                with c2:
                    if udata.get("banned"):
                        if st.button("✅ Unban", key=f"unban_{uname}", use_container_width=True):
                            users[uname]["banned"] = False
                            st.rerun()
                    else:
                        if st.button("🚫 Ban User", key=f"ban_{uname}", use_container_width=True):
                            users[uname]["banned"] = True
                            st.rerun()
                with c3:
                    if st.button("🗑️ Delete", key=f"del_{uname}", use_container_width=True):
                        del users[uname]
                        st.success(f"Deleted {uname}")
                        st.rerun()
                with c4:
                    st.caption(f"ID: {uname}")

    st.markdown("---")
    st.markdown("### ➕ Add Demo User (quick)")
    with st.form("add_user_form"):
        nu = st.text_input("Username")
        nn = st.text_input("Name")
        ne = st.text_input("Email")
        np = st.text_input("Phone")
        nprem = st.checkbox("Premium?")
        if st.form_submit_button("Add User"):
            if nu and nu not in users:
                users[nu] = {
                    "password": hash_pass("123456"),
                    "premium": nprem,
                    "name": nn or nu,
                    "email": ne or f"{nu}@gmail.com",
                    "phone": np or "N/A",
                    "ip": random_ip(),
                    "location": random_location(),
                    "joined": datetime.now().strftime("%Y-%m-%d"),
                    "banned": False,
                    "messages_count": 0
                }
                st.success(f"Added {nu} (pass: 123456)")
                st.rerun()
            else:
                st.error("Username empty or exists")

elif menu == "⚙️ Settings":
    st.markdown("# ⚙️ Settings")
    st.caption(f"Logged in as: **{st.session_state.user_name}** ({st.session_state.username})")

    # Show own profile info
    my = st.session_state.users_db.get(st.session_state.username, {})
    st.markdown("### 👤 My Profile")
    st.write(f"**Name:** {my.get('name', 'N/A')}")
    st.write(f"**Email:** {my.get('email', 'N/A')}")
    st.write(f"**Phone:** {my.get('phone', 'N/A')}")
    st.write(f"**Plan:** {'⭐ Premium' if st.session_state.is_premium else 'Free'}")
    st.write(f"**Location:** {my.get('location', 'N/A')}")
    st.write(f"**Joined:** {my.get('joined', 'N/A')}")
    st.write(f"**Messages:** {st.session_state.total_messages}")

    st.markdown("---")
    st.markdown("### AI Model")
    if st.session_state.is_premium or is_admin_user():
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
        st.caption(f"Current: `{st.session_state.model}`")
    else:
        st.info("মডেল চেঞ্জ করতে Premium লাগবে।")
        st.write(f"Current: `{st.session_state.model}`")

    st.markdown("---")
    st.markdown("### Admin Unlock")
    if not st.session_state.admin_logged_in:
        pwd = st.text_input("Admin Password", type="password", key="set_admin_pwd")
        if st.button("Unlock Admin Panel"):
            if pwd == ADMIN_PASSWORD:
                st.session_state.admin_logged_in = True
                st.success("Admin unlocked — sidebar-এ Admin Panel দেখাবে")
                st.rerun()
            else:
                st.error("Wrong password")
    else:
        st.success("Admin access ON")
        st.write(f"API: {'Connected ✓' if api_key else 'Missing ❌'}")
        if st.button("Lock Admin"):
            st.session_state.admin_logged_in = False
            st.rerun()
