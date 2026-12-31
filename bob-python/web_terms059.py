"""Conservative token matching shared by live research and local follow-ups."""
import re

from public_web import fold


# Do not treat a shared five-letter prefix as proof. In particular KeyError
# must not match KeyErase. Keep version numbers and signed amounts intact.
_SUFFIXES = {"a", "e", "i", "o", "u", "y", "em", "ie", "om", "ow", "ami", "ach",
             "iem", "ej", "ego", "ych", "ym", "s", "es"}
FORMATS = {"glb", "gltf"}
# Symbol-bearing programming-language identifiers must remain whole.
# C++, C#, F# and exact two-digit language standards/versions are distinct
# from bare C, a word suffix, or malformed C+++.
_SYMBOL = r"(?<![a-z0-9_])(?:c\+\+|[cf]#)(?:[0-9]{2})?(?![a-z0-9_+#])"
_SYMBOL_FULL = re.compile(_SYMBOL)
_RESEARCH_WORDS = re.compile(_SYMBOL+r"|[a-z0-9]+")
def symbol(word):
    return bool(_SYMBOL_FULL.fullmatch(word))
def research_words(text):
    return set(_RESEARCH_WORDS.findall(fold(text)))
_LOCAL_WORDS = re.compile(_SYMBOL+r"|"
    r"(?<![a-z0-9])([-+−±]?(?:[0-9]{1,3}(?:[ '’][0-9]{3})+|[0-9]+)(?:[.,][0-9]+)*)"
    r"(?:\s*(kib|mib|gib|kb|mb|gb|tb|mhz|ghz|hz|fps|ms|s|kg|km|zl|pln|%)(?![a-z0-9/]))?"
    r"(?![a-z0-9])|[a-z0-9]+"
)


def local_words(text, *, query=False):
    """Match quantities together. A line with four apps and 8 GB is not 4 GB."""
    words = set()
    for item in _LOCAL_WORDS.finditer(fold(text)):
        number, unit = item.groups()
        if unit is None:
            words.add(item[0])
            continue
        words.add(number + " " + unit)
        if not query:
            words.update((number, unit))
    return words


def _identifier(key):
    return len(key) > 5 and key.endswith(("error", "exception", "warning"))


def _roots(word):
    if len(word) < 5 or not word.isalpha() or _identifier(word):
        return ()
    return (word,) + tuple(word[:-n] for n in (1, 2, 3) if len(word) - n >= 5 and word[-n:] in _SUFFIXES)


def match(keys, words, *, standalone=True, local=False):
    """Report exact and inflected tokens separately so quotes can be ranked."""
    exact = keys & words
    missing = keys - exact
    if standalone and (
            any(symbol(k) for k in missing)
            or keys & FORMATS and not exact & FORMATS
            or any(map(_identifier, keys)) and not any(map(_identifier, exact))
            or local and any(any(ch.isdigit() for ch in key) for key in missing)):
        return set(), set()
    similar = set()
    if missing:
        initials = {k[:5] for k in missing if len(k) >= 5}
        roots = {r for word in words if word[:5] in initials for r in _roots(word)}
        similar = {k for k in missing if any(r in roots for r in _roots(k))}
    return exact, similar
