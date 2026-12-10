import os
import hashlib
import requests
import streamlit as st
from io import BytesIO
from gtts import gTTS
from dotenv import load_dotenv

load_dotenv()

# ================= CONFIG =================

st.set_page_config(
    page_title="Sahulat AI",
    page_icon="🇵🇰",
    layout="wide"
)

API_URL = os.getenv("SAHULAT_API_URL", "http://127.0.0.1:8000").rstrip("/")
CUSTOMER_ID = "CUST001"

# ================= TRANSLATIONS =================

LANG = {
    "English": {
        "home": "Home",
        "support": "AI Support",
        "voice": "Voice Support",
        "bookings": "My Bookings",
        "refunds": "Refund Support",
        "complaints": "Complaints",
        "reviews": "Customer Reviews",
        "ratings": "Provider Ratings",
        "tickets": "Support Tickets",
        "history": "Conversation History",
        "about": "About Sahulat",
        "welcome": "Welcome to Sahulat AI!",
        "subtitle": "Your friendly AI assistant is ready to help.",
        "services": "Explore Our Services",
        "quick": "Quick Actions",
        "chat_title": "Chat with Sahulat AI",
        "chat_placeholder": "Type your message here...",
        "send": "Send Message",
        "clear": "Clear Chat",
        "voice_title": "Voice Support",
        "record": "Record your voice",
        "upload": "Or upload an audio file",
        "transcribe": "Transcribe Audio",
        "transcript": "Review and edit your transcript",
        "confirm": "Confirm and Send",
        "booking_question": "Enter your booking question",
        "refund_question": "Describe your refund issue",
        "complaint_question": "Describe your complaint",
        "review_question": "Write your review",
        "provider": "Provider ID",
        "check": "Check",
        "submit": "Submit",
        "analyze": "Analyze",
        "refresh": "Refresh",
        "no_data": "No records found.",
        "thinking": "Sahulat AI is thinking...",
        "backend_error": "Unable to connect to backend.",
        "backend_online": "Backend Connected",
        "backend_offline": "Backend Offline",
        "response": "Sahulat AI Response",
        "rating": "Your Rating",
        "priority": "Complaint Priority",
        "normal": "Normal",
        "high": "High",
        "urgent": "Urgent",
        "about_text": "Sahulat AI is a multilingual customer support assistant.",
        "footer": "Smart Support, Made Simple",
        "quick_booking": "Booking Help",
        "quick_refund": "Refund Help",
        "quick_complaint": "Make a Complaint",
        "ticket_id": "Ticket ID",
        "status": "Status",
        "summary": "Summary",
        "created": "Created",
        "tools": "Tools Used",
        "listen": "Listen to Response",
        "reply_mode": "How should Sahulat AI reply?",
        "reply_text": "💬 Text reply",
        "reply_voice": "🔊 Voice reply",
        "show_text": "Show text of the reply",
        "voice_generating": "Preparing voice reply...",
        "language": "Interface Language"
    },

    "Urdu": {
        "home": "ہوم",
        "support": "اے آئی سپورٹ",
        "voice": "وائس سپورٹ",
        "bookings": "میری بکنگز",
        "refunds": "رقم کی واپسی",
        "complaints": "شکایات",
        "reviews": "کسٹمر کی آراء",
        "ratings": "سروس ریٹنگز",
        "tickets": "سپورٹ ٹکٹس",
        "history": "گفتگو کی ہسٹری",
        "about": "سہولت کے بارے میں",
        "welcome": "سہولت اے آئی میں خوش آمدید!",
        "subtitle": "آپ کا دوستانہ اے آئی اسسٹنٹ مدد کے لیے حاضر ہے۔",
        "services": "ہماری سہولیات",
        "quick": "فوری سہولیات",
        "chat_title": "سہولت اے آئی سے بات کریں",
        "chat_placeholder": "اپنا پیغام یہاں لکھیں...",
        "send": "پیغام بھیجیں",
        "clear": "چیٹ صاف کریں",
        "voice_title": "وائس سپورٹ",
        "record": "اپنی آواز ریکارڈ کریں",
        "upload": "یا آڈیو فائل اپ لوڈ کریں",
        "transcribe": "آڈیو کو تحریر میں تبدیل کریں",
        "transcript": "اپنی تحریر دیکھیں اور درست کریں",
        "confirm": "تصدیق کریں اور بھیجیں",
        "booking_question": "اپنا بکنگ کا سوال لکھیں",
        "refund_question": "اپنے ریفنڈ کا مسئلہ بیان کریں",
        "complaint_question": "اپنی شکایت بیان کریں",
        "review_question": "اپنا ریویو لکھیں",
        "provider": "پرووائیڈر آئی ڈی",
        "check": "چیک کریں",
        "submit": "جمع کروائیں",
        "analyze": "تجزیہ کریں",
        "refresh": "تازہ کریں",
        "no_data": "کوئی ریکارڈ نہیں ملا۔",
        "thinking": "سہولت اے آئی جواب تیار کر رہا ہے...",
        "backend_error": "بیک اینڈ سے رابطہ نہیں ہو سکا۔",
        "backend_online": "بیک اینڈ منسلک ہے",
        "backend_offline": "بیک اینڈ آف لائن ہے",
        "response": "سہولت اے آئی کا جواب",
        "rating": "آپ کی ریٹنگ",
        "priority": "شکایت کی ترجیح",
        "normal": "عام",
        "high": "زیادہ",
        "urgent": "فوری",
        "about_text": "سہولت اے آئی ایک کثیر لسانی کسٹمر سپورٹ اسسٹنٹ ہے۔",
        "footer": "آسان اور بہتر ڈیجیٹل سپورٹ",
        "quick_booking": "بکنگ میں مدد",
        "quick_refund": "ریفنڈ میں مدد",
        "quick_complaint": "شکایت درج کروائیں",
        "ticket_id": "ٹکٹ نمبر",
        "status": "حیثیت",
        "summary": "خلاصہ",
        "created": "تاریخ",
        "tools": "استعمال شدہ ٹولز",
        "listen": "جواب سنیں",
        "reply_mode": "سہولت اے آئی کا جواب کیسے چاہیے؟",
        "reply_text": "💬 تحریری جواب",
        "reply_voice": "🔊 آواز میں جواب",
        "show_text": "جواب کی تحریر دیکھیں",
        "voice_generating": "آواز تیار ہو رہی ہے...",
        "language": "انٹرفیس کی زبان"
    },

    "Roman Urdu": {
        "home": "Home",
        "support": "AI Support",
        "voice": "Voice Support",
        "bookings": "Meri Bookings",
        "refunds": "Refund Support",
        "complaints": "Shikayaat",
        "reviews": "Customer Reviews",
        "ratings": "Provider Ratings",
        "tickets": "Support Tickets",
        "history": "Conversation History",
        "about": "Sahulat ke Baare Mein",
        "welcome": "Sahulat AI mein khush aamdeed!",
        "subtitle": "Aapka friendly AI assistant madad ke liye tayyar hai.",
        "services": "Hamari Services",
        "quick": "Quick Actions",
        "chat_title": "Sahulat AI se baat karein",
        "chat_placeholder": "Apna message yahan likhein...",
        "send": "Message Send Karein",
        "clear": "Chat Clear Karein",
        "voice_title": "Voice Support",
        "record": "Apni voice record karein",
        "upload": "Ya audio file upload karein",
        "transcribe": "Audio ko text mein convert karein",
        "transcript": "Apna transcript check aur edit karein",
        "confirm": "Confirm karein aur send karein",
        "booking_question": "Apna booking question likhein",
        "refund_question": "Apna refund issue batayein",
        "complaint_question": "Apni complaint batayein",
        "review_question": "Apna review likhein",
        "provider": "Provider ID",
        "check": "Check Karein",
        "submit": "Submit Karein",
        "analyze": "Analyze Karein",
        "refresh": "Refresh Karein",
        "no_data": "Koi record nahi mila.",
        "thinking": "Sahulat AI jawab tayyar kar raha hai...",
        "backend_error": "Backend se connection nahi ho saka.",
        "backend_online": "Backend Connected",
        "backend_offline": "Backend Offline",
        "response": "Sahulat AI ka Jawab",
        "rating": "Aapki Rating",
        "priority": "Complaint Priority",
        "normal": "Normal",
        "high": "High",
        "urgent": "Urgent",
        "about_text": "Sahulat AI aik multilingual customer support assistant hai.",
        "footer": "Smart Support, Made Simple",
        "quick_booking": "Booking Help",
        "quick_refund": "Refund Help",
        "quick_complaint": "Complaint Register Karein",
        "ticket_id": "Ticket ID",
        "status": "Status",
        "summary": "Summary",
        "created": "Created",
        "tools": "Tools Used",
        "listen": "Jawab Sunein",
        "reply_mode": "Sahulat AI ka jawab kaise chahiye?",
        "reply_text": "💬 Text mein jawab",
        "reply_voice": "🔊 Voice mein jawab",
        "show_text": "Jawab ka text dekhein",
        "voice_generating": "Voice tayyar ho rahi hai...",
        "language": "Interface Language"
    }
}

# ================= SESSION STATE =================

defaults = {
    "page": "Home",
    "language": "English",
    "messages": [],
    "transcript": "",
    "voice_response": "",
    "voice_edit": "",
    "voice_record_key": 0,
    "voice_audio_hash": "",
    "voice_edit_key": 0,
    "voice_upload_key": 0,
    "voice_reply_mode": "text",
    "voice_reply_audio": None,
    "voice_reply_key": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def t(key):
    return LANG[st.session_state.language].get(key, key)


def logo(size=80):
    """Sahulat logo: green badge, gold ring, white crescent, gold star, Urdu name."""
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 100 100" '
        'xmlns="http://www.w3.org/2000/svg" style="display:inline-block;">'
        '<circle cx="50" cy="50" r="47" fill="#01411C" stroke="#C9A227" stroke-width="3"/>'
        '<circle cx="50" cy="50" r="41" fill="none" stroke="#FFFFFF" stroke-opacity="0.35" stroke-width="1"/>'
        '<circle cx="46" cy="50" r="24" fill="#FFFFFF"/>'
        '<circle cx="56" cy="45" r="20" fill="#01411C"/>'
        '<polygon fill="#C9A227" points="68,28 69.88,33.41 75.61,33.53 71.04,36.99 '
        '72.70,42.47 68,39.2 63.30,42.47 64.96,36.99 60.39,33.53 66.12,33.41"/>'
        '<text x="50" y="90" text-anchor="middle" font-size="12" font-weight="700" '
        'fill="#C9A227" font-family="Noto Nastaliq Urdu, serif">سہولت</text>'
        '</svg>'
    )


# ================= THEME (PAKISTAN GREEN) =================
# Palette: Deep green #01411C | Mid green #0B6B33 | Soft green #E4F2E8
#          Paper white #FAFCFA | Gold accent #C9A227

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Merriweather:wght@700;900&family=Noto+Nastaliq+Urdu:wght@400;600;700&display=swap');

:root {
    --pk-green: #01411C;
    --pk-green-2: #0B6B33;
    --pk-green-soft: #E4F2E8;
    --pk-paper: #FAFCFA;
    --pk-gold: #C9A227;
    --pk-text: #12261A;
    --pk-muted: #5C6F62;
    --pk-border: #CFE3D6;
}

/* ---------- Base ---------- */
html, body, .stApp, [class*="css"] {
    font-family: 'Inter', 'Noto Nastaliq Urdu', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 100% 0%, #D9EEDF 0, transparent 35%),
        linear-gradient(180deg, #FAFCFA 0%, #EEF6F0 100%);
    color: var(--pk-text);
}

/* Flag-style stripe at very top */
.stApp::before {
    content: "";
    position: fixed;
    top: 0; left: 0; right: 0;
    height: 6px;
    background: linear-gradient(90deg,
        #FFFFFF 0%, #FFFFFF 12%,
        #01411C 12%, #01411C 100%);
    border-bottom: 2px solid var(--pk-gold);
    z-index: 999999;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2.2rem;
    max-width: 1450px;
}

/* ---------- Headings ---------- */
h1, h2, h3 {
    font-family: 'Merriweather', 'Noto Nastaliq Urdu', serif !important;
    color: var(--pk-green) !important;
}

.stApp h1 {
    border-bottom: 3px solid var(--pk-gold);
    padding-bottom: 10px;
    margin-bottom: 18px;
}

.section-title {
    font-family: 'Merriweather', 'Noto Nastaliq Urdu', serif;
    color: var(--pk-green);
    font-size: 22px;
    font-weight: 900;
    margin: 26px 0 14px;
    padding-left: 12px;
    border-left: 6px solid var(--pk-gold);
}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #01411C 0%, #06562A 60%, #0B6B33 100%);
    border-right: 4px solid var(--pk-gold);
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span {
    color: #FFFFFF !important;
    border: none;
}

section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.25);
}

.robot-brand {
    text-align: center;
    padding: 20px 14px;
    border-radius: 6px;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.35);
    border-top: 4px solid var(--pk-gold);
    color: white;
    margin-bottom: 20px;
}

.robot-brand h2 {
    color: #FFFFFF !important;
    margin: 6px 0 2px;
    font-size: 22px;
}

.robot-brand p {
    color: #D8EBDD !important;
    font-size: 12px;
    letter-spacing: 0.5px;
}

/* Sidebar nav buttons */
section[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,0.10);
    color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.28);
    border-radius: 6px;
    justify-content: flex-start;
    font-weight: 600;
    box-shadow: none;
    transition: all .2s ease;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background: #FFFFFF;
    color: var(--pk-green);
    border-color: var(--pk-gold);
    transform: translateX(3px);
}

section[data-testid="stSidebar"] .stButton > button p {
    color: inherit !important;
}

/* Sidebar selectbox must stay readable */
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
    background: #FFFFFF;
    border-radius: 6px;
}
section[data-testid="stSidebar"] div[data-baseweb="select"] span,
section[data-testid="stSidebar"] div[data-baseweb="select"] div {
    color: var(--pk-text) !important;
}

/* ---------- Hero ---------- */
.hero {
    position: relative;
    padding: 32px 34px;
    border-radius: 8px;
    background:
        radial-gradient(circle at 92% 18%, rgba(255,255,255,0.16) 0 46px, transparent 47px),
        radial-gradient(circle at 98% 12%, #0B6B33 0 40px, transparent 41px),
        linear-gradient(110deg, #01411C, #0B6B33);
    color: white;
    margin-bottom: 20px;
    border-bottom: 5px solid var(--pk-gold);
    box-shadow: 0 10px 26px rgba(1, 65, 28, 0.25);
}

.hero h1 {
    color: #FFFFFF !important;
    font-size: 36px;
    border-bottom: none !important;
    margin-bottom: 6px;
}

.hero p {
    color: #E4F2E8;
    font-size: 16px;
}

.robot {
    font-size: 100px;
    text-align: center;
}

/* ---------- Service cards ---------- */
.service-card {
    background: #FFFFFF;
    border: 1px solid var(--pk-border);
    border-radius: 6px;
    padding: 20px;
    min-height: 135px;
    box-shadow: 0 4px 14px rgba(1, 65, 28, 0.08);
    margin-bottom: 10px;
    transition: all .25s ease;
}

.service-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 26px rgba(1, 65, 28, 0.18);
}

.service-card h3 {
    color: var(--pk-green) !important;
    font-size: 17px;
}

.service-card p {
    color: var(--pk-muted);
    font-size: 13px;
}

.purple-card { border-top: 5px solid #01411C; }
.green-card  { border-top: 5px solid #0B6B33; }
.pink-card   { border-top: 5px solid #C9A227; }

/* ---------- Buttons (main area) ---------- */
.stButton > button,
.stDownloadButton > button {
    border-radius: 6px;
    background: linear-gradient(90deg, #01411C, #0B6B33);
    color: #FFFFFF;
    border: 0;
    border-bottom: 3px solid var(--pk-gold);
    font-weight: 700;
    min-height: 42px;
    box-shadow: 0 3px 10px rgba(1, 65, 28, 0.22);
    transition: all .2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(90deg, #0B6B33, #138A42);
    color: #FFFFFF;
    transform: translateY(-2px);
    box-shadow: 0 8px 18px rgba(1, 65, 28, 0.30);
}

/* ---------- Inputs ---------- */
.stTextInput input,
.stTextArea textarea,
div[data-baseweb="select"] > div {
    border-radius: 6px !important;
    border: 1.5px solid #9FC7AC !important;
    background: #FFFFFF !important;
    color: var(--pk-text);
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: var(--pk-green) !important;
    box-shadow: 0 0 0 2px rgba(11, 107, 51, 0.20) !important;
}

div[data-testid="stChatInput"] {
    border: 2px solid var(--pk-green-2);
    border-radius: 8px;
    background: #FFFFFF;
}

/* ---------- Chat / metric / expander ---------- */
div[data-testid="stChatMessage"] {
    background: #FFFFFF;
    border: 1px solid var(--pk-border);
    border-left: 5px solid var(--pk-green);
    border-radius: 6px;
    padding: 12px;
    box-shadow: 0 2px 8px rgba(1, 65, 28, 0.06);
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid var(--pk-border);
    border-top: 4px solid var(--pk-green);
    border-radius: 6px;
    padding: 14px;
}

details {
    background: #FFFFFF;
    border: 1px solid var(--pk-border) !important;
    border-radius: 6px !important;
}

details summary {
    font-weight: 600;
    color: var(--pk-green);
}

/* ---------- Info box ---------- */
.info-box {
    padding: 16px 18px;
    border-radius: 6px;
    background: var(--pk-green-soft);
    border: 1px solid var(--pk-border);
    border-left: 6px solid var(--pk-green);
    color: var(--pk-text);
    margin: 12px 0;
    line-height: 1.8;
}

/* ---------- Footer ---------- */
.footer {
    text-align: center;
    color: #FFFFFF;
    background: linear-gradient(90deg, #01411C, #0B6B33);
    border-top: 4px solid var(--pk-gold);
    border-radius: 6px;
    padding: 16px;
    margin-top: 30px;
    font-size: 13px;
    letter-spacing: 0.4px;
}

#MainMenu, footer[data-testid="stFooter"] { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ================= BACKEND FUNCTIONS =================

def call_chat(message):

    payload = {
        "message": message,
        "customer_id": CUSTOMER_ID,
        "language": {
            "English": "english",
            "Urdu": "urdu",
            "Roman Urdu": "roman urdu"
        }[st.session_state.language]
    }

    try:
        with st.spinner(t("thinking")):
            response = requests.post(
                f"{API_URL}/chat",
                json=payload,
                timeout=90
            )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"{t('backend_error')} {error}")
        return None


def send_message(message):

    if not message.strip():
        return

    result = call_chat(message)

    if result:
        answer = result.get("response", "")

        st.session_state.messages.append(
            {"role": "user", "content": message}
        )

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

        return result


def get_data(endpoint):

    try:
        response = requests.get(
            f"{API_URL}/{endpoint}",
            timeout=20
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(str(error))
        return None


# UPDATED: SEND SELECTED INTERFACE LANGUAGE TO BACKEND
def transcribe_audio(audio_file):

    try:
        files = {
            "audio": (
                audio_file.name,
                audio_file.getvalue(),
                audio_file.type or "application/octet-stream"
            )
        }

        data = {
            "language": st.session_state.language
        }

        response = requests.post(
            f"{API_URL}/voice",
            files=files,
            data=data,
            timeout=120
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Voice error: {error}")
        return None


def speak_response(text):

    try:
        language_code = {
            "English": "en",
            "Urdu": "ur",
            "Roman Urdu": "ur"
        }[st.session_state.language]

        audio = BytesIO()

        gTTS(
            text=text,
            lang=language_code
        ).write_to_fp(audio)

        audio.seek(0)
        st.audio(audio, format="audio/mp3")

    except Exception as error:
        st.error(str(error))


def get_reply_audio(text):
    """Generate (and cache) mp3 bytes for the voice reply."""

    cache_key = hashlib.md5(
        (st.session_state.language + text).encode("utf-8")
    ).hexdigest()

    if st.session_state.voice_reply_key != cache_key:

        try:
            language_code = {
                "English": "en",
                "Urdu": "ur",
                "Roman Urdu": "ur"
            }[st.session_state.language]

            audio = BytesIO()

            with st.spinner(t("voice_generating")):
                gTTS(
                    text=text,
                    lang=language_code
                ).write_to_fp(audio)

            st.session_state.voice_reply_audio = audio.getvalue()
            st.session_state.voice_reply_key = cache_key

        except Exception as error:
            st.error(str(error))
            return None

    return st.session_state.voice_reply_audio


def render_chat():

    for message in st.session_state.messages:

        avatar = "🌙" if message["role"] == "assistant" else "👤"

        with st.chat_message(message["role"], avatar=avatar):
            st.write(message["content"])


def show_response(result):

    if result:

        st.markdown(f"### 🌙 {t('response')}")
        st.write(result.get("response", ""))

        if result.get("ticket_id"):
            st.success(
                f"{t('ticket_id')}: {result['ticket_id']}"
            )

        if result.get("tools"):

            with st.expander(t("tools")):
                st.json(result["tools"])


# ================= SIDEBAR =================

with st.sidebar:

    st.markdown(f"""
    <div class="robot-brand">
        <div>{logo(84)}</div>
        <h2>Sahulat AI</h2>
        <p>Your Smart Support Companion</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"### 🌐 {t('language')}")

    new_language = st.selectbox(
        "Language",
        ["English", "Urdu", "Roman Urdu"],
        index=["English", "Urdu", "Roman Urdu"].index(
            st.session_state.language
        ),
        key="language_selector"
    )

    if new_language != st.session_state.language:

        st.session_state.language = new_language
        st.rerun()

    st.divider()

    pages = [
        ("🏠", "home", "Home"),
        ("💬", "support", "AI Support"),
        ("🎙️", "voice", "Voice Support"),
        ("📅", "bookings", "My Bookings"),
        ("💸", "refunds", "Refund Support"),
        ("📝", "complaints", "Complaints"),
        ("⭐", "reviews", "Customer Reviews"),
        ("🏆", "ratings", "Provider Ratings"),
        ("🎫", "tickets", "Support Tickets"),
        ("📚", "history", "Conversation History"),
        ("ℹ️", "about", "About Sahulat")
    ]

    for icon, key, page_name in pages:

        if st.button(
            f"{icon} {t(key)}",
            key=f"nav_{key}",
            use_container_width=True
        ):

            st.session_state.page = page_name
            st.rerun()

    st.divider()

    try:
        online = requests.get(
            f"{API_URL}/health",
            timeout=3
        ).status_code == 200

    except requests.RequestException:
        online = False

    if online:
        st.success(f"🟢 {t('backend_online')}")
    else:
        st.error(f"🔴 {t('backend_offline')}")


# ================= HOME =================

page = st.session_state.page

if page == "Home":

    left, right = st.columns([2, 1])

    with left:

        st.markdown(f"""
        <div class="hero">
            <h1>{t('welcome')}</h1>
            <p>{t('subtitle')}</p>
            <p>🇵🇰 Smart • Simple • Friendly</p>
        </div>
        """, unsafe_allow_html=True)

    with right:

        st.markdown(f"""
        <div class="hero" style="text-align:center;">
            {logo(140)}
        </div>
        """, unsafe_allow_html=True)

    st.markdown(
        f'<div class="section-title">{t("services")}</div>',
        unsafe_allow_html=True
    )

    service_data = [
        ("💬", "support", "AI Support", "purple-card"),
        ("🎙️", "voice", "Voice Support", "green-card"),
        ("📅", "bookings", "My Bookings", "pink-card"),
        ("💸", "refunds", "Refund Support", "purple-card"),
        ("📝", "complaints", "Complaints", "green-card"),
        ("⭐", "reviews", "Customer Reviews", "pink-card")
    ]

    cols = st.columns(3)

    for i, (icon, key, page_name, css) in enumerate(service_data):

        with cols[i % 3]:

            st.markdown(
                f"""
                <div class="service-card {css}">
                    <h3>{icon} {t(key)}</h3>
                    <p>{t('subtitle')}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                f"Open {t(key)} →",
                key=f"open_{key}",
                use_container_width=True
            ):

                st.session_state.page = page_name
                st.rerun()

    st.markdown(f"### ⚡ {t('quick')}")

    a, b, c = st.columns(3)

    with a:

        if st.button(
            t("quick_booking"),
            use_container_width=True
        ):

            st.session_state.page = "My Bookings"
            st.rerun()

    with b:

        if st.button(
            t("quick_refund"),
            use_container_width=True
        ):

            st.session_state.page = "Refund Support"
            st.rerun()

    with c:

        if st.button(
            t("quick_complaint"),
            use_container_width=True
        ):

            st.session_state.page = "Complaints"
            st.rerun()


# ================= AI SUPPORT =================

elif page == "AI Support":

    st.title(f"💬 {t('chat_title')}")

    if st.button(f"🗑️ {t('clear')}"):

        st.session_state.messages = []
        st.rerun()

    render_chat()

    prompt = st.chat_input(t("chat_placeholder"))

    if prompt:

        result = send_message(prompt)

        if result:
            st.rerun()

    if st.session_state.messages:

        last = st.session_state.messages[-1]

        if last["role"] == "assistant":

            if st.button(f"🔊 {t('listen')}"):
                speak_response(last["content"])


# ================= VOICE SUPPORT =================

elif page == "Voice Support":

    st.title(f"🎙️ {t('voice_title')}")

    st.markdown(f"""
    <div class="info-box">
        1. {t('record')}<br>
        2. {t('transcribe')}<br>
        3. {t('transcript')}<br>
        4. {t('confirm')}
    </div>
    """, unsafe_allow_html=True)

    # RECORD AUDIO
    audio_recording = None

    if hasattr(st, "audio_input"):

        audio_recording = st.audio_input(
            t("record"),
            key=f"voice_record_{st.session_state.voice_record_key}"
        )

    else:

        st.warning(
            "Audio recording requires a newer Streamlit version."
        )

    # UPLOAD AUDIO
    uploaded_audio = st.file_uploader(
        t("upload"),
        type=["wav", "mp3", "m4a", "ogg"],
        key=f"voice_upload_{st.session_state.voice_upload_key}"
    )

    # SELECT AUDIO
    selected_audio = (
        audio_recording
        if audio_recording is not None
        else uploaded_audio
    )

    if selected_audio is not None:

        audio_bytes = selected_audio.getvalue()

        current_hash = hashlib.sha256(
            audio_bytes
        ).hexdigest()

        # CLEAR OLD TRANSCRIPT WHEN NEW AUDIO IS SELECTED
        if current_hash != st.session_state.voice_audio_hash:

            st.session_state.voice_audio_hash = current_hash
            st.session_state.transcript = ""
            st.session_state.voice_edit = ""
            st.session_state.voice_response = ""

            st.session_state.voice_edit_key += 1

        st.audio(audio_bytes)

        # TRANSCRIBE NEW AUDIO
        if st.button(
            f"🔄 {t('transcribe')}",
            key="transcribe_voice"
        ):

            st.session_state.transcript = ""
            st.session_state.voice_edit = ""

            result = transcribe_audio(selected_audio)

            if result:

                new_transcript = result.get(
                    "transcript", ""
                ).strip()

                if new_transcript:

                    st.session_state.transcript = new_transcript
                    st.session_state.voice_edit = new_transcript
                    st.session_state.voice_edit_key += 1

                    st.success(
                        "New voice transcription completed!"
                    )

                    st.rerun()

                else:

                    st.warning(
                        "No speech detected. Please record again."
                    )

    else:

        st.info(
            "Record a new voice or upload an audio file."
        )

    # SHOW CURRENT TRANSCRIPT
    edited = None

    if st.session_state.transcript:

        edited = st.text_area(
            t("transcript"),
            value=st.session_state.transcript,
            key=f"voice_edit_{st.session_state.voice_edit_key}",
            height=130
        )

    # REPLY MODE OPTION (VOICE OR TEXT)
    if st.session_state.transcript or st.session_state.voice_response:

        st.radio(
            t("reply_mode"),
            ["text", "voice"],
            format_func=lambda x: t("reply_text") if x == "text" else t("reply_voice"),
            key="voice_reply_mode",
            horizontal=True
        )

    # CONFIRM AND SEND
    if st.session_state.transcript:

        if st.button(
            f"✅ {t('confirm')}",
            key="confirm_voice"
        ):

            if edited and edited.strip():

                result = send_message(
                    edited.strip()
                )

                if result:

                    st.session_state.voice_response = result.get(
                        "response", ""
                    )

                    # CLEAR PREVIOUS TRANSCRIPT
                    st.session_state.transcript = ""
                    st.session_state.voice_edit = ""

                    # RESET RECORDING + UPLOAD WIDGETS
                    st.session_state.voice_record_key += 1
                    st.session_state.voice_upload_key += 1
                    st.session_state.voice_audio_hash = ""

                    st.rerun()

            else:

                st.warning(
                    "Please enter or correct your transcript."
                )

    # AI RESPONSE (TEXT OR VOICE, AS SELECTED)
    if st.session_state.voice_response:

        if st.session_state.voice_reply_mode == "voice":

            st.markdown(f"### 🌙 {t('response')}")

            reply_audio = get_reply_audio(
                st.session_state.voice_response
            )

            if reply_audio:
                st.audio(reply_audio, format="audio/mp3")

            with st.expander(t("show_text")):
                st.write(st.session_state.voice_response)

        else:

            show_response({
                "response": st.session_state.voice_response
            })


# ================= BOOKINGS =================

elif page == "My Bookings":

    st.title(f"📅 {t('bookings')}")

    booking_id = st.text_input(
        t("booking_question"),
        placeholder="Enter your booking ID"
    )

    if st.button(t("check")):

        if booking_id.strip():

            result = send_message(
                f"Please check the status and details of booking {booking_id.strip()}."
            )

            show_response(result)

        else:

            st.warning(t("booking_question"))


# ================= REFUNDS =================

elif page == "Refund Support":

    st.title(f"💸 {t('refunds')}")

    question = st.text_area(
        t("refund_question")
    )

    if st.button(t("submit")):

        if question.strip():

            result = send_message(
                "I need refund support. " + question
            )

            show_response(result)

        else:

            st.warning(t("refund_question"))

    if st.button("📄 " + t("check")):

        result = send_message(
            "Please explain the official Sahulat refund policy."
        )

        show_response(result)


# ================= COMPLAINTS =================

elif page == "Complaints":

    st.title(f"📝 {t('complaints')}")

    complaint = st.text_area(
        t("complaint_question")
    )

    priority = st.selectbox(
        t("priority"),
        [
            t("normal"),
            t("high"),
            t("urgent")
        ]
    )

    if st.button(t("submit")):

        if complaint.strip():

            result = send_message(
                f"Please register this complaint. Priority: {priority}. Details: {complaint}"
            )

            show_response(result)

        else:

            st.warning(t("complaint_question"))


# ================= REVIEWS =================

elif page == "Customer Reviews":

    st.title(f"⭐ {t('reviews')}")

    review = st.text_area(
        t("review_question")
    )

    rating = st.slider(
        t("rating"),
        1,
        5,
        5
    )

    if st.button(t("analyze")):

        if review.strip():

            result = send_message(
                f"Review: {review}. Customer rating: {rating}/5. Please analyze this review."
            )

            show_response(result)

        else:

            st.warning(t("review_question"))


# ================= PROVIDER RATINGS =================

elif page == "Provider Ratings":

    st.title(f"🏆 {t('ratings')}")

    provider_id = st.text_input(
        t("provider")
    )

    if st.button(t("check")):

        if provider_id.strip():

            result = send_message(
                f"Find the provider rating and customer feedback for provider {provider_id}."
            )

            show_response(result)

        else:

            st.warning(t("provider"))


# ================= SUPPORT TICKETS =================

elif page == "Support Tickets":

    st.title(f"🎫 {t('tickets')}")

    if st.button(t("refresh")):
        st.rerun()

    result = get_data("tickets")

    if result is not None:

        tickets = result.get("tickets", [])

        if tickets:

            for ticket in tickets:

                with st.expander(
                    ticket.get("ticket_id", t("tickets"))
                ):

                    st.write(
                        f"**{t('priority')}:** {ticket.get('priority', '')}"
                    )

                    st.write(
                        f"**{t('status')}:** {ticket.get('status', '')}"
                    )

                    st.write(
                        f"**{t('summary')}:** {ticket.get('summary', '')}"
                    )

                    st.write(
                        f"**{t('created')}:** {ticket.get('created_at', '')}"
                    )

        else:

            st.info(t("no_data"))


# ================= HISTORY =================

elif page == "Conversation History":

    st.title(f"📚 {t('history')}")

    if st.button(t("refresh")):
        st.rerun()

    result = get_data("history?limit=50")

    if result is not None:

        history = result.get("history", [])

        if history:

            for item in history:

                with st.expander(
                    item.get("created_at", "Conversation")
                ):

                    st.markdown("**User:**")

                    st.write(
                        item.get("user_message", "")
                    )

                    st.markdown("**Sahulat AI:**")

                    st.write(
                        item.get("assistant_response", "")
                    )

        else:

            st.info(t("no_data"))


# ================= ABOUT =================

elif page == "About Sahulat":

    st.title(f"ℹ️ {t('about')}")

    st.markdown(f"""
    <div class="hero">
        <div style="text-align:center;">{logo(120)}</div>
        <h1>Sahulat AI</h1>
        <p>{t('about_text')}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    ### ✨ {t('services')}

    - 💬 {t('support')}
    - 🎙️ {t('voice')}
    - 📅 {t('bookings')}
    - 💸 {t('refunds')}
    - 📝 {t('complaints')}
    - ⭐ {t('reviews')}
    - 🎫 {t('tickets')}
    - 📚 {t('history')}
    """)


# ================= FOOTER =================

st.markdown(
    f'<div class="footer">🇵🇰 Sahulat AI | {t("footer")}</div>',
    unsafe_allow_html=True
)
