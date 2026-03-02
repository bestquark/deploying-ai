"""Service 3: Calculator & Date/Time — Demonstrates function calling."""

import numexpr
from datetime import datetime
from langchain_core.tools import tool


@tool
def calculate(expression: str) -> str:
    """Evaluate a mathematical expression and return the result.

    Use this tool when users ask for calculations, math problems,
    or anything requiring arithmetic.

    Args:
        expression: A valid math expression, e.g. '2 + 2', '3.14 * 5**2', 'sqrt(144)'.
    """
    try:
        result = numexpr.evaluate(expression).item()
        return f"The expression '{expression}' evaluates to: {result}"
    except Exception as e:
        return f"Could not evaluate '{expression}': {e}"


@tool
def get_current_datetime() -> str:
    """Get the current date and time.

    Use this tool when users ask about today's date, the current time,
    or what day of the week it is.
    """
    now = datetime.now()
    return (
        f"Current date and time: {now.strftime('%A, %B %d, %Y at %I:%M %p')} "
        f"(local system time)"
    )
