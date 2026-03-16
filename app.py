"""CompuStore Virtual Assistant - Streamlit Chat Interface.

A FAQ chatbot for a computer store using pattern matching
against a local knowledge base. Features conversation history,
context management, and user satisfaction tracking.
"""

import streamlit as st

from src.context import ConversationContext
from src.fallback import FallbackHandler
from src.intents import IntentMatcher


# ── Page configuration ──────────────────────────────────────────────
st.set_page_config(
    page_title="CompuStore - Asistente Virtual",
    page_icon="🖥️",
    layout="centered",
    initial_sidebar_state="expanded",
)


# ── Custom CSS ──────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* Global font — target text containers only, not icon spans */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body,
    .stMarkdown, .stChatMessage, .stTextInput, .stButton,
    .stSidebar, .stCaption, p, h1, h2, h3, h4, li, span,
    input, button, textarea, label {
        font-family: 'Inter', sans-serif;
    }

    /* Preserve Streamlit's icon fonts (sidebar toggle, chat avatars, etc.) */
    [data-testid="collapsedControl"] *,
    [data-testid="stChatMessageAvatarCustom"] *,
    .stChatMessage [data-testid] span,
    .material-symbols-rounded,
    .material-symbols-outlined,
    .material-icons {
        font-family: 'Material Symbols Rounded', 'Material Symbols Outlined', 'Material Icons' !important;
    }

    /* Header */
    .store-header {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        text-align: center;
        box-shadow: 0 4px 20px rgba(48, 43, 99, 0.3);
    }
    .store-header h1 {
        color: #ffffff;
        margin: 0;
        font-size: 1.8rem;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    .store-header p {
        color: #a5b4fc;
        margin: 0.3rem 0 0 0;
        font-size: 0.95rem;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #e0e7ff;
    }
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown li {
        color: #c7d2fe;
    }

    /* Satisfaction metric cards */
    .metric-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .metric-card .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #a5b4fc;
    }
    .metric-card .metric-label {
        font-size: 0.8rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Chat container */
    .stChatMessage {
        border-radius: 12px !important;
    }

    /* Feedback button row */
    .feedback-row {
        display: flex;
        gap: 0.5rem;
        margin-top: 0.25rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ── Initialize session state ────────────────────────────────────────
def _init_session_state() -> None:
    """Initialize all required session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "context" not in st.session_state:
        st.session_state.context = ConversationContext()
    if "satisfaction" not in st.session_state:
        st.session_state.satisfaction = {"positive": 0, "negative": 0}
    if "rated_messages" not in st.session_state:
        st.session_state.rated_messages = set()


_init_session_state()


# ── Load chatbot components (cached) ────────────────────────────────
@st.cache_resource
def load_chatbot() -> tuple[IntentMatcher, FallbackHandler]:
    """Load and cache the intent matcher and fallback handler.

    Returns:
        A tuple of (IntentMatcher, FallbackHandler).
    """
    matcher = IntentMatcher()
    topics = matcher.get_available_topics()
    fallback = FallbackHandler(topics)
    return matcher, fallback


matcher, fallback_handler = load_chatbot()


# ── Chatbot response logic ──────────────────────────────────────────
def get_bot_response(user_input: str) -> tuple[str, str | None]:
    """Process user input and generate a response.

    Uses intent matching with context awareness. Falls back to
    topic suggestions when no intent is matched.

    Args:
        user_input: The user's chat message.

    Returns:
        A tuple of (response_text, matched_intent_tag_or_None).
    """
    context: ConversationContext = st.session_state.context
    intent_match = matcher.match(user_input)

    if intent_match:
        response = matcher.get_response(intent_match.tag)
        context_tag = matcher.get_context_for_tag(intent_match.tag)
        if context_tag:
            context.set_context(context_tag)
        return response, intent_match.tag

    # If no match, try with active context hint (not used for matching
    # logic yet, but preserved for future enhancement)
    return fallback_handler.handle(user_input), None


# ── Sidebar ──────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🖥️ CompuStore")
    st.markdown(
        "Asistente virtual para resolver tus dudas sobre "
        "productos, precios, garantías y más."
    )
    st.markdown("---")

    # Satisfaction summary
    st.markdown("### 📊 Satisfacción")
    pos = st.session_state.satisfaction["positive"]
    neg = st.session_state.satisfaction["negative"]
    total_ratings = pos + neg

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-value">{pos}</div>
                <div class="metric-label">👍 Positivas</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-value">{neg}</div>
                <div class="metric-label">👎 Negativas</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if total_ratings > 0:
        pct = round((pos / total_ratings) * 100)
        st.progress(pct / 100, text=f"Satisfacción: {pct}%")

    st.markdown("---")

    # Available topics
    st.markdown("### 💡 Temas disponibles")
    topic_names = matcher.get_topic_display_names()
    for topic_name in topic_names:
        st.markdown(f"- {topic_name}")

    st.markdown("---")

    # Clear conversation button
    if st.button("🗑️ Limpiar conversación", use_container_width=True):
        st.session_state.messages = []
        st.session_state.context.clear_history()
        st.session_state.satisfaction = {"positive": 0, "negative": 0}
        st.session_state.rated_messages = set()
        st.rerun()


# ── Main chat area ──────────────────────────────────────────────────
st.markdown(
    """
    <div class="store-header">
        <h1>🖥️ CompuStore</h1>
        <p>Tu asistente virtual para productos de computación</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Welcome message if no conversation yet
if not st.session_state.messages:
    welcome_msg = (
        "¡Hola! 👋 Soy el asistente virtual de **CompuStore**. "
        "Puedo ayudarte con información sobre laptops, computadoras "
        "de escritorio, periféricos, componentes, precios, garantías, "
        "promociones y mucho más.\n\n"
        "¿En qué puedo ayudarte hoy?"
    )
    st.session_state.messages.append({"role": "assistant", "content": welcome_msg})

# Display chat history
for idx, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Show feedback buttons for bot messages (except the welcome)
        if message["role"] == "assistant" and idx > 0:
            msg_id = f"msg_{idx}"
            if msg_id not in st.session_state.rated_messages:
                col_up, col_down, _ = st.columns([1, 1, 8])
                with col_up:
                    if st.button("👍", key=f"up_{idx}"):
                        st.session_state.satisfaction["positive"] += 1
                        st.session_state.rated_messages.add(msg_id)
                        st.rerun()
                with col_down:
                    if st.button("👎", key=f"down_{idx}"):
                        st.session_state.satisfaction["negative"] += 1
                        st.session_state.rated_messages.add(msg_id)
                        st.rerun()
            else:
                st.caption("✅ ¡Gracias por tu evaluación!")

# Chat input
if user_input := st.chat_input("Escribe tu pregunta aquí..."):
    # Display user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate and display bot response
    response, intent_tag = get_bot_response(user_input)
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.session_state.context.add_exchange(user_input, response, intent_tag)

    with st.chat_message("assistant"):
        st.markdown(response)

    st.rerun()
