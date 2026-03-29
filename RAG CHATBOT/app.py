"""
Task 2.3 — RAG Campaign Knowledge Bot
Streamlit UI — run with: streamlit run app.py
"""

import streamlit as st
from rag_engine import RAGEngine, RELEVANCE_THRESHOLD

# ─────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Campaign Knowledge Bot",
    page_icon="📚",
    layout="wide",
)

# ─────────────────────────────────────────────
# Load Engine (cached — loads once per session)
# ─────────────────────────────────────────────
@st.cache_resource(show_spinner="Loading documents and index...")
def load_engine():
    return RAGEngine()

try:
    engine = load_engine()
except FileNotFoundError as e:
    st.error(f"**Index not found.** Run `python build_index.py` first.\n\n`{e}`")
    st.stop()

# ─────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────
with st.sidebar:
    st.title("📚 Knowledge Bot")
    st.markdown("---")
    st.markdown("**Loaded Documents**")
    st.markdown("- Nike Brand Guidelines")
    st.markdown("- Oatly Case Study")
    st.markdown("- Patagonia Case Study")
    st.markdown("---")

    threshold = st.slider(
        "Relevance Threshold",
        min_value=0.10,
        max_value=0.60,
        value=RELEVANCE_THRESHOLD,
        step=0.05,
        help="Minimum similarity score to retrieve a chunk. Lower = more permissive.",
    )

    show_debug = st.checkbox("Show relevance score", value=False)

    st.markdown("---")
    st.markdown("**Example Questions**")
    st.markdown("- What is Nike's brand voice?")
    st.markdown("- What were Oatly's campaign results?")
    st.markdown("- Why did Patagonia run the 'Don't Buy' ad?")
    st.markdown("- What colors does Nike allow?")
    st.markdown("- What was Oatly's media budget split?")

# ─────────────────────────────────────────────
# Main Chat UI
# ─────────────────────────────────────────────
st.title("Campaign Knowledge Bot")
st.caption("Ask questions about Nike Brand Guidelines, Oatly, or Patagonia case studies.")

# Init chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Render history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant":
            st.markdown(msg["answer"])
            if not msg.get("refused"):
                with st.expander(f"Source: {msg['source']}", expanded=False):
                    st.markdown(f"> {msg['quote']}")
            if show_debug:
                st.caption(f"Relevance score: {msg['top_score']:.3f}")
        else:
            st.markdown(msg["content"])

# Chat input
if query := st.chat_input("Ask a question about the documents..."):
    # Show user message
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    # Get answer
    with st.chat_message("assistant"):
        with st.spinner("Searching documents..."):
            result = engine.ask(query, threshold=threshold)

        if result["refused"]:
            st.warning(result["answer"])
        else:
            st.markdown(result["answer"])
            with st.expander(f"Source: {result['source']}", expanded=True):
                st.markdown(f"> {result['quote']}")

        if show_debug:
            st.caption(f"Relevance score: {result['top_score']:.3f}")

    # Save to history
    st.session_state.messages.append({
        "role":      "assistant",
        "answer":    result["answer"],
        "source":    result["source"],
        "quote":     result["quote"],
        "refused":   result["refused"],
        "top_score": result["top_score"],
    })
