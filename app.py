import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="ASTU Study Companion", page_icon="📚")
st.title("📚 ASTU Study Companion")
st.caption("Ask questions about your ASTU course notes and get grounded answers.")


def render_sources(sources: list[dict]) -> None:
    """Display clear source citations and collapsible chunk previews."""
    if not sources:
        st.caption("Citations: No matching note chunks passed the similarity cutoff.")
        return

    # Show a concise citation line right below the answer
    citation_labels = []
    for src in sources:
        file_name = src.get("file_name", "unknown")
        score = src.get("score")
        score_text = f"{score:.2f}" if score is not None else "N/A"
        citation_labels.append(f"`{file_name}` (score: {score_text})")
    st.caption("Citations: " + " · ".join(citation_labels))

    # Show full retrieved chunk details inside an expander
    with st.expander(f"View retrieved chunks ({len(sources)})"):
        for i, src in enumerate(sources, start=1):
            score = src.get("score")
            score_text = f"{score:.4f}" if score is not None else "N/A"
            st.markdown(f"**{i}. {src.get('file_name', 'unknown')}** — similarity score: `{score_text}`")
            st.write(src.get("text", ""))


# Sidebar: check if the FastAPI backend is reachable
with st.sidebar:
    st.subheader("Backend Status")
    try:
        health_resp = requests.get(f"{API_URL}/health", timeout=3)
        if health_resp.ok:
            st.success("API connected")
        else:
            st.warning(f"API returned status {health_resp.status_code}")
    except requests.RequestException:
        st.error("API offline — start api.py first")

# Initialize chat history in Streamlit session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Render previous messages on every Streamlit rerun
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg["role"] == "assistant" and "sources" in msg:
            render_sources(msg["sources"])

# Handle a new question from the chat input box
if prompt := st.chat_input("Ask a question about your course notes..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching your notes..."):
            try:
                resp = requests.post(
                    f"{API_URL}/ask",
                    json={"question": prompt},
                    timeout=60,
                )
                if resp.ok:
                    data = resp.json()
                    answer = data["answer"]
                    sources = data.get("sources", [])
                    st.write(answer)
                    render_sources(sources)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": answer, "sources": sources}
                    )
                else:
                    detail = resp.json().get("detail", resp.text)
                    st.warning(f"Request rejected ({resp.status_code}): {detail}")
            except requests.RequestException:
                st.error(
                    "Could not connect to the backend API at http://127.0.0.1:8000. "
                    "Make sure uvicorn api:app is running."
                )
