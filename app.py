import uuid
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="ASTU Study Companion", page_icon="📚")
st.title("📚 ASTU Study Companion")


def render_tools(tools_used: list[str]) -> None:
    """Display which agent tools were used for an answer."""
    if tools_used:
        badges = " · ".join(f"`{tool}`" for tool in tools_used)
        st.caption(f"Tools used: {badges}")
    else:
        st.caption("Tools used: `none` (answered directly)")


def render_sources(sources: list[dict], show_empty_note: bool = True) -> None:
    """Display clear source citations and collapsible chunk previews."""
    if not sources:
        if show_empty_note:
            st.caption("Citations: No matching note chunks passed the similarity cutoff.")
        return

    citation_labels = []
    for src in sources:
        file_name = src.get("file_name", "unknown")
        score = src.get("score")
        score_text = f"{score:.2f}" if score is not None else "N/A"
        citation_labels.append(f"`{file_name}` (score: {score_text})")
    st.caption("Citations: " + " · ".join(citation_labels))

    with st.expander(f"View retrieved chunks ({len(sources)})"):
        for i, src in enumerate(sources, start=1):
            score = src.get("score")
            score_text = f"{score:.4f}" if score is not None else "N/A"
            st.markdown(f"**{i}. {src.get('file_name', 'unknown')}** — similarity score: `{score_text}`")
            st.write(src.get("text", ""))


# Initialize session state for both modes
if "rag_messages" not in st.session_state:
    st.session_state.rag_messages = []
if "agent_messages" not in st.session_state:
    st.session_state.agent_messages = []
if "agent_session_id" not in st.session_state:
    st.session_state.agent_session_id = str(uuid.uuid4())

# Sidebar: mode toggle, memory reset, and backend health check
with st.sidebar:
    st.subheader("Mode")
    agent_mode = st.toggle("Agent Mode", value=False)
    if agent_mode:
        st.caption("Uses tools (search, quiz, study plan, summary) and remembers chat context.")
        if st.button("New Agent Conversation"):
            st.session_state.agent_messages = []
            st.session_state.agent_session_id = str(uuid.uuid4())
            st.rerun()
    else:
        st.caption("Standard single-turn RAG Q&A grounded in your notes.")

    st.divider()
    st.subheader("Backend Status")
    try:
        health_resp = requests.get(f"{API_URL}/health", timeout=3)
        if health_resp.ok:
            st.success("API connected")
        else:
            st.warning(f"API returned status {health_resp.status_code}")
    except requests.RequestException:
        st.error("API offline — start api.py first")

if agent_mode:
    st.caption("Agent Mode — Ask questions, request quizzes, study plans, or summaries with memory.")
    active_messages = st.session_state.agent_messages
    input_placeholder = "Ask a question, say 'quiz me on that', or ask for a study plan..."
else:
    st.caption("RAG Mode — Ask questions about your ASTU course notes and get grounded answers.")
    active_messages = st.session_state.rag_messages
    input_placeholder = "Ask a question about your course notes..."

# Render existing messages for the selected mode
for msg in active_messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg["role"] == "assistant":
            if "tools_used" in msg:
                render_tools(msg["tools_used"])
            if "sources" in msg:
                render_sources(msg["sources"], show_empty_note=not agent_mode)

# Handle a new user message
if prompt := st.chat_input(input_placeholder):
    active_messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        spinner_text = "Thinking with agent tools..." if agent_mode else "Searching your notes..."
        with st.spinner(spinner_text):
            try:
                if agent_mode:
                    resp = requests.post(
                        f"{API_URL}/agent/chat",
                        json={
                            "message": prompt,
                            "session_id": st.session_state.agent_session_id,
                        },
                        timeout=90,
                    )
                else:
                    resp = requests.post(
                        f"{API_URL}/ask",
                        json={"question": prompt},
                        timeout=60,
                    )

                if resp.ok:
                    data = resp.json()
                    answer = data["answer"]
                    sources = data.get("sources", [])
                    tools_used = data.get("tools_used", [])

                    st.write(answer)
                    if agent_mode:
                        render_tools(tools_used)
                    render_sources(sources, show_empty_note=not agent_mode)

                    assistant_entry = {
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                    }
                    if agent_mode:
                        assistant_entry["tools_used"] = tools_used
                    active_messages.append(assistant_entry)
                else:
                    detail = resp.json().get("detail", resp.text)
                    st.warning(f"Request rejected ({resp.status_code}): {detail}")
            except requests.RequestException:
                st.error(
                    "Could not connect to the backend API at http://127.0.0.1:8000. "
                    "Make sure uvicorn api:app is running."
                )
