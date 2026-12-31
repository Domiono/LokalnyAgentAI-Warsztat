"""Non-destructive edits of verified local templates. No model or render process."""
import re

import material_chat059
import template_preset
from creative_templates import expand
from local_blender059 import current, prepare, revision
from natural_chat import fold
from sketch_preview059 import EMPTY, INVALID, latest, present
from sketch_renderer059 import render


_CHANGE = re.compile(r"(?:zmien|ustaw) (?:mi )?(wymiary|szerokosc|glebokosc|wysokosc|kolor|barwe|material)"
                     r" (?:ostatniego )?szkicu 3d(?: na(?: (.+))?)?")
_COPY = re.compile(r"(?:uzyj koloru ostatniego materialu pbr do (?:ostatniego )?szkicu"
                   r"|przenies kolor ostatniego materialu pbr na (?:ostatni )?szkic) 3d")
_AXES = ("szerokosc", "glebokosc", "wysokosc", "wymiary")
_FIELDS = ("width", "depth", "height")
_SURFACES = {"drewno": "wood", "metal": "metal", "kamien": "stone",
             "tkanine": "fabric", "tkanina": "fabric"}
_LABELS = {"bench": "Ławka", "stool": "Stołek", "table": "Stół", "crate": "Skrzynia",
           "planter": "Donica", "bollard": "Słupek", "streetlamp": "Latarnia",
           "fence": "Ogrodzenie", "cabinet": "Szafka", "chair": "Krzesło"}
_SURFACE_NAMES = {"wood": "Drewno", "metal": "Metal", "stone": "Kamień", "fabric": "Tkanina",
                  "solid": "Jednolita powierzchnia"}

CUSTOM = ("Ten szkic nie odpowiada w całości szablonowi Boba. Zachowałem jego szczegóły bez zmian. "
          "Możesz zapisać receptę do dalszej edycji.")
BAD_SIZE = ("Podaj wymiar w mm, cm lub m. Szerokość od 0,12 do 12 m, głębokość od 0,12 do 5 m, "
            "wysokość od 0,15 do 8 m. Możesz też wpisać „Zmień wymiary szkicu 3D na 120x70x75 cm”.")
BAD_SURFACE = "Wybierz drewno, metal, kamień lub tkaninę."
SAME = "Szkic ma już te ustawienia. Nie utworzyłem drugiej kopii."


def request(text):
    value = " ".join(fold(text).split()).rstrip(" .!?")
    if _COPY.fullmatch(value):
        return "pbr", ""
    match = _CHANGE.fullmatch(value)
    return (match[1], match[2] or "") if match else None


def _same(a, b):
    """JSON key order and floating point round-off are immaterial. Every part counts."""
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    if type(a) in (float, int):
        return type(b) in (float, int) and abs(a-b) <= 1e-8
    return a == b


def specification(recipe):
    """Recover parameters only when they reconstruct this entire validated recipe."""
    try:
        parts = recipe["parts"]
        size = []
        for axis in range(3):
            lower = min(p["position"][axis]-p["size"][axis]/2 for p in parts)
            upper = max(p["position"][axis]+p["size"][axis]/2 for p in parts)
            size.append(round(upper-lower, 9))
        first, second = recipe["materials"][:2]
        spec = dict(zip(_FIELDS, size), kind=recipe["name"], surface=first["texture"],
                    primary_color=first["color"], secondary_color=second["color"])
        if _same(expand(spec), recipe):
            return spec
    except (ValueError, KeyError, TypeError, IndexError, OverflowError):
        pass
    from model_material067 import recover_layout
    layout=recover_layout(recipe)
    if layout:return layout[0]
    raise material_chat059.Invalid(CUSTOM)


def _linear(rgb):
    return [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb]


def _color(text):
    srgb = material_chat059.control_value("color", text)
    # Named 3D colours must match the initial 3D command. Hex and PBR values are sRGB.
    for pattern, rgb in zip(template_preset.COLORS, template_preset.RGB):
        if re.fullmatch(pattern, text):
            return list(rgb)
    return _linear(srgb)


def srgb(linear):
    return [min(1., 12.92*v if v <= .0031308 else 1.055*v**(1/2.4)-.055) for v in linear]


def _hex(linear):
    return "#" + "".join(f"{int(v*255+.5):02X}" for v in srgb(linear))


def centimetres(value):
    return f"{value*100:.4f}".rstrip("0").rstrip(".").replace(".", ",")


def dimensions(spec):
    return " × ".join(centimetres(spec[name]) for name in _FIELDS) + " cm"


def summary(spec):
    return (f"{_LABELS[spec['kind']]} {dimensions(spec)}. "
            f"{_SURFACE_NAMES[spec['surface']]}, kolor bazowy {_hex(spec['primary_color'])}.")


def describe(spec, copied):
    return (f"Nowy szkic 3D. {summary(spec)} "
            + ("Z materiału PBR przeniosłem tylko kolor. " if copied else "")
            + "Poprzedni szkic pozostaje bez zmian.")


def difference(before, after):
    """Only one supported control may change per revision. Never compare unrelated jobs."""
    changed = [key for key in _FIELDS if not _same(before[key], after[key])]
    color = not _same(before["primary_color"], after["primary_color"])
    material = before["surface"] != after["surface"]
    if (before["kind"] != after["kind"] or not _same(before["secondary_color"], after["secondary_color"])
            or sum((bool(changed), color, material)) != 1):
        raise material_chat059.Invalid(INVALID)
    if len(changed) == 1:
        key = changed[0]
        axis = ("Szerokość", "Głębokość", "Wysokość")[_FIELDS.index(key)]
        return f"{axis} zmieniła się z {centimetres(before[key])} cm na {centimetres(after[key])} cm."
    if changed:
        return f"Wymiary zmieniły się z {dimensions(before)} na {dimensions(after)}."
    if color:
        return (f"Poprzedni kolor bazowy to {_hex(before['primary_color'])}, "
                f"obecny to {_hex(after['primary_color'])}.")
    return (f"Poprzedni materiał to {_SURFACE_NAMES[before['surface']].lower()}, "
            f"obecny to {_SURFACE_NAMES[after['surface']].lower()}.")


def revise(recipe, change, db=None):
    spec = specification(recipe)
    key, value = change
    if key in _AXES:
        size = template_preset.resized([spec[k] for k in _FIELDS], _AXES.index(key), value)
        if not size:
            raise material_chat059.Invalid(BAD_SIZE)
        spec.update(zip(_FIELDS, size))
    elif key == "material":
        if value not in _SURFACES:
            raise material_chat059.Invalid(BAD_SURFACE)
        spec["surface"] = _SURFACES[value]
    elif key == "pbr":
        spec["primary_color"] = _linear(material_chat059.verified(db)["color"])
    elif key in ("kolor", "barwe"):
        spec["primary_color"] = _color(value)
    else:
        raise material_chat059.Invalid(INVALID)
    from model_material067 import expand_spec
    updated = expand_spec(recipe,spec)
    if _same(updated, recipe):
        raise material_chat059.Invalid(SAME)
    return updated, describe(spec, key == "pbr")


def edit(chat, change):
    anchor = latest(chat.db)
    if anchor is None:
        return chat.result(EMPTY)
    draft = current(chat, anchor)
    previous = revision(anchor)
    if not draft or not previous:
        return chat.result(INVALID)
    try:
        updated, answer = revise(draft["recipe"], change, chat.db)
    except material_chat059.Invalid as error:
        return chat.result(str(error))
    image = render(updated, "studio")
    saved, _ = prepare(chat, updated)
    saved["previous_sketch"] = previous
    if not current(chat, saved):
        return chat.result(INVALID)
    return present(chat, answer, saved, image)
