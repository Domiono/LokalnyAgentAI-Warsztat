"""Small, conservative evidence gate for the existing GLB / glTF explanation."""
import re
from urllib.parse import urlsplit


_NEGATIVE = re.compile(
    r"\b(?:no|not|never|cannot|neither|nor|without|unsupported|except|unless|"
    r"avoid|only|excluded?|excludes|missing|fails?|failed|deprecated|older|"
    r"instead|disabled?|disables|unable|(?:does|do|is|was|were|are|has|have|had|ca|wo|would|could|should|did)n['’]t)\b|\?")
_TEXTURE = re.compile(r"\btextures?\b")
_PACKED = re.compile(r"\bsingle\s+\.glb\s+(?:binary\s+)?file\b")
_MESH = re.compile(r"\b(?:mesh(?:es)?|models?|geometry)\b")
_CONTAINS = re.compile(r"\b(?:packed|contains?|includes?|with)\b")
_EXTERNAL = re.compile(r"\b(?:separate|along with|referenced|references|external|individual)\b")
_FILE = re.compile(r"\.gltf\b")
_BINARY = re.compile(r"\.bin\b")
_SEPARATELY = re.compile(r"\bseparately\b")
_EXPORT = re.compile(r"\bexport(?:ed|ing|s)?\b")
_OPTIONAL = re.compile(r"\b(?:can|may|supports?|optionally|possible)\b")


def proof(url, rows):
    """Use one full literal sentence for each claim, never a title or a snippet."""
    host = urlsplit(url).hostname
    if host not in ("docs.blender.org", "docs.godotengine.org"):
        return []
    blender = host == "docs.blender.org"
    evidence = {}
    for row in rows[:324]:
        if not isinstance(row, str) or not 20 <= len(row) <= 1000:
            continue
        for line in re.split(r"(?<=[.!?])\s+", row.strip()):
            if not 20 <= len(line) <= 350 or not line.endswith((".", "!", "?")):
                continue
            text = line.lower()
            if not _TEXTURE.search(text):
                continue
            key = None
            if blender:
                if _PACKED.search(text) and _MESH.search(text) and _CONTAINS.search(text):
                    key = "packed"
                elif _FILE.search(text) and _BINARY.search(text) and _EXTERNAL.search(text):
                    key = "separate"
            elif re.search(r"\bgltf\b", text) and _SEPARATELY.search(text) and _EXPORT.search(text):
                key = "supported"
            if key is None:
                continue
            # A matching objection or question prevents a confident recommendation.
            if _NEGATIVE.search(text):
                return []
            if key != "supported" or _OPTIONAL.search(text):
                evidence.setdefault(key, line)
    required = ("packed", "separate") if blender else ("supported",)
    return [evidence[k] for k in required] if all(k in evidence for k in required) else []
