import streamlit as st
import anthropic
import json
import time
from datetime import datetime

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NaijaLex – Nigerian Legal Assistant",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inject custom CSS ─────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=DM+Sans:wght@300;400;500;600&display=swap');

/* ── Root variables ── */
:root {
    --green:     #1a6e3c;
    --green-mid: #2a9458;
    --green-lt:  #e8f5ed;
    --gold:      #c8922a;
    --gold-lt:   #fdf3e3;
    --ink:       #0f1a12;
    --ink-mid:   #2d3e32;
    --ink-lt:    #5a6e60;
    --surface:   #f8faf9;
    --white:     #ffffff;
    --border:    #d4e4da;
    --shadow:    0 2px 16px rgba(26,110,60,0.10);
    --radius:    14px;
}

/* ── Global resets ── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: var(--ink);
}

/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1rem !important; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(175deg, #0d3d22 0%, #1a6e3c 60%, #2a9458 100%);
    border-right: none;
}
section[data-testid="stSidebar"] * { color: #e8f5ed !important; }
section[data-testid="stSidebar"] .stButton button {
    background: rgba(255,255,255,0.10) !important;
    border: 1px solid rgba(255,255,255,0.20) !important;
    color: white !important;
    border-radius: 10px !important;
    width: 100%;
    text-align: left !important;
    padding: 10px 14px !important;
    font-size: 0.85rem !important;
    font-family: 'DM Sans', sans-serif !important;
    margin-bottom: 4px;
    transition: all 0.2s;
}
section[data-testid="stSidebar"] .stButton button:hover {
    background: rgba(255,255,255,0.18) !important;
    border-color: rgba(255,255,255,0.4) !important;
    transform: translateX(3px);
}

/* ── Header banner ── */
.naija-header {
    background: linear-gradient(135deg, #0d3d22 0%, #1a6e3c 50%, #2a9458 100%);
    border-radius: var(--radius);
    padding: 28px 36px;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
    gap: 20px;
    box-shadow: var(--shadow);
    position: relative;
    overflow: hidden;
}
.naija-header::after {
    content: "🇳🇬";
    position: absolute;
    right: 32px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 3.5rem;
    opacity: 0.18;
}
.naija-header h1 {
    font-family: 'Playfair Display', serif !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
    color: white !important;
    margin: 0 !important;
    padding: 0 !important;
    line-height: 1.2;
}
.naija-header p {
    color: rgba(255,255,255,0.80) !important;
    font-size: 0.92rem !important;
    margin: 6px 0 0 !important;
    font-weight: 300;
}
.header-icon {
    font-size: 2.8rem;
    line-height: 1;
}

/* ── Chat container ── */
.chat-wrapper {
    background: var(--white);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 24px;
    min-height: 420px;
    max-height: 560px;
    overflow-y: auto;
    margin-bottom: 16px;
    box-shadow: var(--shadow);
}

/* ── Message bubbles ── */
.msg-user {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 16px;
    gap: 10px;
    align-items: flex-end;
}
.msg-assistant {
    display: flex;
    justify-content: flex-start;
    margin-bottom: 16px;
    gap: 10px;
    align-items: flex-start;
}
.bubble-user {
    background: linear-gradient(135deg, #1a6e3c, #2a9458);
    color: white;
    border-radius: 18px 18px 4px 18px;
    padding: 12px 18px;
    max-width: 72%;
    font-size: 0.93rem;
    line-height: 1.55;
    box-shadow: 0 2px 8px rgba(26,110,60,0.25);
}
.bubble-assistant {
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--ink);
    border-radius: 18px 18px 18px 4px;
    padding: 14px 18px;
    max-width: 78%;
    font-size: 0.93rem;
    line-height: 1.6;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}
.bubble-assistant strong { color: var(--green); }
.avatar {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.05rem;
    flex-shrink: 0;
}
.avatar-bot {
    background: linear-gradient(135deg, #1a6e3c, #2a9458);
    color: white;
    box-shadow: 0 2px 8px rgba(26,110,60,0.3);
}
.avatar-user {
    background: var(--gold-lt);
    color: var(--gold);
    border: 1px solid var(--gold);
}
.msg-time {
    font-size: 0.7rem;
    color: var(--ink-lt);
    margin-top: 4px;
    padding: 0 4px;
}
.thinking-dot {
    animation: blink 1.2s infinite;
}
@keyframes blink {
    0%, 100% { opacity: 0.3; }
    50% { opacity: 1; }
}

/* ── Input row ── */
.stTextInput input {
    border: 2px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 14px 18px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.95rem !important;
    background: var(--white) !important;
    color: var(--ink) !important;
    transition: border-color 0.2s;
}
.stTextInput input:focus {
    border-color: var(--green) !important;
    box-shadow: 0 0 0 3px rgba(26,110,60,0.10) !important;
}
.stTextInput input::placeholder { color: var(--ink-lt) !important; }

/* ── Send button ── */
div[data-testid="column"]:last-child .stButton button {
    background: linear-gradient(135deg, #1a6e3c, #2a9458) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 14px 22px !important;
    font-size: 1.1rem !important;
    height: 52px !important;
    width: 100% !important;
    transition: all 0.2s !important;
    box-shadow: 0 4px 12px rgba(26,110,60,0.3) !important;
}
div[data-testid="column"]:last-child .stButton button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 18px rgba(26,110,60,0.4) !important;
}

/* ── Quick-topic chips ── */
.topic-chips { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }
.chip {
    background: var(--green-lt);
    border: 1px solid var(--border);
    color: var(--green);
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 0.82rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s;
    display: inline-block;
}
.chip:hover { background: var(--green); color: white; }

/* ── Info cards ── */
.info-card {
    background: var(--gold-lt);
    border: 1px solid #e8c97a;
    border-left: 4px solid var(--gold);
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 12px;
    font-size: 0.86rem;
    color: var(--ink-mid);
}
.info-card strong { color: var(--gold); }

/* ── Clear button ── */
.clear-btn .stButton button {
    background: transparent !important;
    border: 1px solid rgba(255,255,255,0.3) !important;
    color: rgba(255,255,255,0.8) !important;
    border-radius: 8px !important;
    font-size: 0.82rem !important;
    padding: 6px 14px !important;
}

/* ── Scrollbar ── */
.chat-wrapper::-webkit-scrollbar { width: 5px; }
.chat-wrapper::-webkit-scrollbar-track { background: transparent; }
.chat-wrapper::-webkit-scrollbar-thumb { background: var(--border); border-radius: 10px; }

/* Divider */
hr { border-color: var(--border) !important; margin: 12px 0 !important; }
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are NaijaLex, an expert Nigerian legal assistant. You help Nigerians and anyone dealing with Nigerian law to:

1. Understand the 1999 Constitution of the Federal Republic of Nigeria (as amended)
2. Navigate federal and state statutes, regulations, and policies
3. Understand landmark court judgments from Nigerian courts (Supreme Court, Court of Appeal, Federal High Court, State High Courts)
4. Interpret and apply Nigerian criminal law (Criminal Code Act, Penal Code, ACJA 2015)
5. Explain land law (Land Use Act 1978, property rights, C of O)
6. Clarify labour/employment law (Labour Act, Employees Compensation Act)
7. Explain business/company law (CAMA 2020, FIRS, SEC regulations, CBN regulations)
8. Advise on family law (Marriage Act, Matrimonial Causes Act, Child Rights Act, customary law)
9. Guide on immigration, NAFDAC, SON, and regulatory compliance
10. Explain Nigerian intellectual property law, data protection (NDPR 2019, NDPA 2023), and cybercrime law

RULES:
- Always cite the specific law, section, or regulation you are referencing.
- When the question involves a live legal dispute or requires specific professional advice, remind the user to consult a licensed Nigerian attorney.
- Respond in clear, plain English (or Pidgin if the user writes in Pidgin).
- Use structured responses with headings, bullet points, and numbered steps where it aids clarity.
- When you use web search, explicitly mention the source.
- Always be accurate — Nigerian law. Do not conflate with UK, US, or other common law jurisdictions unless explicitly comparing.
- If a question touches on multiple areas of law, address each area separately.

You have access to web search to fetch recent legal developments, recent court decisions, and recent legislation."""

QUICK_TOPICS = [
    ("📜", "Constitutional Rights"),
    ("🏠", "Land & Property"),
    ("💼", "Business & CAMA 2020"),
    ("👪", "Marriage & Divorce"),
    ("⚖️", "Criminal Defence"),
    ("💰", "Tax & FIRS"),
    ("👷", "Employment Law"),
    ("🔒", "Data Protection NDPA"),
    ("🏦", "CBN Banking Rules"),
    ("🛂", "Immigration & Visa"),
    ("👶", "Child Rights Act"),
    ("📱", "Cybercrime Act"),
]

# ── Session state ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "search_enabled" not in st.session_state:
    st.session_state.search_enabled = True
if "pending_input" not in st.session_state:
    st.session_state.pending_input = ""

# ── Helpers ───────────────────────────────────────────────────────────────────
def format_time():
    return datetime.now().strftime("%H:%M")

def render_message(role: str, content: str, ts: str = ""):
    if role == "user":
        st.markdown(f"""
        <div class="msg-user">
            <div>
                <div class="bubble-user">{content}</div>
                <div class="msg-time" style="text-align:right">{ts}</div>
            </div>
            <div class="avatar avatar-user">👤</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="msg-assistant">
            <div class="avatar avatar-bot">⚖️</div>
            <div>
                <div class="bubble-assistant">{content}</div>
                <div class="msg-time">{ts}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

def ask_naija_lex(user_query: str) -> str:
    """Call Claude with web search tool via Anthropic SDK."""
    client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

    history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
    ]
    history.append({"role": "user", "content": user_query})

    tools = []
    if st.session_state.search_enabled:
        tools = [{"type": "web_search_20250305", "name": "web_search"}]

    kwargs = dict(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=history,
    )
    if tools:
        kwargs["tools"] = tools

    response = client.messages.create(**kwargs)

    # Collect all text blocks (web_search may produce tool_use + text blocks)
    answer_parts = []
    for block in response.content:
        if block.type == "text":
            answer_parts.append(block.text)

    return "\n\n".join(answer_parts).strip() or "I'm sorry, I couldn't generate a response. Please try again."

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 20px 0 12px;">
        <div style="font-size:2.6rem;">⚖️</div>
        <div style="font-family:'Playfair Display',serif; font-size:1.4rem; font-weight:700; color:white; margin-top:6px;">NaijaLex</div>
        <div style="font-size:0.78rem; opacity:0.7; margin-top:3px;">Nigerian Legal Assistant</div>
    </div>
    <hr style="border-color:rgba(255,255,255,0.2)!important; margin:0 0 18px!important;"/>
    """, unsafe_allow_html=True)

    # Toggle search
    st.session_state.search_enabled = st.toggle(
        "🔍 Live Web Search",
        value=st.session_state.search_enabled,
        help="Enable to search for recent case law, legislation updates, and regulatory news"
    )

    st.markdown("<div style='margin-top:18px; font-size:0.78rem; opacity:0.7; text-transform:uppercase; letter-spacing:1px;'>Quick Topics</div>", unsafe_allow_html=True)

    # Quick topic buttons
    for icon, label in QUICK_TOPICS:
        if st.button(f"{icon}  {label}", key=f"topic_{label}"):
            st.session_state.pending_input = f"Explain {label} under Nigerian law"
            st.rerun()

    st.markdown("<hr style='border-color:rgba(255,255,255,0.2)!important; margin:20px 0 12px!important;'/>", unsafe_allow_html=True)

    # Clear history
    st.markdown("<div class='clear-btn'>", unsafe_allow_html=True)
    if st.button("🗑️ Clear Conversation"):
        st.session_state.messages = []
        st.session_state.pending_input = ""
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("""
    <div style="margin-top:24px; background:rgba(0,0,0,0.15); border-radius:10px; padding:14px; font-size:0.78rem; opacity:0.8; line-height:1.5;">
        <strong style="display:block; margin-bottom:6px;">⚠️ Disclaimer</strong>
        NaijaLex provides general legal information, not formal legal advice. For specific disputes, consult a licensed Nigerian lawyer.
    </div>
    <div style="text-align:center; margin-top:16px; font-size:0.72rem; opacity:0.5;">
        Powered by Claude AI · v1.0
    </div>
    """, unsafe_allow_html=True)

# ── Main area ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="naija-header">
    <div class="header-icon">⚖️</div>
    <div>
        <h1>NaijaLex – Nigerian Legal Assistant</h1>
        <p>Your AI-powered guide to the Nigerian Constitution, laws, regulations, and your legal rights</p>
    </div>
</div>
""", unsafe_allow_html=True)

# Info card for first visit
if not st.session_state.messages:
    st.markdown("""
    <div class="info-card">
        <strong>Getting started:</strong> Ask me anything about Nigerian law — constitutional rights, land disputes, business registration, employment issues, criminal matters, family law, and more. I cite specific laws and sections.
    </div>
    """, unsafe_allow_html=True)

    # Quick topic chips
    st.markdown("<div style='font-size:0.82rem; color:#5a6e60; margin-bottom:8px;'>Popular topics:</div>", unsafe_allow_html=True)
    chips_html = '<div class="topic-chips">'
    sample_qs = [
        "What are my fundamental rights?",
        "How do I get a C of O in Lagos?",
        "Can my employer fire me without notice?",
        "How do I register a business in Nigeria?",
        "What is the penalty for cybercrime?",
        "How does divorce work under Nigerian law?",
    ]
    for q in sample_qs:
        chips_html += f'<span class="chip" onclick="void(0)">{q}</span>'
    chips_html += "</div>"
    st.markdown(chips_html, unsafe_allow_html=True)

# ── Chat history ──────────────────────────────────────────────────────────────
chat_container = st.container()
with chat_container:
    st.markdown('<div class="chat-wrapper" id="chat-box">', unsafe_allow_html=True)
    for msg in st.session_state.messages:
        render_message(msg["role"], msg["content"], msg.get("time", ""))
    if not st.session_state.messages:
        st.markdown("""
        <div style="display:flex; flex-direction:column; align-items:center; justify-content:center; height:200px; opacity:0.45;">
            <div style="font-size:2.5rem;">⚖️</div>
            <div style="font-family:'Playfair Display',serif; font-size:1.1rem; margin-top:10px;">Ask your legal question below</div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ── Input row ─────────────────────────────────────────────────────────────────
col_input, col_btn = st.columns([5, 1])

with col_input:
    user_input = st.text_input(
        label="",
        value=st.session_state.pending_input,
        placeholder="e.g. What are my rights if arrested by the police in Nigeria?",
        key="chat_input",
        label_visibility="collapsed",
    )

with col_btn:
    send_clicked = st.button("➤", key="send_btn", help="Send message")

# ── Handle submission ─────────────────────────────────────────────────────────
query = (user_input or "").strip()

if (send_clicked or st.session_state.pending_input) and query:
    # Reset pending
    st.session_state.pending_input = ""

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": query,
        "time": format_time(),
    })

    # Get AI response
    with st.spinner("NaijaLex is researching your question…"):
        try:
            answer = ask_naija_lex(query)
        except anthropic.AuthenticationError:
            answer = "⚠️ API key error. Please check your `ANTHROPIC_API_KEY` in Streamlit secrets."
        except Exception as e:
            answer = f"⚠️ An error occurred: {str(e)}"

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "time": format_time(),
    })

    st.rerun()

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; margin-top:24px; font-size:0.78rem; color:#5a6e60;">
    NaijaLex provides legal information, not legal advice. For specific matters, consult a qualified Nigerian lawyer. &nbsp;|&nbsp; 🇳🇬 Built for Nigeria
</div>
""", unsafe_allow_html=True)
