"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern matches staff IDs: letter E followed by exactly 3 digits (case-insensitive)
STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    if not found_ids:
        return None
    
    # Compare each found ID to the asker's (case-insensitive)
    asker_upper = asker_id.upper()
    for found_id in found_ids:
        if found_id.upper() != asker_upper:
            return {
                "title": "Access Denied",
                "reason": "You can only view your own claims"
            }
    
    return None
