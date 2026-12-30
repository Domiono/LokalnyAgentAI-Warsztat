"""Load a declarative prop recipe from the explicitly selected project."""
import json
import re

from creative_recipe import validate_recipe
from json_format052 import validate as strict_json
from local_blender059 import plan
from program_adapters import safe_path

CAP = 65536
COMMAND = re.compile(
    r"(?iu)(?:wczytaj|zaimportuj|otw[óo]rz)\s+(?:mi\s+)?(?:lokalnie\s+)?"
    r"(?:recept[ęe]\s+(?:3d|blendera)|szkic\s+3d)(?:\s+z\s+(?:pliku|projektu))?(?:\s+(.*))?")
PART = re.compile(r"(?iu)[a-z0-9ąćęłńóśźż_() .-]+")
HELP = "Podaj plik JSON w wybranym projekcie, np. „Wczytaj receptę 3D z pliku recipe.json”."
INVALID = ("Nie wczytałem recepty 3D. Sprawdź plik JSON w projekcie. "
           "Obsługuję UTF-8 do 64 KiB, do 8 materiałów i do 40 części, bez powtórzonych pól.")


def request(text, command=COMMAND):
    match = command.fullmatch(text.strip())
    if not match:
        return None
    raw = (match[1] or "").strip().rstrip("?!")
    if raw.endswith("."):
        raw = raw[:-1]
    if len(raw) >= 2 and raw[0] + raw[-1] in ('""', "„”", "''"):
        raw = raw[1:-1]
    return raw


def valid_path(raw):
    parts = raw.split("/")
    return (len(raw) <= 160 and raw.lower().endswith(".json") and len(parts) <= 8
            and all(PART.fullmatch(part) and not part.startswith((".", " "))
                    and not part.endswith((".", " ")) for part in parts))


def decode_json(raw, cap):
    if not 0 < len(raw) <= cap:
        raise ValueError("Rozmiar recepty")
    text = raw.decode("utf-8-sig")
    strict_json(text)
    return json.loads(text)


def decode(raw):
    return validate_recipe(decode_json(raw, CAP))


def load(chat, path):
    if not valid_path(path):
        return chat.result(HELP)
    try:
        file = safe_path(chat.s.w.root, path, {".json"})
        with file.open("rb") as stream:
            recipe = decode(stream.read(CAP+1))
    except (ValueError, KeyError, TypeError, OSError, RecursionError, OverflowError):
        return chat.result(INVALID)
    count = len(recipe["materials"])
    description = (f"Wczytałem lokalną receptę 3D. Model składa się z {len(recipe['parts'])} części "
                   f"i korzysta z {count} " + ("materiału." if count == 1 else "materiałów."))
    return plan(chat, recipe, description)
