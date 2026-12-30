"""Photo requests from chat. Never select an executable, checkpoint or remote host."""
import re
import unicodedata

import personal_memory
from creative_intent import LOCAL_ONLY, local_only, photo_prompt, fold
from photo_jobs import validate_photo


SEED_HELP = "Podaj jedno ziarno od 0 do 2147483647 na końcu opisu, np. „Zrób zdjęcie lasu, ziarno 17”."
PROMPT_HELP = "Opis obrazu musi mieć od 3 do 1000 znaków. Nie skracam go automatycznie."
PRIVATE = "Opis może zawierać dane prywatne lub klucz. Usuń je i ponów prośbę."
UNAVAILABLE = ("Na komputerze mam lokalny profil SD-Turbo. Nie uruchomiłem innego generatora "
               "ani nie wysłałem opisu.")
NEXT_STEP = ("Zapisz photo.json pod poprzednią odpowiedzią. Na komputerze możesz też "
             "wypełnić formularz SD-Turbo i sprawdzić opis przed zatwierdzeniem.")
_SEED = re.compile(r"(?i)(?<![\s,;])[\s,;]+(?:ziarno|seed)\b\s*(?:[=:]\s*|numer\s+)?([0-9]{1,10})[.!?]?\Z")
_BAD_SEED = re.compile(r"(?i)\b(?:ziarno|seed)\b(?=\s*(?:[0-9=:±+\-]|numer\b|$))|[,;]\s*(?:ziarno|seed)\b")
_EMAIL = re.compile(r"[^\s@]{1,64}@[a-z0-9._-]{1,192}\.[a-z]{2,}")
_PHONE = re.compile(r"(?<![0-9])(?:\+?48[ .-]?)?(?:[0-9]{3}[ .-]?){2}[0-9]{3}(?![0-9])")
_OTHER_ENGINE = re.compile(r"\b(?:z-image(?:-turbo)?|(?:bez|nie)\s+sd-turbo)\b")


def _clean(text):
    if local_only(text):
        text = LOCAL_ONLY.sub(" ", unicodedata.normalize("NFC", text))
    text = " ".join(text.split())
    return re.sub(r" [.!?]+$", "", text).strip(" ,;")


def sensitive(text):
    # A legitimate nine-digit seed is not a phone number.
    plain = fold(_SEED.sub("", _clean(text)))
    plain = "".join(c for c in plain if unicodedata.category(c) != "Cf")
    return personal_memory.sensitive(plain) or bool(_EMAIL.search(plain) or _PHONE.search(plain))


def parse(text):
    value = _clean(text)
    match = _SEED.search(value)
    seed = int(match[1]) if match else 42
    if match:
        value = value[:match.start()].strip(" ,;")
    if seed > 2147483647 or _BAD_SEED.search(value):
        raise ValueError(SEED_HELP)
    if sensitive(text):
        raise ValueError(PRIVATE)
    if local_only(text) and _OTHER_ENGINE.search(fold(value)):
        raise ValueError(UNAVAILABLE)
    prompt, corrected = photo_prompt(value)
    try:
        # Match the UTF-16 limit of the Android form. Never split a surrogate pair.
        if len(prompt.encode("utf-16-le")) > 2000 or "\x7f" in prompt:
            raise ValueError(PROMPT_HELP)
        recipe = validate_photo(prompt, 4, seed)
    except ValueError as exc:
        raise ValueError(PROMPT_HELP) from exc
    return recipe, corrected


def checked(anchor):
    if not isinstance(anchor, dict) or anchor.get("kind") != "local_photo":
        return None
    recipe = anchor.get("recipe")
    if not isinstance(recipe, dict):
        return None
    try:
        value = validate_photo(recipe["prompt"], recipe["steps"], recipe["seed"])
        if (value == recipe and type(recipe["width"]) is int and type(recipe["height"]) is int
                and len(value["prompt"].encode("utf-16-le")) <= 2000
                and not re.search(r"[\x00-\x1f\x7f]", value["prompt"]) and not sensitive(value["prompt"])):
            return value
    except (KeyError, TypeError, ValueError):
        pass
    return None


def plan(chat, text, tool):
    try:
        recipe, corrected = parse(text)
    except ValueError as exc:
        return chat.result(str(exc))
    prefix = "Zakładam, że chodzi o zdjęcie blondynki. " if corrected else ""
    if local_only(text):
        answer = (prefix + "Przygotowałem lokalny opis obrazu 512 × 512. "
                  + f"Ziarno {recipe['seed']}. Nie wysłałem danych ani nie uruchomiłem generatora.")
        return chat.result(answer, anchor={"kind": "local_photo", "recipe": recipe},
                           recipe=recipe, tool=tool)
    chat.ensure_remote_available()
    chat.s.photos.prepare(recipe["prompt"], recipe["steps"], recipe["seed"])
    return chat.stage(tool, recipe, prefix + f"Ziarno {recipe['seed']}. ")


IMPORT = re.compile(
    r"(?iu)(?:wczytaj|zaimportuj|otw[óo]rz)\s+(?:mi\s+)?(?:lokalnie\s+)?"
    r"opis\s+(?:obrazu|zdj[ęe]cia)(?:\s+z\s+(?:pliku|projektu))?(?:\s+(.*))?")
IMPORT_HELP = "Podaj plik JSON w wybranym projekcie, np. „Wczytaj opis obrazu z pliku photo.json”."
INVALID = ("Nie wczytałem opisu obrazu. Sprawdź UTF-8, wielkość do 8 KiB, profil 512 × 512 "
           "i brak danych prywatnych w opisie.")


def import_path(text):
    from recipe_import059 import request
    return request(text, IMPORT)


def load(chat, path):
    from program_adapters import safe_path
    from recipe_import059 import valid_path, decode_json
    if not valid_path(path):
        return chat.result(IMPORT_HELP)
    try:
        file = safe_path(chat.s.w.root, path, {".json"})
        with file.open("rb") as stream:
            anchor = {"kind": "local_photo", "recipe": decode_json(stream.read(8193), 8192)}
        recipe = checked(anchor)
        if recipe is None:
            return chat.result(INVALID)
    except (ValueError, KeyError, TypeError, OSError, RecursionError, OverflowError):
        return chat.result(INVALID)
    description = ("Wczytałem lokalny opis obrazu 512 × 512. "
                   + f"Ziarno {recipe['seed']}. Nie wysłałem danych ani nie uruchomiłem generatora.")
    return chat.result(description, anchor=anchor)
