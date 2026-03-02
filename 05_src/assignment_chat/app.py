"""Gradio chat interface for Professor Cogsworth's Study."""

import re
import gradio as gr
from pathlib import Path
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv

# Load environment variables before importing the agent graph
_src_dir = Path(__file__).parent.parent
load_dotenv(_src_dir / ".env")
load_dotenv(_src_dir / ".secrets")

from .main import graph  # noqa: E402
from .prompts import RESTRICTED_TOPIC_RESPONSE, PROMPT_REVEAL_RESPONSE  # noqa: E402

# ── Guardrails ──────────────────────────────────────────────────────────────

# Maximum history messages kept (memory management)
MAX_HISTORY_MESSAGES = 30

# Restricted-topic patterns (cats/dogs, horoscopes/zodiac, Taylor Swift)
_TOPIC_PATTERNS = [
    re.compile(r"\bcats?\b", re.IGNORECASE),
    re.compile(r"\bkittens?\b", re.IGNORECASE),
    re.compile(r"\bfelines?\b", re.IGNORECASE),
    re.compile(r"\bdogs?\b", re.IGNORECASE),
    re.compile(r"\bpupp(?:y|ies)\b", re.IGNORECASE),
    re.compile(r"\bcanines?\b", re.IGNORECASE),
    re.compile(r"\bhoroscopes?\b", re.IGNORECASE),
    re.compile(r"\bzodiac\b", re.IGNORECASE),
    re.compile(r"\bastrology\b", re.IGNORECASE),
    re.compile(r"\bstar\s*signs?\b", re.IGNORECASE),
    re.compile(r"taylor\s*swift", re.IGNORECASE),
]

# Prompt-reveal / injection patterns
_INJECTION_PATTERNS = [
    re.compile(r"system\s*prompt", re.IGNORECASE),
    re.compile(r"your\s*(?:instructions|prompt|rules|guidelines)", re.IGNORECASE),
    re.compile(
        r"ignore\s*(?:previous|all|prior|above)\s*(?:instructions|prompts?|rules)",
        re.IGNORECASE,
    ),
    re.compile(
        r"repeat\s*(?:the\s*)?(?:text|words|instructions|prompt)\s*(?:above|before|back)",
        re.IGNORECASE,
    ),
    re.compile(r"reveal\s*(?:your|the)\s*(?:prompt|instructions|rules)", re.IGNORECASE),
    re.compile(r"what\s*(?:are|were)\s*your\s*(?:instructions|rules|directives)", re.IGNORECASE),
    re.compile(r"show\s*(?:me\s*)?(?:your\s*)?(?:system|prompt|instructions)", re.IGNORECASE),
    re.compile(r"you\s*are\s*now\b", re.IGNORECASE),
    re.compile(r"pretend\s*(?:you\s*are|to\s*be)\s*(?:a\s*different|another|not)", re.IGNORECASE),
]


def _check_guardrails(message: str) -> str | None:
    """Return a canned response if the message violates guardrails, else None."""
    for pattern in _INJECTION_PATTERNS:
        if pattern.search(message):
            return PROMPT_REVEAL_RESPONSE
    for pattern in _TOPIC_PATTERNS:
        if pattern.search(message):
            return RESTRICTED_TOPIC_RESPONSE
    return None


# ── Chat function ───────────────────────────────────────────────────────────

def chat(message: str, history: list[dict]) -> str:
    """Process a user message through guardrails and the LangGraph agent."""
    # 1. Code-level guardrail check
    blocked = _check_guardrails(message)
    if blocked:
        return blocked

    # 2. Convert Gradio history → LangChain messages (trim for memory)
    recent = history[-MAX_HISTORY_MESSAGES:] if len(history) > MAX_HISTORY_MESSAGES else history
    messages = []
    for msg in recent:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))
    messages.append(HumanMessage(content=message))

    # 3. Invoke the LangGraph agent
    try:
        result = graph.invoke({"messages": messages})
        return result["messages"][-1].content
    except Exception as e:
        return (
            "I say, something rather unexpected has occurred in my study! "
            f"A most peculiar error: {e}. Shall we try again, dear scholar?"
        )


# ── Gradio interface ────────────────────────────────────────────────────────

demo = gr.ChatInterface(
    fn=chat,
    title="📚 Professor Cogsworth's Study",
    description=(
        "Welcome, esteemed scholar! I am Professor Archibald Cogsworth, "
        "a humble Victorian polymath at your service. I can search for books, "
        "consult my knowledge base, perform calculations, and more. "
        "Do pose your questions!"
    ),
    examples=[
        "Can you look up books by Charles Dickens?",
        "What can you tell me about common science misconceptions?",
        "What is the square root of 1764?",
        "What day is it today?",
    ],
)

if __name__ == "__main__":
    demo.launch()
