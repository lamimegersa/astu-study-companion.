from llama_index.core import Settings
from llama_index.core.tools import FunctionTool, QueryEngineTool

from rag import get_engine, retrieve_notes


def _generate_from_notes(topic: str, instruction: str) -> str:
    """Retrieve notes for a topic and run a grounded LLM prompt on that context."""
    context_text, _ = retrieve_notes(topic)
    if not context_text:
        return "I don't know based on the notes."

    prompt = (
        "You are ASTU Study Companion, a helpful tutor for ASTU students.\n"
        "Use ONLY the course notes below. Do not invent facts outside the notes.\n"
        'If the notes do not contain enough information, say "I don\'t know based on the notes".\n\n'
        f"Course Notes:\n---------------------\n{context_text}\n---------------------\n\n"
        f"Task:\n{instruction}"
    )
    response = Settings.llm.complete(prompt)
    return str(response).strip()


def make_quiz(topic: str, num_questions: int = 3) -> str:
    """Generate a multiple-choice quiz with answers on a course topic using ONLY the student's notes.

    Use this tool when the student asks to be quizzed, tested, or given practice questions on a topic.
    """
    count = max(1, min(int(num_questions), 10))
    instruction = (
        f"Create {count} multiple-choice questions (A, B, C, D) about '{topic}' "
        "based strictly on the course notes above. Include an Answer Key with brief explanations at the end."
    )
    return _generate_from_notes(topic, instruction)


def make_study_plan(topic: str, days: int = 5) -> str:
    """Create a day-by-day study plan for a course topic using subtopics from the student's notes.

    Use this tool when the student asks for a study plan, revision schedule, or multi-day roadmap.
    """
    total_days = max(1, min(int(days), 14))
    instruction = (
        f"Create a clear {total_days}-day study plan for '{topic}' using ONLY subtopics "
        "and concepts present in the course notes above. For each day, list what to review and a quick practice goal."
    )
    return _generate_from_notes(topic, instruction)


def summarize_topic(topic: str) -> str:
    """Summarize a course topic concisely using ONLY the student's course notes.

    Use this tool when the student asks for a summary, recap, or short overview of a topic.
    """
    instruction = (
        f"Write a clear, student-friendly bullet-point summary of '{topic}' "
        "using ONLY the facts in the course notes above."
    )
    return _generate_from_notes(topic, instruction)


def get_tools() -> list:
    """Build and return all tools available to the ASTU Study Companion agent."""
    search_notes = QueryEngineTool.from_defaults(
        query_engine=get_engine(),
        name="search_notes",
        description=(
            "Search the student's course notes to answer factual or conceptual course questions. "
            "Use this for any course question unless the user specifically asks for a quiz, study plan, or summary."
        ),
    )
    # return_direct=True ensures the full generated quiz, plan, or summary is shown directly to the student
    return [
        search_notes,
        FunctionTool.from_defaults(fn=make_quiz, return_direct=True),
        FunctionTool.from_defaults(fn=make_study_plan, return_direct=True),
        FunctionTool.from_defaults(fn=summarize_topic, return_direct=True),
    ]
