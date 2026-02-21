"""
utils.py — Helper utilities for the TalentScout Hiring Assistant.
"""

EXIT_KEYWORDS = {"exit", "quit", "bye", "goodbye", "end", "stop", "cancel"}


def detect_exit(user_text: str) -> bool:
    """Return True if the user's message contains an exit keyword."""
    cleaned = user_text.strip().lower()
    # Check exact match or if the message starts with an exit keyword
    words = set(cleaned.split())
    return bool(words & EXIT_KEYWORDS) or cleaned in EXIT_KEYWORDS


def get_avatar(role: str) -> str:
    """Return avatar emoji for a given role."""
    return "🤖" if role == "assistant" else "👤"


def format_transcript(messages: list[dict]) -> str:
    """
    Format LangChain message history as a readable transcript string
    for use in the info extraction prompt.
    """
    lines = []
    for msg in messages:
        role = msg.get("role", "unknown").capitalize()
        content = msg.get("content", "").strip()
        if content:
            lines.append(f"{role}: {content}")
    return "\n".join(lines)


def build_candidate_display(info: dict) -> dict:
    """
    Return a display-friendly version of candidate info for the sidebar.
    Replaces None/empty values with a placeholder.
    """
    placeholder = "—"
    tech = info.get("tech_stack")
    tech_display = ", ".join(tech) if tech else placeholder
    return {
        "👤 Name": info.get("full_name") or placeholder,
        "📧 Email": info.get("email") or placeholder,
        "📞 Phone": info.get("phone") or placeholder,
        "🗓️ Experience": (
            f"{info.get('years_experience')} yrs" if info.get("years_experience") else placeholder
        ),
        "💼 Position": info.get("desired_position") or placeholder,
        "📍 Location": info.get("location") or placeholder,
        "🛠️ Tech Stack": tech_display,
    }
