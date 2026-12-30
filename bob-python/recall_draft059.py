"""Read the last completed user turn without invoking any tool or model."""
import personal_memory


def last(db):
    pair = db.execute(
        "SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 2"
    ).fetchall()
    if len(pair) != 2:
        return None
    (role, reply, reset), (who, text, prior_reset) = pair
    if role != "assistant" or who != "user" or reset or prior_reset:
        return None
    if not isinstance(reply, str) or not reply.strip():
        return None
    if not isinstance(text, str) or not text.strip() or len(text) > 8000:
        return None
    if "\0" in text or personal_memory.sensitive(text):
        return None
    return text
