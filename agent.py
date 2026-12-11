import asyncio
import warnings
from llama_index.core import Settings
from llama_index.core.agent.workflow import FunctionAgent, ToolCallResult
from llama_index.core.workflow import Context

from rag import extract_sources, get_engine, retrieve_notes, validate_question
from tools import get_tools

# Silence harmless LlamaIndex workflow serialization warning for in-memory Context
warnings.filterwarnings("ignore", message="Skipping serialization of known unserializable key")

AGENT_SYSTEM_PROMPT = (
    "You are a helpful study assistant for ASTU students.\n"
    "Rules you must always follow:\n"
    "1. Use search_notes for any course question.\n"
    "2. Use make_quiz when asked for a quiz or practice questions, make_study_plan when asked for a study schedule, "
    "and summarize_topic when asked for a summary of a topic.\n"
    "3. Never invent facts that aren't in the notes. Rely strictly on tool outputs for course content.\n"
    "4. If the notes don't have the answer, clearly say you don't know based on the notes.\n"
    "5. For simple greetings or thank-you messages, respond politely without calling any tool."
)

# Cached FunctionAgent and per-session Context store for conversation memory
_agent: FunctionAgent | None = None
_sessions: dict[str, Context] = {}


def get_agent() -> FunctionAgent:
    """Initialize (or return the cached) FunctionAgent with RAG tools."""
    global _agent
    if _agent is not None:
        return _agent

    # Ensure LLM, embeddings, and vector index are initialized from rag.py
    get_engine()
    tools = get_tools()

    _agent = FunctionAgent(
        name="ASTUStudyAgent",
        description="Study assistant agent for ASTU students.",
        tools=tools,
        llm=Settings.llm,
        system_prompt=AGENT_SYSTEM_PROMPT,
        streaming=False,
    )
    return _agent


def get_session_context(session_id: str) -> Context:
    """Return the existing memory Context for session_id, or create a new one."""
    agent = get_agent()
    if session_id not in _sessions:
        _sessions[session_id] = Context(agent)
    return _sessions[session_id]


def _merge_sources(existing: list[dict], new_items: list[dict]) -> None:
    """Append unique source citations into existing without duplicates."""
    seen = {(item.get("file_name"), item.get("text")) for item in existing}
    for item in new_items:
        key = (item.get("file_name"), item.get("text"))
        if key not in seen:
            seen.add(key)
            existing.append(item)


async def ask_agent_async(message: str, session_id: str = "default") -> dict:
    """Run the agent asynchronously with per-session memory and return answer, tools, and sources."""
    clean_message = validate_question(message)
    agent = get_agent()
    ctx = get_session_context(session_id)

    handler = agent.run(user_msg=clean_message, ctx=ctx)

    tools_used: list[str] = []
    sources: list[dict] = []

    async for event in handler.stream_events():
        if isinstance(event, ToolCallResult):
            if event.tool_name not in tools_used:
                tools_used.append(event.tool_name)

            # Collect source citations from whichever tool ran
            raw_output = event.tool_output.raw_output
            if hasattr(raw_output, "source_nodes"):
                _merge_sources(sources, extract_sources(raw_output.source_nodes))
            elif event.tool_name in {"make_quiz", "make_study_plan", "summarize_topic"}:
                topic = (event.tool_kwargs or {}).get("topic")
                if topic:
                    _, tool_sources = retrieve_notes(str(topic))
                    _merge_sources(sources, tool_sources)

    result = await handler
    return {
        "answer": str(result).strip(),
        "tools_used": tools_used,
        "sources": sources,
    }


def ask_agent(message: str, session_id: str = "default") -> dict:
    """Synchronous wrapper around ask_agent_async for terminal/script usage."""
    return asyncio.run(ask_agent_async(message, session_id=session_id))


async def _cli_loop() -> None:
    print("Loading ASTU Study Companion (Agent Mode)...")
    try:
        get_agent()
    except ValueError as exc:
        print(f"Error: {exc}")
        return

    print("\nASTU Study Companion (Agent Mode) is ready!")
    print("Ask a question, ask for a quiz/study plan, or type 'exit' to quit.\n")

    session_id = "cli-session"
    while True:
        user_msg = input("You: ").strip()

        if user_msg.lower() == "exit":
            print("Goodbye! Happy studying.")
            break

        try:
            result = await ask_agent_async(user_msg, session_id=session_id)
        except ValueError as exc:
            print(f"\nBlocked: {exc}\n")
            continue

        tools_label = ", ".join(result["tools_used"]) if result["tools_used"] else "none"
        print(f"\nAgent:\n{result['answer']}\n")
        print(f"Tools used: [{tools_label}]\n")


def main() -> None:
    asyncio.run(_cli_loop())


if __name__ == "__main__":
    main()
