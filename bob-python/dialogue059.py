"""Read-only chat routes. Context comes from a validated, immediate tool result."""
import everyday059


def reply(chat, text, anchor):
    previous = None
    if isinstance(anchor, dict) and anchor.get("kind") == "everyday059":
        previous = anchor.get("context")
    result = everyday059.run(text, previous)
    if result is None:
        return None
    answer, context = result
    chat.add("user", text)
    evidence = {"kind": "everyday059", "context": context} if context else None
    return chat.result(answer, anchor=evidence)
