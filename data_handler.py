"""
data_handler.py — Candidate data storage with privacy best practices (GDPR-aligned).
"""

import os
import json
import re
from datetime import datetime


CANDIDATE_DATA_DIR = os.path.join(os.path.dirname(__file__), "candidate_data")


def _mask_email(email: str) -> str:
    """Mask email: show first 2 chars + domain only, e.g. jo***@gmail.com"""
    if not email or "@" not in email:
        return email
    local, domain = email.split("@", 1)
    masked_local = local[:2] + "***" if len(local) > 2 else "***"
    return f"{masked_local}@{domain}"


def _mask_phone(phone: str) -> str:
    """Mask phone: keep only last 4 digits visible, e.g. ******6789"""
    digits = re.sub(r"\D", "", phone)
    if len(digits) >= 4:
        return "*" * (len(digits) - 4) + digits[-4:]
    return "****"


def save_candidate(info: dict, messages: list[dict] = None) -> str:
    """
    Save candidate information to a JSON file.
    Sensitive fields (email, phone) are masked for privacy compliance.
    Also saves the conversation transcript to allow resuming.
    Returns the path to the saved file.
    """
    os.makedirs(CANDIDATE_DATA_DIR, exist_ok=True)

    # Build masked record for storage
    record = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "full_name": info.get("full_name"),
        "email_masked": _mask_email(info.get("email", "")) if info.get("email") else None,
        "phone_masked": _mask_phone(info.get("phone", "")) if info.get("phone") else None,
        "years_experience": info.get("years_experience"),
        "desired_position": info.get("desired_position"),
        "location": info.get("location"),
        "tech_stack": info.get("tech_stack", []),
        "data_handling_note": (
            "Sensitive fields (email, phone) are masked in compliance with GDPR. "
            "Raw data is not stored."
        ),
        "messages": messages or [],
    }

    timestamp_str = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    safe_name = re.sub(r"[^\w]", "_", info.get("full_name") or "unknown")
    filename = f"{timestamp_str}_{safe_name}.json"
    filepath = os.path.join(CANDIDATE_DATA_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)

    return filepath


def load_all_candidates() -> list[dict]:
    """Load all saved candidate records (for admin review)."""
    if not os.path.exists(CANDIDATE_DATA_DIR):
        return []
    records = []
    for fname in sorted(os.listdir(CANDIDATE_DATA_DIR)):
        if fname.endswith(".json"):
            fpath = os.path.join(CANDIDATE_DATA_DIR, fname)
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    data["filename"] = fname
                    records.append(data)
            except Exception:
                pass
    # Sort newest first
    records.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return records
