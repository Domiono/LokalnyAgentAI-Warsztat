"""Non-content checks for the synthetic forest prompts used in engine CI.

No prompt, answer, model payload or sample word is stored in this report.
A topical clue is weaker than a human judgment of the sentence.
"""
from pathlib import Path
import re
import sys
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bob-python"))
import writing_check059  # noqa: E402

_LIST_MARK = re.compile(r"(?m)^[ \t]*(?:(?:[0-9]{1,3}[.)]|[-*+•#>]+)[ \t]+)+")
_LOOP = re.compile(r"([^\W\d_]{1,4})\1\1", re.I)
_FOREST = re.compile(
    r"(?i)(?:las|lasu|lasy|lasem|lasach|lasów|lesie|leśn\w*|puszcz\w*|bór|boru|borze|borach)"
)
_TREE = re.compile(
    r"(?i)(?:drzew\w*|dęb\w*|dąb|sosn\w*|świerk\w*|buk\w*|brzoz\w*|igł\w*|igl\w*|papro\w*|"
    r"gałę\w*|gał[ąa]ź\w*|mech|mch\w*|listow\w*|liś\w*|szyszk\w*)"
)


def writing_evidence(text, expected=5, previous=None):
    raw = unicodedata.normalize("NFC", text.strip())
    notice = raw.startswith(("Nie dotrzymałem limitu.", "Nie uzyskałem samodzielnego tekstu",
                             "Nie uzyskałem pełnego zdania.",
                             "Nie udało", "Model osiągnął", "Odpowiedź była za długa"))
    candidate = raw.split("\n\n", 1)[-1] if notice and "\n\n" in raw else ("" if notice else raw)
    cleaned = _LIST_MARK.sub("", candidate)
    markup = cleaned != candidate or any(mark in candidate for mark in ("*", "_", chr(96), "#", "•"))
    # Standalone markers, quotes and punctuation are not counted as words.
    lexical = writing_check059.count(cleaned)
    terms = [word.casefold() for word in re.findall(r"[^\W\d_]+", cleaned)]
    loop = bool(_LOOP.search(cleaned)) or any(x == y for x, y in zip(terms, terms[1:]))
    direct = any(_FOREST.fullmatch(w) for w in terms)
    clue = any(_TREE.fullmatch(w) for w in terms)
    meta = bool(candidate) and not writing_check059.usable(candidate)
    repeated = previous is not None and raw == unicodedata.normalize("NFC", previous.strip())
    return {
        "lexical_words": lexical,
        "distinct_terms": len(set(terms)),
        "has_markup": markup,
        "length_notice": notice,
        "model_commentary": meta,
        "repetition": loop,
        "same_as_previous": repeated,
        "word_list": writing_check059.word_list(cleaned),
        "word_limit_met": lexical == expected and not (notice or meta or loop),
        "forest_cue": "explicit" if direct else "related" if clue else "unconfirmed",
    }


if __name__ == "__main__":
    good = writing_evidence("„Las szumi cicho o zmroku.”")
    assert good["word_limit_met"] and good["forest_cue"] == "explicit"
    marked = writing_evidence("**Drzewa** szumią w ciszy nocy.")
    assert marked["word_limit_met"] and marked["has_markup"] and marked["forest_cue"] == "related"
    four = writing_evidence("1. Las szumi w nocy.")
    assert four["lexical_words"] == 4 and not four["word_limit_met"]
    wrong = writing_evidence("Mkną pociągi po srebrnych torach.")
    assert wrong["word_limit_met"] and wrong["forest_cue"] == "unconfirmed"
    listed = "Cisza, spokój, zieleń, skarby, natura."
    assert not writing_evidence(listed)["same_as_previous"]
    repeated = writing_evidence(listed, previous=unicodedata.normalize("NFD", listed))
    assert repeated["word_list"] and repeated["same_as_previous"] and repeated["word_limit_met"]
    assert not good["word_list"] and not good["same_as_previous"]
    assert not writing_evidence("Las las las las las.")["word_limit_met"]
    assert not writing_evidence("Nie dotrzymałem limitu.\n\nLas szumi w ciszy nocy.")["word_limit_met"]
    assert writing_evidence("Nie uzyskałem pełnego zdania. Model podał wyliczenie.")["length_notice"]
    assert not writing_evidence("„Piękny las” (dodano 3 słowa)")["word_limit_met"]
    print("PASS writing_evidence059")
