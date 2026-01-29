import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime, timedelta
import hashlib
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import secrets
import time

# ========== CONFIGURATION ==========
st.set_page_config(
    page_title="World Clock & Time Tools",
    page_icon="⏰",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ========== STYLES ==========
st.markdown("""<style>/* same CSS as before */</style>""", unsafe_allow_html=True)

# ========== ENCRYPTION SYSTEM ==========
class SecureMessenger:
    def __init__(self, password):
        salt = b"secure_chat_salt_12345"
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        self.cipher = Fernet(key)

    def encrypt(self, message):
        encrypted = self.cipher.encrypt(message.encode())
        return base64.urlsafe_b64encode(encrypted).decode()

    def decrypt(self, encrypted_message):
        decoded = base64.urlsafe_b64decode(encrypted_message.encode())
        decrypted = self.cipher.decrypt(decoded)
        return decrypted.decode()

    def generate_session_key(self):
        return secrets.token_urlsafe(24)

# ========== SECRET CHECK ==========
def check_secret_date(input_date, input_time):
    user_input = f"{input_date.strip()} {input_time.strip()}".lower()
    secret_patterns = [
        "1 nov 2004 13:11:11",
        "1 november 2004 13:11:11",
        "2004-11-01 13:11:11",
        "01/11/2004 13:11:11",
        "1 nov 2004 13:11",
    ]
    return any(p in user_input for p in secret_patterns) or "13:11" in user_input

# ========== VIDEO CALL ==========
def embed_video_call(session_key, username):
    clean_username = "".join(c for c in username if c.isalnum())
    room_hash = hashlib.sha256(session_key.encode()).hexdigest()[:8]
    room_name = f"SecretRoom_{room_hash}_{clean_username}"

    return f"""
    <iframe src="https://meet.jit.si/{room_name}"
            style="width:100%; height:500px; border:none;"
            allow="camera; microphone; display-capture"></iframe>
    """

# ========== SESSION STATE ==========
def init_session_state():
    defaults = {
        "logged_in": False,
        "username": "",
        "messages": [],
        "messenger": None,
        "session_key": "",
        "secret_activated": False
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

# ========== MAIN ==========
def main():
    init_session_state()

    st.title("⏰ World Clock & Time Tools")
    st.markdown("---")

    # Live time
    now = datetime.now()
    st.markdown(f"<h1 style='text-align:center'>{now.strftime('%H:%M:%S')}</h1>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align:center'>{now.strftime('%d %B %Y')}</p>", unsafe_allow_html=True)

    # Manual trigger
    st.subheader("📅 Manual Time Entry Tool")
    manual_date = st.text_input("Enter Date")
    manual_time = st.text_input("Enter Time")

    if st.button("🔍 Check Time"):
        if check_secret_date(manual_date, manual_time):
            st.session_state.secret_activated = True
            st.success("✅ Secret date recognized! Hidden portal unlocked.")
            st.balloons()
        else:
            st.info("Normal time lookup complete.")

    # ========== SECRET PORTAL ==========
    if st.session_state.secret_activated:
        with st.expander("🔐 Hidden Chat Portal", expanded=True):
            tab1, tab2, tab3 = st.tabs(["Login", "Chat", "Video Call"])

            # LOGIN
            with tab1:
                username = st.text_input("Username", key="login_user")
                password = st.text_input("Password", type="password", key="login_pass")

                valid_users = {
                    "akhil": "admin123",
                    "tryam": "password123",
                    "sm": "sm123",
                    "lol": "guest123"
                }

                if st.button("🚪 Enter Secure Chat"):
                    if username in valid_users and password == valid_users[username]:
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.session_state.messenger = SecureMessenger(password)
                        st.session_state.session_key = st.session_state.messenger.generate_session_key()
                        st.success("Login successful")
                        st.rerun()
                    else:
                        st.error("Invalid credentials")

            # CHAT
            if st.session_state.logged_in:
                with tab2:
                    st.subheader(f"💬 Secure Chat: {st.session_state.username}")

                    for msg in st.session_state.messages[-20:]:
                        st.markdown(f"**{msg['user']}** [{msg['time']}]: {msg['text']}")

                    new_msg = st.text_input("Message", key="chat_msg")

                    if st.button("Send"):
                        encrypted = st.session_state.messenger.encrypt(new_msg)
                        st.session_state.messages.append({
                            "user": st.session_state.username,
                            "text": new_msg,
                            "encrypted": encrypted,
                            "time": datetime.now().strftime("%H:%M:%S")
                        })
                        st.rerun()

                # VIDEO
                with tab3:
                    components.html(
                        embed_video_call(
                            st.session_state.session_key,
                            st.session_state.username
                        ),
                        height=520
                    )

                # LOGOUT
                if st.button("🚪 Logout"):
                    st.session_state.clear()
                    st.rerun()

    # ========== TIME TOOLS (FIXED) ==========
    with st.expander("🛠️ Time Conversion Tools"):
        hours = st.number_input("Hours to add", 0, 48, 2)
        minutes = st.number_input("Minutes to add", 0, 59, 30)

        if st.button("Calculate New Time"):
            new_time = datetime.now() + timedelta(hours=hours, minutes=minutes)
            st.success(f"New time: {new_time.strftime('%H:%M:%S')}")

# RUN
if __name__ == "__main__":
    main()
