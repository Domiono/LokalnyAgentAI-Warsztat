"""Read-only chat routes. Context comes from a validated, immediate tool result."""
import everyday059
import advice059
import re
from natural_chat import fold


def reply(chat, text, anchor):
    feedback = advice059.reply(chat, text, anchor)
    if feedback is not None:
        return feedback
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

# Only use the immediate previous assistant turn. Quoted words are context,
# not a request to search or execute anything from that answer.
def clarification(text, previous):
    if not isinstance(previous,str) or not previous:return False
    t=fold(text.strip()).rstrip(" .!?")
    m=re.fullmatch(r'(?:co to znaczy|co masz na mysli|co to oznacza|wyjasnij)(?:\s+["„“]([^"”]+)["”])?',t)
    return bool(m and (m.group(1) is None or m.group(1).strip() in fold(previous)))

def clarify_template(text, previous):
    if (clarification(text,previous) and "model" in fold(previous) and "3d" in fold(previous)
            and "szablon" in fold(previous) and "dalszego dopracowania" in fold(previous)):
        return ("Chodzi o to, że gotowe szablony tworzą prostą siatkę 3D z wymiarami i materiałami. "
                "Model o nietypowym kształcie wymaga dodatkowego modelowania, dopasowania geometrii "
                "i tekstur w Blenderze. Mogę przygotować szkic i receptę; nie gwarantuję gotowego realistycznego modelu.")
    return None
