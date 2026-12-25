
import streamlit as st
import pandas as pd
import csv
from datetime import datetime
from pathlib import Path

from chatbot import generate_response, is_exit_command

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="ChatSphere Assistant",
    page_icon="🤖",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
HISTORY_FILE = BASE_DIR / "chat_history.csv"

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0B1120;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background-color: #111C30;
}

.main-title {
    font-size: 36px;
    font-weight: 800;
    color: white;
}

.subtitle {
    color: #94A3B8;
    font-size: 14px;
}

.bot-card {
    background: #17263D;
    border: 1px solid #263B59;
    border-radius: 12px;
    padding: 18px;
    margin-bottom: 15px;
}

.status {
    color: #4ADE80;
    font-weight: bold;
}

div[data-testid="stChatMessage"] {
    background-color: #17263D;
    border-radius: 12px;
    border: 1px solid #263B59;
    padding: 12px;
}

.stButton button {
    border-radius: 9px;
    font-weight: 600;
}

hr {
    border-color: #263B59;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_ended" not in st.session_state:
    st.session_state.chat_ended = False


# ==========================================
# SAVE CHAT HISTORY
# ==========================================

def save_message(role, message):

    file_exists = (
        HISTORY_FILE.exists()
        and HISTORY_FILE.stat().st_size > 0
    )

    with open(
        HISTORY_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Date and Time",
                "Role",
                "Message"
            ])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            role,
            message
        ])


# ==========================================
# ADD MESSAGE
# ==========================================

def add_message(role, content):

    st.session_state.messages.append({
        "role": role,
        "content": content
    })

    save_message(role, content)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## 🤖 ChatSphere")

    st.caption("Your Interactive Support Assistant")

    st.divider()

    st.markdown("### 🟢 Assistant Status")

    st.markdown(
        '<p class="status">● Online and Ready</p>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("### 💡 Suggested Topics")

    topics = [
        "Business hours",
        "Project submission",
        "Certificates",
        "Internship information",
        "Contact support"
    ]

    for topic in topics:
        st.markdown(f"• {topic}")

    st.divider()

    st.markdown("### 📊 Chat Statistics")

    st.metric(
        "Total Messages",
        len(st.session_state.messages)
    )

    st.divider()

    if st.button("🗑️ Clear Conversation", use_container_width=True):

        st.session_state.messages = []
        st.session_state.chat_ended = False
        st.rerun()

    if st.button("🚪 End Chat", use_container_width=True):

        if not st.session_state.chat_ended:

            add_message(
                "assistant",
                "Goodbye! Thank you for chatting with ChatSphere. Have a great day!"
            )

            st.session_state.chat_ended = True

        st.rerun()


# ==========================================
# MAIN HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🤖 ChatSphere Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">A smart rule-based conversational '
    'assistant for customer support and FAQs.</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# WELCOME MESSAGE
# ==========================================

if not st.session_state.messages:

    st.markdown(
        """
        <div class="bot-card">
            <h3>👋 Hello! Welcome to ChatSphere.</h3>
            <p>I am your virtual support assistant.</p>
            <p>Ask me anything about:</p>
            <ul>
                <li>Business hours</li>
                <li>Internship project submission</li>
                <li>Certificate information</li>
                <li>Internship details</li>
                <li>Customer support</li>
            </ul>
            <p>How can I help you today?</p>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    avatar = "👤" if message["role"] == "user" else "🤖"

    with st.chat_message(
        message["role"],
        avatar=avatar
    ):

        st.markdown(message["content"])


# ==========================================
# SUGGESTED QUESTIONS
# ==========================================

if not st.session_state.messages and not st.session_state.chat_ended:

    st.markdown("### ✨ Try asking")

    suggestions = [
        "What are your business hours?",
        "How do I submit my project?",
        "When will I receive my certificate?",
        "Tell me about internships."
    ]

    columns = st.columns(2)

    for index, question in enumerate(suggestions):

        with columns[index % 2]:

            if st.button(
                question,
                key=f"suggestion_{index}",
                use_container_width=True
            ):

                add_message("user", question)

                answer = generate_response(question)

                add_message("assistant", answer)

                st.rerun()


# ==========================================
# CHAT INPUT
# ==========================================

if not st.session_state.chat_ended:

    user_input = st.chat_input(
        "Type your message here..."
    )

    if user_input:

        add_message("user", user_input)

        if is_exit_command(user_input):

            response = generate_response(user_input)

            add_message("assistant", response)

            st.session_state.chat_ended = True

        else:

            response = generate_response(user_input)

            add_message("assistant", response)

        st.rerun()

else:

    st.info(
        "This conversation has ended. "
        "Click Clear Conversation to start again."
    )


# ==========================================
# CHAT HISTORY DOWNLOAD
# ==========================================

st.divider()

if HISTORY_FILE.exists():

    try:

        history_df = pd.read_csv(HISTORY_FILE)

        st.download_button(
            "⬇️ Download Chat History",
            data=history_df.to_csv(index=False).encode("utf-8"),
            file_name="chat_history.csv",
            mime="text/csv"
        )

    except Exception:
        st.warning("Unable to load chat history.")


# ==========================================
# FOOTER
# ==========================================

st.markdown(
    """
    <center style="color:#94A3B8;">
        ChatSphere | Rule-Based Interactive Assistant<br>
        Built with Python, Regex, JSON and Streamlit
    </center>
    """,
    unsafe_allow_html=True
)
