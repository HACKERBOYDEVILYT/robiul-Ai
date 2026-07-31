import streamlit as st
from openai import OpenAI
from datetime import datetime
import urllib.parse
import urllib.error
import urllib.request
import hashlib
import random
import base64
import json
import os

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
    /* Chat: User right side, AI left side (WhatsApp/ChatGPT style) */
    div[data-testid="stChatMessage"] {
        background: transparent !important;
        border: none !important;
        padding: 4px 0 !important;
    }
    /* User messages → right */
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]),
    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        flex-direction: row-reverse !important;
        justify-content: flex-end !important;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) > div,
    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) > div {
        background: linear-gradient(135deg, #1e1b4b 0%, #312e81 100%) !important;
        border: 1px solid #4c1d95 !important;
        border-radius: 18px 18px 4px 18px !important;
        padding: 12px 16px !important;
        margin-left: auto !important;
        max-width: 85% !important;
    }
    /* AI messages → left */
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]),
    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        flex-direction: row !important;
        justify-content: flex-start !important;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) > div,
    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) > div {
        background: #16161f !important;
        border: 1px solid #1f1f2e !important;
        border-radius: 18px 18px 18px 4px !important;
        padding: 12px 16px !important;
        margin-right: auto !important;
        max-width: 85% !important;
    }
    /* Fallback for all chat bubbles */
    div[data-testid="stChatMessage"] > div {
        background: #16161f !important;
        border: 1px solid #1f1f2e !important;
        border-radius: 16px !important;
        padding: 12px 16px !important;
        max-width: 85% !important;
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

def get_client_ip():
    """Try to get real client IP from Streamlit headers / public API"""
    # 1) Streamlit context headers (Streamlit Cloud / reverse proxy)
    try:
        if hasattr(st, "context") and hasattr(st.context, "headers"):
            headers = st.context.headers
            header_map = {str(k).lower(): v for k, v in dict(headers).items()}
            for key in ["x-forwarded-for", "x-real-ip", "cf-connecting-ip", "true-client-ip", "x-client-ip"]:
                if key in header_map and header_map[key]:
                    ip = str(header_map[key]).split(",")[0].strip()
                    if ip and ip not in ("127.0.0.1", "::1"):
                        return ip
            if "remote-addr" in header_map and header_map["remote-addr"]:
                ip = str(header_map["remote-addr"]).strip()
                if ip and ip not in ("127.0.0.1", "::1"):
                    return ip
    except Exception:
        pass

    # 2) Public outbound IP
    for api in ["https://api.ipify.org", "https://ifconfig.me/ip"]:
        try:
            import urllib.request
            with urllib.request.urlopen(api, timeout=4) as r:
                ip = r.read().decode().strip()
                if ip:
                    return ip
        except Exception:
            continue
    return "Unknown"


def get_location_from_ip(ip):
    """Get city/country from IP using free geo API"""
    if not ip or ip in ("Unknown", "127.0.0.1", "localhost", "::1"):
        return "Localhost / Unknown"
    try:
        import urllib.request
        import json
        url = f"http://ip-api.com/json/{ip}?fields=status,message,country,regionName,city,isp,query"
        req = urllib.request.Request(url, headers={"User-Agent": "RobiulAI/1.0"})
        with urllib.request.urlopen(req, timeout=5) as r:
            data = json.loads(r.read().decode())
        if data.get("status") == "success":
            city = data.get("city") or ""
            region = data.get("regionName") or ""
            country = data.get("country") or ""
            isp = data.get("isp") or ""
            parts = [p for p in [city, region, country] if p]
            loc = ", ".join(parts) if parts else "Unknown"
            if isp:
                loc = f"{loc} ({isp})"
            return loc
        return f"Lookup failed: {data.get('message', 'Unknown')}"
    except Exception:
        return "Lookup error"


def get_user_network_info():
    """Returns (ip, location) – best effort real data"""
    ip = get_client_ip()
    location = get_location_from_ip(ip)
    return ip, location

ADSENSE_CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "adsense_config.json")
FIREBASE_CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "firebase_config.json")

def load_adsense_config():
    """Load AdSense settings from file so they persist after refresh"""
    try:
        if os.path.exists(ADSENSE_CONFIG_FILE):
            with open(ADSENSE_CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {
        "adsense_enabled": False,
        "adsense_client": "",
        "adsense_slot": "",
        "adsense_format": "auto",
    }

def save_adsense_config():
    """Save AdSense settings to file"""
    data = {
        "adsense_enabled": st.session_state.get("adsense_enabled", False),
        "adsense_client": st.session_state.get("adsense_client", ""),
        "adsense_slot": st.session_state.get("adsense_slot", ""),
        "adsense_format": st.session_state.get("adsense_format", "auto"),
    }
    try:
        with open(ADSENSE_CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return True
    except Exception:
        return False

# Load saved AdSense config once
_saved_adsense = load_adsense_config()

def load_firebase_config():
    try:
        if os.path.exists(FIREBASE_CONFIG_FILE):
            with open(FIREBASE_CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    # Also try st.secrets
    try:
        return {
            "enabled": True,
            "api_key": st.secrets["FIREBASE_API_KEY"],
            "auth_domain": st.secrets.get("FIREBASE_AUTH_DOMAIN", ""),
            "project_id": st.secrets.get("FIREBASE_PROJECT_ID", ""),
        }
    except Exception:
        pass
    return {"enabled": False, "api_key": "", "auth_domain": "", "project_id": ""}

def save_firebase_config():
    data = {
        "enabled": st.session_state.get("firebase_enabled", False),
        "api_key": st.session_state.get("firebase_api_key", ""),
        "auth_domain": st.session_state.get("firebase_auth_domain", ""),
        "project_id": st.session_state.get("firebase_project_id", ""),
    }
    try:
        with open(FIREBASE_CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return True
    except Exception:
        return False

def firebase_signup(email, password, display_name=""):
    """Firebase Auth REST API – create user"""
    api_key = st.session_state.get("firebase_api_key", "")
    if not api_key:
        return None, "Firebase API Key missing"
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={api_key}"
    payload = json.dumps({
        "email": email,
        "password": password,
        "displayName": display_name or email.split("@")[0],
        "returnSecureToken": True
    }).encode()
    try:
        import urllib.request
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode())
        return data, None
    except urllib.error.HTTPError as e:
        err = json.loads(e.read().decode())
        msg = err.get("error", {}).get("message", str(e))
        return None, msg
    except Exception as e:
        return None, str(e)

def firebase_login(email, password):
    """Firebase Auth REST API – sign in"""
    api_key = st.session_state.get("firebase_api_key", "")
    if not api_key:
        return None, "Firebase API Key missing"
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={api_key}"
    payload = json.dumps({
        "email": email,
        "password": password,
        "returnSecureToken": True
    }).encode()
    try:
        import urllib.request
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode())
        return data, None
    except urllib.error.HTTPError as e:
        err = json.loads(e.read().decode())
        msg = err.get("error", {}).get("message", str(e))
        return None, msg
    except Exception as e:
        return None, str(e)

def firebase_enabled():
    return bool(st.session_state.get("firebase_enabled") and st.session_state.get("firebase_api_key"))

_saved_firebase = load_firebase_config()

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
    "firebase_enabled": _saved_firebase.get("enabled", False),
    "firebase_api_key": _saved_firebase.get("api_key", ""),
    "firebase_auth_domain": _saved_firebase.get("auth_domain", ""),
    "firebase_project_id": _saved_firebase.get("project_id", ""),
    "firebase_uid": None,
    "firebase_token": None,
    "ad_views": 0,
    "ad_earnings": 0.0,
    "total_ad_views_all": 0,
    "users_db": DEMO_USERS.copy(),
    "ref_image": None,
    "adsense_enabled": _saved_adsense.get("adsense_enabled", False),
    "adsense_client": _saved_adsense.get("adsense_client", ""),
    "adsense_slot": _saved_adsense.get("adsense_slot", ""),
    "adsense_format": _saved_adsense.get("adsense_format", "auto"),
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ----- Login session persistence (survive page refresh) -----
SESSION_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "login_sessions.json")
USERS_DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users_db.json")

def load_users_db():
    try:
        if os.path.exists(USERS_DB_FILE):
            with open(USERS_DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return None

def save_users_db():
    try:
        with open(USERS_DB_FILE, "w", encoding="utf-8") as f:
            json.dump(st.session_state.users_db, f, indent=2, default=str)
    except Exception:
        pass

# Load persisted users (merge with demo)
_saved_users = load_users_db()
if _saved_users and isinstance(_saved_users, dict):
    for uk, uv in _saved_users.items():
        if uk not in st.session_state.users_db:
            st.session_state.users_db[uk] = uv
        else:
            for field in ["email", "phone", "ip", "location", "joined", "banned", "messages_count", "premium", "name", "firebase_uid"]:
                if field in uv:
                    st.session_state.users_db[uk][field] = uv[field]

def _load_sessions():
    try:
        if os.path.exists(SESSION_FILE):
            with open(SESSION_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {}

def _save_sessions(data):
    try:
        with open(SESSION_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except Exception:
        pass

def create_login_session(username):
    """Save login so refresh doesn't log out"""
    import secrets
    token = secrets.token_hex(16)
    sessions = _load_sessions()
    sessions[token] = {
        "username": username,
        "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    # keep only last 50 sessions
    if len(sessions) > 50:
        for k in list(sessions.keys())[:-50]:
            del sessions[k]
    _save_sessions(sessions)
    try:
        st.query_params["sid"] = token
    except Exception:
        pass
    st.session_state["_sid"] = token
    return token

def restore_login_session():
    """Try restore login from URL token"""
    if st.session_state.get("logged_in"):
        return
    token = None
    try:
        token = st.query_params.get("sid")
    except Exception:
        pass
    if not token:
        token = st.session_state.get("_sid")
    if not token:
        return
    sessions = _load_sessions()
    info = sessions.get(token)
    if not info:
        return
    uname = info.get("username")
    users = st.session_state.users_db
    if uname and uname in users and not users[uname].get("banned", False):
        st.session_state.logged_in = True
        st.session_state.username = uname
        st.session_state.is_premium = users[uname].get("premium", False)
        st.session_state.user_name = users[uname].get("name", uname)
        st.session_state["_sid"] = token

def clear_login_session():
    token = st.session_state.get("_sid")
    try:
        token = token or st.query_params.get("sid")
    except Exception:
        pass
    if token:
        sessions = _load_sessions()
        if token in sessions:
            del sessions[token]
            _save_sessions(sessions)
    try:
        if "sid" in st.query_params:
            del st.query_params["sid"]
    except Exception:
        pass
    st.session_state["_sid"] = None

# Restore login on every page load
restore_login_session()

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

    # ----- Real Google AdSense (if admin enabled) -----
    if st.session_state.get("adsense_enabled") and st.session_state.get("adsense_client"):
        client = st.session_state.adsense_client.strip()
        slot = st.session_state.get("adsense_slot", "").strip()
        fmt = st.session_state.get("adsense_format", "auto")

        adsense_html = f"""
        <div style="text-align:center; margin:12px 0; padding:8px; background:#16161f; border-radius:12px; border:1px solid #1f1f2e;">
            <div style="font-size:0.65rem; color:#6b7280; text-transform:uppercase; letter-spacing:1px; margin-bottom:6px;">Advertisement</div>
            <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={client}"
                 crossorigin="anonymous"></script>
            <ins class="adsbygoogle"
                 style="display:block"
                 data-ad-client="{client}"
                 data-ad-slot="{slot}"
                 data-ad-format="{fmt}"
                 data-full-width-responsive="true"></ins>
            <script>
                 (adsbygoogle = window.adsbygoogle || []).push({{}});
            </script>
        </div>
        """
        try:
            import streamlit.components.v1 as components
            components.html(adsense_html, height=120)
        except Exception:
            st.markdown(adsense_html, unsafe_allow_html=True)

        st.session_state.ad_views += 1
        st.session_state.total_ad_views_all += 1
        return

    # ----- Fallback demo ads (when AdSense not configured) -----
    ad = random.choice(ADS)
    st.markdown(f"""
    <div class="ad-box">
        <div class="ad-label">Sponsored (Demo)</div>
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
    # শুধু admin ইউজারই Admin Panel পাবে — অন্য কেউ নয়
    return st.session_state.username == "admin"

# ==================== LOGIN ====================
if not st.session_state.logged_in:
    st.markdown("# 🤖 Robiul AI")
    if firebase_enabled():
        st.caption("🔥 Firebase Login")
    else:
        st.caption("Login to continue")

    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])

    with tab1:
        st.markdown("#### Welcome back")
        if firebase_enabled():
            login_email = st.text_input("Email", key="login_email", placeholder="you@gmail.com")
            login_pass = st.text_input("Password", type="password", key="login_pass", placeholder="Enter password")
            if st.button("Login with Firebase", use_container_width=True, type="primary", key="login_btn"):
                if not login_email or not login_pass:
                    st.error("Email ও Password দিন")
                else:
                    data, err = firebase_login(login_email.strip(), login_pass)
                    if err:
                        st.error(f"Login failed: {err}")
                    else:
                        email = data.get("email", login_email)
                        uname = email.split("@")[0]
                        # ensure local user record for admin panel
                        users = st.session_state.users_db
                        if uname not in users:
                            ip, loc = get_user_network_info()
                            users[uname] = {
                                "password": "",
                                "premium": False,
                                "name": data.get("displayName") or uname,
                                "email": email,
                                "phone": "N/A",
                                "ip": ip,
                                "location": loc,
                                "joined": datetime.now().strftime("%Y-%m-%d"),
                                "banned": False,
                                "messages_count": 0,
                                "firebase_uid": data.get("localId", ""),
                            }
                        if users[uname].get("banned", False):
                            st.error("🚫 Your account is banned. Contact admin.")
                        else:
                            ip, loc = get_user_network_info()
                            users[uname]["ip"] = ip
                            users[uname]["location"] = loc
                            users[uname]["email"] = email
                            users[uname]["firebase_uid"] = data.get("localId", "")
                            st.session_state.logged_in = True
                            st.session_state.username = uname
                            st.session_state.is_premium = users[uname].get("premium", False)
                            st.session_state.user_name = users[uname].get("name", uname)
                            st.session_state.firebase_uid = data.get("localId")
                            st.session_state.firebase_token = data.get("idToken")
                            create_login_session(uname)
                            save_users_db()
                            st.success(f"Welcome, {st.session_state.user_name}!")
                            st.rerun()
            st.caption("Local admin login নিচে ↓")
            with st.expander("Local / Admin login"):
                login_user = st.text_input("Username", key="login_user_local", placeholder="admin")
                login_pass_local = st.text_input("Password", type="password", key="login_pass_local")
                if st.button("Local Login", use_container_width=True, key="local_login_btn"):
                    users = st.session_state.users_db
                    if login_user in users and users[login_user]["password"] == hash_pass(login_pass_local):
                        if users[login_user].get("banned", False):
                            st.error("🚫 Banned")
                        else:
                            st.session_state.logged_in = True
                            st.session_state.username = login_user
                            st.session_state.is_premium = users[login_user].get("premium", False)
                            st.session_state.user_name = users[login_user].get("name", login_user)
                            ip, loc = get_user_network_info()
                            users[login_user]["ip"] = ip
                            users[login_user]["location"] = loc
                            create_login_session(login_user)
                            save_users_db()
                            st.rerun()
                    else:
                        st.error("Wrong username or password")
        else:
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
                        ip, loc = get_user_network_info()
                        users[login_user]["ip"] = ip
                        users[login_user]["location"] = loc
                        create_login_session(login_user)
                        save_users_db()
                        st.success(f"Welcome, {st.session_state.user_name}!")
                        st.rerun()
                else:
                    st.error("Wrong username or password")

    with tab2:
        st.markdown("#### Create account")
        reg_name = st.text_input("Full Name", key="reg_name")
        if firebase_enabled():
            reg_email = st.text_input("Gmail / Email", key="reg_email", placeholder="you@gmail.com")
            reg_phone = st.text_input("Phone Number", key="reg_phone", placeholder="01XXXXXXXXX")
            reg_pass = st.text_input("Password", type="password", key="reg_pass")
            reg_pass2 = st.text_input("Confirm Password", type="password", key="reg_pass2")
            if st.button("Register with Firebase", use_container_width=True, type="primary", key="reg_btn"):
                if not reg_email or "@" not in reg_email:
                    st.error("সঠিক Email দিন")
                elif not reg_pass or len(reg_pass) < 6:
                    st.error("Password কমপক্ষে ৬ অক্ষর")
                elif reg_pass != reg_pass2:
                    st.error("Password মিলছে না")
                else:
                    data, err = firebase_signup(reg_email.strip(), reg_pass, reg_name or "")
                    if err:
                        st.error(f"Register failed: {err}")
                    else:
                        uname = reg_email.split("@")[0]
                        ip, loc = get_user_network_info()
                        st.session_state.users_db[uname] = {
                            "password": "",
                            "premium": False,
                            "name": reg_name or uname,
                            "email": reg_email.strip(),
                            "phone": reg_phone or "N/A",
                            "ip": ip,
                            "location": loc,
                            "joined": datetime.now().strftime("%Y-%m-%d"),
                            "banned": False,
                            "messages_count": 0,
                            "firebase_uid": data.get("localId", ""),
                        }
                        save_users_db()
                        st.success("Firebase account created! এখন Login করুন।")
        else:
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
                        "ip": get_user_network_info()[0],
                        "location": get_user_network_info()[1],
                        "joined": datetime.now().strftime("%Y-%m-%d"),
                        "banned": False,
                        "messages_count": 0
                    }
                    save_users_db()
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
    clear_login_session()
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.is_premium = False
    st.session_state.user_name = None
    st.session_state.messages = []
    st.session_state.ref_image = None
    st.session_state.firebase_uid = None
    st.session_state.firebase_token = None
    st.rerun()

elif menu == "💬 Chat":
    st.markdown("# 🤖 Robiul AI")
    if st.session_state.is_premium:
        st.caption("⭐ Premium • No ads • Full access")
    else:
        st.caption("Free plan • Ads supported")

    if not st.session_state.is_premium and st.session_state.total_messages > 0 and st.session_state.total_messages % 3 == 0:
        show_ad()

    # ----- Messages: User right | AI left -----
    for msg in st.session_state.messages:
        role = msg["role"]
        if role == "user":
            # User → right side
            c1, c2 = st.columns([1, 3])
            with c2:
                with st.chat_message("user"):
                    if msg.get("type") == "image":
                        st.image(msg["content"], use_container_width=True)
                    else:
                        st.markdown(msg["content"])
        else:
            # AI → left side
            c1, c2 = st.columns([3, 1])
            with c1:
                with st.chat_message("assistant"):
                    if msg.get("type") == "image":
                        st.image(msg["content"], use_container_width=True)
                    else:
                        st.markdown(msg["content"])

    # ----- Attachment panels (toggle) -----
    if st.session_state.show_uploader:
        with st.container():
            st.markdown("**📎 Attach file or image**")
            uploaded_file = st.file_uploader(
                "Choose file",
                type=["png", "jpg", "jpeg", "webp", "gif", "pdf", "txt"],
                key="chat_file_uploader",
                label_visibility="collapsed"
            )
            if uploaded_file:
                if uploaded_file.type.startswith("image/"):
                    st.image(uploaded_file, caption="Preview", width=220)
                    if st.button("Send image", type="primary", key="send_image_btn"):
                        st.session_state.messages.append({"role": "user", "content": uploaded_file, "type": "image"})
                        st.session_state.total_messages += 1
                        st.session_state.show_uploader = False
                        reply = chat_reply("User sent an image. Please respond politely and ask what they want to know about it.")
                        st.session_state.messages.append({"role": "assistant", "content": reply})
                        st.rerun()
                else:
                    st.info(f"Ready: {uploaded_file.name}")
                    if st.button("Send file", type="primary", key="send_file_btn"):
                        st.session_state.messages.append({"role": "user", "content": f"📄 Sent a file: **{uploaded_file.name}**"})
                        st.session_state.total_messages += 1
                        st.session_state.show_uploader = False
                        reply = chat_reply(f"User sent a file named {uploaded_file.name}. Acknowledge it.")
                        st.session_state.messages.append({"role": "assistant", "content": reply})
                        st.rerun()

    if st.session_state.show_voice:
        with st.container():
            st.markdown("**🎤 Voice message**")
            audio_data = st.audio_input("Record", key="chat_audio_input", label_visibility="collapsed")
            if audio_data is not None:
                st.audio(audio_data)
                if st.button("Send voice", type="primary", key="send_voice_btn"):
                    if not api_key:
                        st.error("API Key missing")
                    else:
                        with st.spinner("Transcribing..."):
                            try:
                                text = transcribe_audio(audio_data)
                                st.session_state.messages.append({"role": "user", "content": f"🎤 {text}"})
                                st.session_state.total_messages += 1
                                st.session_state.show_voice = False
                                reply = chat_reply(text)
                                st.session_state.messages.append({"role": "assistant", "content": reply})
                                st.rerun()
                            except Exception as e:
                                st.error(f"Voice error: {e}")

    # ----- Grok-style compact icon bar (just above input) -----
    st.markdown("""
    <style>
    /* Compact icon buttons like Grok */
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) {
        gap: 0.35rem !important;
        align-items: center !important;
    }
    div[data-testid="column"] button {
        min-height: 40px !important;
        height: 40px !important;
        padding: 0 10px !important;
        font-size: 1.15rem !important;
        border-radius: 12px !important;
        background: #1a1a22 !important;
        border: 1px solid #2a2a35 !important;
    }
    /* Keep icon row horizontal on mobile */
    div[data-testid="stHorizontalBlock"] {
        flex-wrap: nowrap !important;
    }
    </style>
    """, unsafe_allow_html=True)

    ic1, ic2, ic3, ic_sp = st.columns([1, 1, 1, 6])
    with ic1:
        if st.button("📎", help="File", key="btn_attach"):
            st.session_state.show_uploader = not st.session_state.show_uploader
            st.session_state.show_voice = False
            st.rerun()
    with ic2:
        if st.button("🖼️", help="Image", key="btn_pic"):
            st.session_state.show_uploader = not st.session_state.show_uploader
            st.session_state.show_voice = False
            st.rerun()
    with ic3:
        if st.button("🎤", help="Voice", key="btn_voice"):
            st.session_state.show_voice = not st.session_state.show_voice
            st.session_state.show_uploader = False
            st.rerun()

    if prompt := st.chat_input("Message Robiul AI..."):
        if not api_key:
            st.error("⚠️ API Key missing in Secrets")
            st.stop()
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.total_messages += 1
        if st.session_state.username in st.session_state.users_db:
            st.session_state.users_db[st.session_state.username]["messages_count"] = \
                st.session_state.users_db[st.session_state.username].get("messages_count", 0) + 1
        # User right
        _u1, _u2 = st.columns([1, 3])
        with _u2:
            with st.chat_message("user"):
                st.markdown(prompt)
        # AI left
        _a1, _a2 = st.columns([3, 1])
        with _a1:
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
    # Publisher/Slot ID শুধু admin দেখবে — সাধারণ ইউজারদের সামনে নয়
    if is_admin_user():
        if st.session_state.get("adsense_enabled") and st.session_state.get("adsense_client"):
            st.success("✅ Google AdSense Connected")
            st.caption(f"Publisher: `{st.session_state.adsense_client}` | Slot: `{st.session_state.adsense_slot}`")
        else:
            st.warning("AdSense এখনো সেটআপ হয়নি — Admin Panel থেকে যোগ করুন")
    else:
        if st.session_state.get("adsense_enabled") and st.session_state.get("adsense_client"):
            st.info("📢 Ads are running. Watch ads to support the app.")
        else:
            st.info("Ads coming soon.")
    st.markdown("""
    - Free ইউজাররা চ্যাটের সময় অ্যাড দেখতে পারেন  
    - অ্যাড দেখে অ্যাপ সাপোর্ট করুন  
    - Premium নিলে কোনো অ্যাড দেখাবে না  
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

    # ========== Google AdSense Config ==========
    st.markdown("---")
    st.markdown("### 📢 Google AdSense Setup")
    st.caption("সেভ করলে ফাইলে জমা থাকবে — পেজ রিফ্রেশের পরেও হারাবে না")

    # Show current saved status
    if st.session_state.get("adsense_enabled") and st.session_state.get("adsense_client"):
        st.success(f"✅ Saved & ON | `{st.session_state.adsense_client}`")
    elif st.session_state.get("adsense_client"):
        st.warning("ID আছে কিন্তু Enable বন্ধ")
    else:
        st.info("এখনো AdSense সেটআপ হয়নি")

    adsense_on = st.toggle(
        "Enable Google AdSense",
        value=bool(st.session_state.get("adsense_enabled", False)),
        key="adsense_toggle_widget"
    )

    ac1, ac2 = st.columns(2)
    with ac1:
        client_val = st.text_input(
            "Publisher ID (ca-pub-...)",
            value=st.session_state.get("adsense_client", ""),
            placeholder="ca-pub-1234567890123456",
            key="adsense_client_input",
            help="AdSense → Account → Publisher ID"
        )
    with ac2:
        slot_val = st.text_input(
            "Ad Slot ID",
            value=st.session_state.get("adsense_slot", ""),
            placeholder="1234567890",
            key="adsense_slot_input",
            help="AdSense → Ads → Ad unit → Slot ID"
        )

    formats = ["auto", "rectangle", "horizontal", "vertical"]
    cur_fmt = st.session_state.get("adsense_format", "auto")
    fmt_idx = formats.index(cur_fmt) if cur_fmt in formats else 0
    format_val = st.selectbox("Ad Format", formats, index=fmt_idx, key="adsense_format_input")

    with st.expander("📖 কিভাবে AdSense সেটআপ করবেন?"):
        st.markdown("""
        1. [Google AdSense](https://www.google.com/adsense) এ অ্যাকাউন্ট খুলুন  
        2. আপনার ওয়েবসাইট/ডোমেইন ভেরিফাই করুন  
        3. **Ads → By ad unit → New ad unit** থেকে Ad Unit বানান  
        4. **Publisher ID** (`ca-pub-XXXXXXXX`) উপরে পেস্ট করুন  
        5. **Ad Slot ID** পেস্ট করুন  
        6. **Enable** টগল চালু করুন  
        7. **💾 Save AdSense Settings** বাটনে চাপুন  

        ⚠️ লোকালহোস্টে অ্যাড লোড নাও হতে পারে। লাইভ ডোমেইনে কাজ করবে।  
        Premium ইউজারদের অ্যাড দেখাবে না।  
        """)

    if st.button("💾 Save AdSense Settings", type="primary", use_container_width=True, key="save_adsense_btn"):
        st.session_state.adsense_enabled = bool(adsense_on)
        st.session_state.adsense_client = (client_val or "").strip()
        st.session_state.adsense_slot = (slot_val or "").strip()
        st.session_state.adsense_format = format_val
        if save_adsense_config():
            st.success("✅ AdSense settings saved to file! রিফ্রেশ করলেও থাকবে।")
        else:
            st.error("Save failed — file write error")
        st.rerun()

    # ========== Firebase Auth Config ==========
    st.markdown("---")
    st.markdown("### 🔥 Firebase Login Setup")
    st.caption("Email/Password auth — Firebase Console থেকে Web API Key নিন")

    fb_on = st.toggle(
        "Enable Firebase Login",
        value=bool(st.session_state.get("firebase_enabled", False)),
        key="firebase_toggle_widget"
    )
    if fb_on:
        st.success("Firebase Login ON")
    else:
        st.info("Firebase OFF — Local username/password login")

    st.session_state.firebase_api_key = st.text_input(
        "Firebase Web API Key",
        value=st.session_state.get("firebase_api_key", ""),
        type="password",
        placeholder="AIzaSy...",
        key="fb_api_key_input",
        help="Firebase Console → Project Settings → General → Web API Key"
    )
    fc1, fc2 = st.columns(2)
    with fc1:
        st.session_state.firebase_auth_domain = st.text_input(
            "Auth Domain",
            value=st.session_state.get("firebase_auth_domain", ""),
            placeholder="your-app.firebaseapp.com",
            key="fb_auth_domain_input"
        )
    with fc2:
        st.session_state.firebase_project_id = st.text_input(
            "Project ID",
            value=st.session_state.get("firebase_project_id", ""),
            placeholder="your-project-id",
            key="fb_project_id_input"
        )

    with st.expander("📖 Firebase সেটআপ গাইড"):
        st.markdown("""
        1. [Firebase Console](https://console.firebase.google.com) এ প্রজেক্ট বানান  
        2. **Build → Authentication → Sign-in method** → **Email/Password** Enable করুন  
        3. **Project Settings (⚙️) → General** → Your apps → Web app  
        4. **Web API Key** কপি করে উপরে পেস্ট করুন  
        5. Auth Domain ও Project ID দিন  
        6. **Enable Firebase Login** টগল চালু করুন  
        7. **Save Firebase Settings** চাপুন  

        ⚠️ `admin` অ্যাকাউন্ট Local login দিয়েই ঢুকবে (Admin Panel এর জন্য)।  
        """)

    if st.button("💾 Save Firebase Settings", type="primary", use_container_width=True, key="save_firebase_btn"):
        st.session_state.firebase_enabled = bool(fb_on)
        if save_firebase_config():
            st.success("✅ Firebase settings saved!")
        else:
            st.error("Save failed")
        st.rerun()

    st.markdown("---")
    st.markdown("### 👥 All Users")
    st.caption("IP/Location: ইউজার **লগইন করার সময়** অটো আপডেট হয়। লোকালহোস্টে কখনো কখনো server IP দেখায়।")

    if st.button("🔄 Refresh my IP/Location now", key="refresh_net"):
        ip, loc = get_user_network_info()
        if st.session_state.username in st.session_state.users_db:
            st.session_state.users_db[st.session_state.username]["ip"] = ip
            st.session_state.users_db[st.session_state.username]["location"] = loc
        st.success(f"IP: {ip} | Location: {loc}")
        st.rerun()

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
                    "ip": get_user_network_info()[0],
                    "location": get_user_network_info()[1],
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
