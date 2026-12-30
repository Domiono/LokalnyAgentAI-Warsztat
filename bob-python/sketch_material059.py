"""Generate a separate set of PBR maps from a numbered material of a verified local recipe."""
import re

import material_chat059
from local_blender059 import current
from material_chat059 import Invalid
from material_jobs import preset, validate
from natural_chat import fold
from sketch_edit059 import srgb
from sketch_preview059 import latest, EMPTY, INVALID

_COMMAND = re.compile(
    r"(?:zrob|stworz|przygotuj|wygeneruj|utworz) (?:mi )?(?:teksture|material|mapy) pbr "
    r"(?:dla|do|z) (?:(?:(pierwszego|drugiego|trzeciego) materialu|materialu (?:nr )?([0-9]{1,3})) )?"
    r"(?:ostatniego )?szkicu 3d(?:[ ,;]+(.+))?")
_ORDINALS = {"pierwszego": 1, "drugiego": 2, "trzeciego": 3}
MISSING = "Wybierz materiał istniejący w tym szkicu. Numeracja zaczyna się od 1."
SOLID = "Ten materiał ma jednolity kolor. Wybierz powierzchnię z wzorem drewna, metalu, kamienia lub tkaniny."
ROUGH = "Ten materiał ma szorstkość poniżej 10%. Wybierz wartość dla map, np. „szorstkość 12%”."


def request(text):
    match = _COMMAND.fullmatch(" ".join(fold(text).split()).rstrip(" .!?"))
    if not match:
        return None
    return _ORDINALS.get(match[1], int(match[2] or 1)), match[3] or ""


def recipe(chat, source):
    anchor = latest(chat.db)
    if anchor is None:
        raise Invalid(EMPTY)
    draft = current(chat, anchor)
    if not draft:
        raise Invalid(INVALID)
    number, controls = source
    materials = draft["recipe"]["materials"]
    if not 1 <= number <= len(materials):
        raise Invalid(MISSING)
    material = materials[number-1]
    if material["texture"] == "solid":
        raise Invalid(SOLID)
    # Match the default detail scale, seed and resolution of Bob's Blender script.
    result = preset(material["texture"], 256, 1234)
    result.update(color=srgb(material["color"]), roughness=material["roughness"])
    result.update(material_chat059.controls(controls, strict=True))
    if result["roughness"] < .1:
        raise Invalid(ROUGH)
    return validate(result)


def generate(chat, source):
    try:
        selected = recipe(chat, source)
    except Invalid as error:
        return chat.result(str(error))
    note = f" Podstawą był materiał nr {source[0]} ze szkicu 3D. Szkic pozostaje bez zmian."
    return material_chat059.save(chat, selected, note)
