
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
    page_icon="🤖",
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
    "voice_edit_key": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def t(key):
    return LANG[st.session_state.language].get(key, key)


# ================= THEME =================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Nastaliq+Urdu&display=swap');

.stApp {
    background: linear-gradient(135deg,#F7F3FF,#FDF8FC,#F0FFF8);
    color: #35244E;
}

.block-container {
    padding-top: 1.5rem;
    max-width: 1450px;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#EDE4FF,#FCEFFA,#E7FFF3);
}

.robot-brand {
    text-align:center;
    padding:20px;
    border-radius:22px;
    background:linear-gradient(130deg,#7650C7,#A17CE2);
    color:white;
    margin-bottom:20px;
}

.robot-brand h2 {
    color:white;
    margin:5px 0;
}

.robot-brand p {
    color:#F4ECFF;
    font-size:13px;
}

.hero {
    padding:30px;
    border-radius:25px;
    background:linear-gradient(110deg,#59349D,#916BCB);
    color:white;
    margin-bottom:20px;
    box-shadow:0 9px 25px #6042A322;
}

.hero h1 {
    color:white;
    font-size:38px;
}

.hero p {
    color:#F4EDFF;
    font-size:16px;
}

.robot {
    font-size:100px;
    text-align:center;
}

.section-title {
    color:#56368E;
    font-size:23px;
    font-weight:800;
    margin:20px 0 12px;
}

.service-card {
    background:white;
    border:1px solid #E9DDF7;
    border-radius:19px;
    padding:19px;
    min-height:135px;
    box-shadow:0 5px 16px #6042A310;
    margin-bottom:10px;
}

.service-card h3 {
    color:#56368E;
    font-size:18px;
}

.service-card p {
    color:#766B85;
    font-size:13px;
}

.purple-card {border-top:5px solid #9874DF;}
.green-card {border-top:5px solid #6BD5A7;}
.pink-card {border-top:5px solid #F0A4CC;}

.stButton > button {
    border-radius:13px;
    background:#7650C7;
    color:white;
    border:0;
    font-weight:700;
    min-height:40px;
}

.stButton > button:hover {
    background:#57358F;
    color:white;
}

.stTextInput input, .stTextArea textarea {
    border-radius:12px;
    border:1px solid #DCCEF0;
    background:white;
}

div[data-testid="stChatMessage"] {
    background:white;
    border:1px solid #E9DDF7;
    border-radius:16px;
    padding:12px;
}

div[data-testid="stMetric"] {
    background:white;
    border:1px solid #E9DDF7;
    border-radius:16px;
    padding:14px;
}

.info-box {
    padding:16px;
    border-radius:15px;
    background:#F0E9FF;
    border-left:5px solid #8B68D0;
    margin:12px 0;
}

.footer {
    text-align:center;
    color:#9588A9;
    padding:20px;
    font-size:12px;
}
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


def render_chat():

    for message in st.session_state.messages:

        avatar = "🤖" if message["role"] == "assistant" else "👤"

        with st.chat_message(message["role"], avatar=avatar):
            st.write(message["content"])


def show_response(result):

    if result:

        st.markdown(f"### 🤖 {t('response')}")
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

    st.markdown("""
    <div class="robot-brand">
        <div style="font-size:55px;">🤖</div>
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
            <p>💜 Smart • Simple • Friendly</p>
        </div>
        """, unsafe_allow_html=True)

    with right:

        st.markdown("""
        <div class="hero">
            <div class="robot">🤖</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(
        f'<div class="section-title">✨ {t("services")}</div>',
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
        key="voice_upload"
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
    if st.session_state.transcript:

        edited = st.text_area(
            t("transcript"),
            value=st.session_state.transcript,
            key=f"voice_edit_{st.session_state.voice_edit_key}",
            height=130
        )

        # CONFIRM AND SEND
        if st.button(
            f"✅ {t('confirm')}",
            key="confirm_voice"
        ):

            if edited.strip():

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

                    # RESET RECORDING WIDGET
                    st.session_state.voice_record_key += 1
                    st.session_state.voice_audio_hash = ""

                    st.rerun()

            else:

                st.warning(
                    "Please enter or correct your transcript."
                )

    # AI RESPONSE
    if st.session_state.voice_response:

        show_response({
            "response": st.session_state.voice_response
        })

        if st.button(
            f"🔊 {t('listen')}",
            key="listen_voice_response"
        ):

            speak_response(
                st.session_state.voice_response
            )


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

    st.title(f"🤖 {t('about')}")

    st.markdown(f"""
    <div class="hero">
        <div class="robot">🤖</div>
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
    f'<div class="footer">🤖 Sahulat AI | {t("footer")} 💜</div>',
    unsafe_allow_html=True
)
