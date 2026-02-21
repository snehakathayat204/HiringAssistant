"""
app.py — TalentScout Hiring Assistant
Streamlit frontend powered by LangChain + Grok (xAI).
"""

import json
import streamlit as st

from chatbot import TalentScoutChatbot
from chatbot import TalentScoutChatbot
from data_handler import save_candidate, load_all_candidates
from utils import detect_exit, get_avatar, build_candidate_display

# ─────────────────────────────────────────────────────────────────────────────
# Page Configuration
# ─────────────────────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="TalentScout — Hiring Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# Custom CSS
# ─────────────────────────────────────────────────────────────────────────────

st.markdown(
    """
    <style>
    /* ── Import Font ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    * { font-family: 'Inter', sans-serif; }

    /* ── Global Dark Background ── */
    .stApp {
        background: linear-gradient(135deg, #0d1117 0%, #161b22 50%, #0d1117 100%);
        color: #e6edf3;
    }

    /* ── Hide Streamlit default elements ── */
    #MainMenu, footer, header { visibility: hidden; }

    /* ── Hero Banner ── */
    .hero-banner {
        background: linear-gradient(135deg, #111520 0%, #1a1f35 100%);
        border-radius: 16px;
        padding: 28px 36px;
        margin-bottom: 24px;
        display: flex;
        align-items: center;
        gap: 20px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
        border: 1px solid rgba(255,255,255,0.04);
    }
    .hero-logo {
        font-size: 52px;
        line-height: 1;
    }
    .hero-title {
        font-size: 28px;
        font-weight: 700;
        color: #ffffff;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero-subtitle {
        font-size: 14px;
        color: rgba(255,255,255,0.7);
        margin: 4px 0 0 0;
        font-weight: 400;
    }
    .hero-badge {
        margin-left: auto;
        background: rgba(255,255,255,0.12);
        border: 1px solid rgba(255,255,255,0.2);
        border-radius: 20px;
        padding: 6px 16px;
        font-size: 12px;
        color: #ffffff;
        font-weight: 500;
        white-space: nowrap;
    }

    /* ── Chat container ── */
    .chat-container {
        background: rgba(22, 27, 34, 0.8);
        border-radius: 16px;
        border: 1px solid rgba(255,255,255,0.06);
        padding: 20px;
        min-height: 420px;
        backdrop-filter: blur(10px);
    }

    /* ── Streamlit chat messages styling ── */
    [data-testid="stChatMessage"] {
        background: transparent !important;
        border: none !important;
        padding: 4px 0 !important;
    }
    
    /* Force high contrast text inside all chat bubbles */
    [data-testid="stChatMessage"] .stMarkdown,
    [data-testid="stChatMessage"] .stMarkdown p,
    [data-testid="stChatMessage"] .stMarkdown li {
        color: #ffffff !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        text-shadow: 0px 1px 3px rgba(0,0,0,0.8);
    }

    /* ── Assistant message bubble ── */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) .stMarkdown {
        background: linear-gradient(135deg, rgba(20,25,40,0.8) 0%, rgba(30,35,50,0.6) 100%);
        border: 1px solid rgba(255,255,255,0.05);
        border-radius: 0px 16px 16px 16px;
        padding: 14px 18px;
        max-width: 85%;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        color: #ffffff;
        font-weight: 500;
        font-size: 15px;
        letter-spacing: 0.2px;
    }

    /* ── User message bubble ── */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) .stMarkdown {
        background: linear-gradient(135deg, rgba(40,40,50,0.6) 0%, rgba(20,20,30,0.8) 100%);
        border: 1px solid rgba(255,255,255,0.05);
        border-radius: 16px 0px 16px 16px;
        padding: 14px 18px;
        max-width: 85%;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        color: #ffffff;
        font-weight: 500;
        font-size: 15px;
        letter-spacing: 0.2px;
    }

    /* ── Chat input ── */
    [data-testid="stChatInput"] {
        background: rgba(22,27,34,0.9) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 12px !important;
        color: #e6edf3 !important;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: rgba(233,69,96,0.5) !important;
        box-shadow: 0 0 0 3px rgba(233,69,96,0.1) !important;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1117 0%, #161b22 100%);
        border-right: 1px solid rgba(255,255,255,0.06);
    }

    /* ── Sidebar candidate card ── */
    .candidate-card {
        background: rgba(22,27,34,0.9);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
    }
    .candidate-card-title {
        font-size: 11px;
        font-weight: 600;
        color: rgba(255,255,255,0.4);
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 12px;
    }
    .candidate-field {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        padding: 7px 0;
        border-bottom: 1px solid rgba(255,255,255,0.04);
        gap: 8px;
    }
    .candidate-field:last-child { border-bottom: none; }
    .field-label {
        font-size: 12px;
        color: rgba(255,255,255,0.5);
        white-space: nowrap;
        flex-shrink: 0;
    }
    .field-value {
        font-size: 12px;
        color: #e6edf3;
        font-weight: 500;
        text-align: right;
        word-break: break-all;
    }
    .field-value.placeholder { color: rgba(255,255,255,0.2); font-weight: 400; }

    /* ── Status badge ── */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 500;
        margin-bottom: 16px;
    }
    .status-active {
        background: rgba(46,160,67,0.15);
        border: 1px solid rgba(46,160,67,0.3);
        color: #3fb950;
    }
    .status-ended {
        background: rgba(233,69,96,0.15);
        border: 1px solid rgba(233,69,96,0.3);
        color: #e94560;
    }

    /* ── Ended overlay ── */
    .ended-banner {
        background: linear-gradient(135deg, rgba(233,69,96,0.1) 0%, rgba(83,52,131,0.1) 100%);
        border: 1px solid rgba(233,69,96,0.2);
        border-radius: 12px;
        padding: 20px 24px;
        text-align: center;
        margin-top: 12px;
    }
    .ended-banner h3 { color: #e94560; margin: 0 0 6px 0; }
    .ended-banner p { color: rgba(255,255,255,0.6); margin: 0; font-size: 14px; }

    /* ── Divider ── */
    .custom-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent);
        margin: 16px 0;
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 4px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 2px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────────────────────────────────────
# Session State Initialisation
# ─────────────────────────────────────────────────────────────────────────────

def init_session():
    """Initialise all session state variables."""
    if "chatbot" not in st.session_state:
        try:
            st.session_state.chatbot = TalentScoutChatbot()
        except EnvironmentError as e:
            st.error(str(e))
            st.stop()

    if "messages" not in st.session_state:
        st.session_state.messages = []  # list of {role, content}

    if "conversation_ended" not in st.session_state:
        st.session_state.conversation_ended = False

    if "candidate_info" not in st.session_state:
        st.session_state.candidate_info = {}

    if "greeted" not in st.session_state:
        st.session_state.greeted = False

    if "data_saved" not in st.session_state:
        st.session_state.data_saved = False

    if "saved_filepath" not in st.session_state:
        st.session_state.saved_filepath = None

    if "action_queue" not in st.session_state:
        st.session_state.action_queue = None


def send_greeting():
    """Send the initial greeting from the bot."""
    if not st.session_state.greeted:
        with st.spinner("Alex is getting ready..."):
            greeting = st.session_state.chatbot.get_greeting()
        st.session_state.messages.append({"role": "assistant", "content": greeting})
        st.session_state.greeted = True


def end_conversation():
    """Mark conversation as ended and save candidate data."""
    st.session_state.conversation_ended = True
    if not st.session_state.data_saved:
        info = st.session_state.chatbot.extract_candidate_info()
        st.session_state.candidate_info = build_candidate_display(info)
        filepath = save_candidate(info, st.session_state.messages)
        st.session_state.saved_filepath = filepath
        st.session_state.data_saved = True


# ─────────────────────────────────────────────────────────────────────────────
# Sidebar — Candidate Profile Tracker
# ─────────────────────────────────────────────────────────────────────────────

def render_sidebar():
    with st.sidebar:
        st.markdown(
            """
            <div style="text-align:center; padding: 20px 0 8px 0;">
                <div style="font-size:40px; margin-bottom:6px;">🏢</div>
                <div style="font-size:18px; font-weight:700; color:#ffffff;">TalentScout</div>
                    <div style="font-size:12px; color:rgba(255,255,255,0.4); margin-top:2px;">Powered by Groq AI</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        # Session loading logic
        st.markdown('<div class="candidate-card-title">📂 Past Sessions</div>', unsafe_allow_html=True)
        past_candidates = load_all_candidates()
        if past_candidates:
            # Map for selectbox: "Name (Date)" -> index
            opts = {f"{c.get('full_name', 'Unknown')} ({c.get('timestamp', '')[:10]})": i 
                    for i, c in enumerate(past_candidates)}
            selected_label = st.selectbox("Load previous interview:", ["-- Select --"] + list(opts.keys()), label_visibility="collapsed")
            if selected_label != "-- Select --":
                if st.button("Load Session", use_container_width=True):
                    record = past_candidates[opts[selected_label]]
                    st.session_state.messages = record.get("messages", [])
                    st.session_state.chatbot = TalentScoutChatbot()  # Give them a fresh bot but visual memory
                    # pre-fill memory
                    st.session_state.candidate_info = build_candidate_display(record)
                    st.session_state.conversation_ended = True # Lock chat when viewing past sessions
                    st.session_state.data_saved = True
                    st.session_state.greeted = True
                    st.rerun()
        else:
            st.markdown("<p style='font-size:12px;color:rgba(255,255,255,0.4);'>No past sessions found.</p>", unsafe_allow_html=True)

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        # Status badge
        if st.session_state.get("conversation_ended"):
            st.markdown(
                '<div class="status-badge status-ended">🔴 &nbsp; Session Ended</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="status-badge status-active">🟢 &nbsp; Session Active</div>',
                unsafe_allow_html=True,
            )

        # Candidate profile card
        st.markdown(
            '<div class="candidate-card-title">📋 Candidate Profile</div>',
            unsafe_allow_html=True,
        )

        display = st.session_state.get("candidate_info") or {}
        if not display:
            # Try to extract progressively during conversation
            try:
                raw_info = st.session_state.chatbot.extract_candidate_info()
                display = build_candidate_display(raw_info)
                st.session_state.candidate_info = display
            except Exception:
                display = build_candidate_display({})

        field_html = '<div class="candidate-card">'
        for label, value in display.items():
            is_placeholder = value == "—"
            value_class = "field-value placeholder" if is_placeholder else "field-value"
            field_html += f"""
            <div class="candidate-field">
                <span class="field-label">{label}</span>
                <span class="{value_class}">{value}</span>
            </div>"""
        field_html += "</div>"
        st.markdown(field_html, unsafe_allow_html=True)

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        # Download / save button
        if st.session_state.get("data_saved") and st.session_state.get("saved_filepath"):
            try:
                with open(st.session_state.saved_filepath, "r", encoding="utf-8") as f:
                    json_content = f.read()
                st.download_button(
                    label="⬇️  Download Candidate Record",
                    data=json_content,
                    file_name="candidate_record.json",
                    mime="application/json",
                    use_container_width=True,
                )
            except Exception:
                pass

        # Refresh profile button (during active session)
        if not st.session_state.get("conversation_ended"):
            if st.button("🔄  Refresh Profile", use_container_width=True):
                try:
                    raw_info = st.session_state.chatbot.extract_candidate_info()
                    st.session_state.candidate_info = build_candidate_display(raw_info)
                    st.rerun()
                except Exception:
                    pass

            st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
            st.markdown('<div class="candidate-card-title">🚀 Challenge Mode</div>', unsafe_allow_html=True)
            if st.button("🧠 Give me a FAANG Question", use_container_width=True):
                st.session_state.action_queue = "I want to practice with a very difficult FAANG-level interview question based on my profile."
                st.rerun()

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
        st.markdown(
            """
            <div style="font-size:11px; color:rgba(255,255,255,0.25); text-align:center; line-height:1.6;">
                🔒 Data handled securely<br>
                GDPR-compliant · Encrypted in transit<br>
                <br>
                Type <b>bye</b> or <b>exit</b> to end session
            </div>
            """,
            unsafe_allow_html=True,
        )


# ─────────────────────────────────────────────────────────────────────────────
# Main Chat Area
# ─────────────────────────────────────────────────────────────────────────────

def render_main():
    # ── Hero Banner ──
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-logo">🤖</div>
            <div>
                <p class="hero-title">TalentScout Hiring Assistant</p>
                <p class="hero-subtitle">AI-powered initial screening · Powered by Groq + LangChain</p>
            </div>
            <div class="hero-badge">🎯 Tech Recruitment</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Chat Messages ──
    chat_container = st.container()
    with chat_container:
        if not st.session_state.messages:
            st.markdown(
                """
                <div style="text-align:center; padding:60px 20px; color:rgba(255,255,255,0.3);">
                    <div style="font-size:48px; margin-bottom:12px;">👋</div>
                    <div style="font-size:16px;">Starting your interview session...</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"], avatar=get_avatar(msg["role"])):
                    st.markdown(msg["content"])

    # ── Ended Banner ──
    if st.session_state.get("conversation_ended"):
        st.markdown(
            """
            <div class="ended-banner">
                <h3>🌟 Interview Complete</h3>
                <p>Thank you for completing your TalentScout screening. Our team will be in touch within 3–5 business days.<br>
                Your candidate record has been saved. Download it from the sidebar.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return  # No chat input after conversation ends

    # ── Chat Input ──
    user_input_ui = st.chat_input(
        "Type your response here… (type 'bye' or 'exit' to end)",
        disabled=st.session_state.get("conversation_ended", False),
    )

    user_input = st.session_state.get("action_queue")
    if user_input:
        st.session_state.action_queue = None
    else:
        user_input = user_input_ui

    if user_input:
        # Show user message
        st.session_state.messages.append({"role": "user", "content": user_input})

        # Check for exit keywords
        if detect_exit(user_input):
            with st.chat_message("assistant", avatar="🤖"):
                exit_msg = st.session_state.chatbot.send_message(user_input)
                st.markdown(exit_msg)
            st.session_state.messages.append({"role": "assistant", "content": exit_msg})
            end_conversation()
            st.rerun()
            return

        # Normal response
        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Alex is thinking…"):
                response = st.session_state.chatbot.send_message(user_input)
            st.markdown(response)

        st.session_state.messages.append({"role": "assistant", "content": response})

        # Progressive profile extraction after every few messages
        if len(st.session_state.messages) % 4 == 0:
            try:
                raw_info = st.session_state.chatbot.extract_candidate_info()
                st.session_state.candidate_info = build_candidate_display(raw_info)
            except Exception:
                pass

        # Check if the bot's response signals conversation completion
        closing_phrases = [
            "all the best with your application",
            "our recruiting team will be in touch",
            "take care!",
            "goodbye",
        ]
        if any(phrase in response.lower() for phrase in closing_phrases):
            end_conversation()

        st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
# Entry Point
# ─────────────────────────────────────────────────────────────────────────────

def main():
    init_session()
    render_sidebar()
    render_main()
    # Trigger greeting on first load (after sidebar renders)
    if not st.session_state.greeted:
        send_greeting()
        st.rerun()


if __name__ == "__main__":
    main()
