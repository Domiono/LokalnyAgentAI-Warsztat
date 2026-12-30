"""Explicit material parameters and single-field revisions of verified local maps."""
import re

from material_jobs import preset, validate
from natural_chat import fold
from pbr_verify054 import READ_ERRORS, read_latest

KEY = (r"kolor(?:ze|u)?|barw(?:a|e|ie)|szorstkosc(?:i)?|chropowatosc(?:i)?|roughness|"
       r"skal(?:a|e|i)|scale|ziarn(?:o|a|ie)|seed|rozdzielczosc(?:i)?|rozmiar")
FIELD = re.compile(rf"\b({KEY})\b\s*(?:(?:na\b|[:=])\s*)?")
CHANGE = re.compile(rf"(?:zmien|ustaw)\s+({KEY})\s+"
                    r"(?:(?:ostatniego )?materialu|(?:ostatniej )?tekstury)(?: pbr)?"
                    r"\s+na\s+(.+)")
END = r"(?=$|\s|[!?;]|[,.](?![0-9]))"
SIZE = r"([0-9]{1,5})(?:\s*[x×]\s*([0-9]{1,5}))?(?:\s*(?:px|pikseli|piksele))?"
BARE_SIZE = re.compile(r"(?<![a-z0-9])" + SIZE + END)
BARE_COLOR = re.compile(r"(#[a-f0-9]{6})" + END)
VALUES = {
    "color": re.compile(r"(#[a-f0-9]{6}|[a-z]+)" + END),
    "roughness": re.compile(r"([0-9]{1,3}(?:[.,][0-9]{1,3})?)(?:\s*(%|procent))?" + END),
    "scale": re.compile(r"([0-9]{1,2})" + END),
    "seed": re.compile(r"([0-9]{1,10})" + END),
    "resolution": re.compile(SIZE + END),
}
HINTS = {
    "color": "Podaj jeden kolor, np. #8C552D lub zielony.",
    "roughness": "Podaj jedną szorstkość od 0,1 do 1 lub od 10% do 100%.",
    "scale": "Podaj jedną skalę wzoru jako liczbę całkowitą od 1 do 8.",
    "seed": "Podaj jedno ziarno jako liczbę całkowitą od 0 do 2147483647.",
    "resolution": "Wybierz jedną kwadratową teksturę 256, 512 lub 1024 px.",
}
COLORS = {
    "czerwon": "BD3025", "niebiesk": "3766AC", "zielon": "38764D", "bial": "F0F0EE",
    "czarn": "17191C", "szar": "83878A", "brazow": "87502F", "zolt": "EFC33F",
    "pomaranczow": "DF7930", "bezow": "CFBEA3",
}
LABELS = {"asphalt": "asfalt", "brick": "cegła", "concrete": "beton", "wood": "drewno",
          "stone": "kamień", "metal": "metal", "fabric": "tkanina", "sand": "piasek"}
NO_MATERIAL = "Najpierw utwórz materiał PBR. Potrzebuję zapisanego, sprawdzonego zestawu czterech map."


class Invalid(ValueError):
    pass


def _key(word):
    if word.startswith(("kolor", "barw")):
        return "color"
    if word.startswith(("szorst", "chrop", "rough")):
        return "roughness"
    if word.startswith(("skal", "scale")):
        return "scale"
    if word.startswith(("ziarn", "seed")):
        return "seed"
    return "resolution"


def _value(key, match):
    if not match:
        raise Invalid(HINTS[key])
    word = match[1]
    if key == "color":
        if word.startswith("#"):
            raw = word[1:]
        else:
            raw = next((v for stem, v in COLORS.items()
                        if re.fullmatch(stem + r"(?:y|i|a|e|ym|im|ego|ej|iej|ie)", word)), None)
            if raw is None:
                raise Invalid(HINTS[key])
        return [int(raw[i:i+2], 16)/255 for i in (0, 2, 4)]
    if key == "roughness":
        number = float(word.replace(",", ".")) / (100 if match[2] else 1)
        if .1 <= number <= 1:
            return number
    else:
        number = int(word)
        if key == "scale" and 1 <= number <= 8:
            return number
        if key == "seed" and 0 <= number <= 2147483647:
            return number
        if key == "resolution" and number in (256, 512, 1024) and (not match[2] or int(match[2]) == number):
            return number
    raise Invalid(HINTS[key])


def change(text):
    match = CHANGE.fullmatch(fold(text).rstrip(" .!?"))
    return (_key(match[1]), match[2]) if match else None


def controls(text, *, strict=False):
    """Consume named values first. A seed of 1024 must not change the resolution."""
    t = fold(text)
    found = {}
    remaining = list(t)

    def store(key, match, start):
        if key in found:
            raise Invalid(HINTS[key])
        found[key] = _value(key, match)
        remaining[start:match.end()] = " "*(match.end()-start)

    for marker in FIELD.finditer(t):
        key = _key(marker[1])
        store(key, VALUES[key].match(t, marker.end()), marker.start())
    for match in BARE_COLOR.finditer("".join(remaining)):
        store("color", match, match.start())
    if "#" in remaining:
        raise Invalid(HINTS["color"])
    rest = "".join(remaining)
    for match in BARE_SIZE.finditer(rest):
        store("resolution", match, match.start())
    if re.search(r"\b[0-9]+(?:\s*[x×]|\s*k\b)|\b[0-9]{2,}\b", "".join(remaining)):
        raise Invalid(HINTS["resolution"])
    if strict and re.sub(r"\b(?:i|oraz|o|w|z|ze)\b|[\s,;.]","", "".join(remaining)):
        raise Invalid("Po nazwie szkicu podaj tylko kolor, szorstkość, skalę, ziarno lub rozdzielczość.")
    return found


def parse(text, kind):
    return validate({**preset(kind, 512, 42), **controls(text)})


def control_value(key, text):
    return _value(key, VALUES[key].fullmatch(text))


def verified(db):
    recipe = {}
    try:
        record = read_latest(db, recipe_out=recipe)
        if record is None or record[2] != 4:
            raise ValueError("unverified")
        return validate(recipe)
    except READ_ERRORS:
        raise Invalid(NO_MATERIAL) from None


def revise(db, update):
    key, text = update
    value = control_value(key, text)
    return validate({**verified(db), key: value})


def describe(recipe):
    n = recipe["resolution"]
    rgb = "".join(f"{int(v*255+.5):02X}" for v in recipe["color"])
    rough = f"{recipe['roughness']*100:.3f}".rstrip("0").rstrip(".").replace(".", ",")
    return (f"Wygenerowałem cztery mapy materiału PBR „{LABELS[recipe['kind']]}” {n}×{n}. "
            f"Kolor #{rgb}, szorstkość {rough}%, skala {int(recipe['scale']+.5)}, ziarno {recipe['seed']}.")


def generate(chat, text=None, kind=None, update=None):
    try:
        recipe = revise(chat.db, update) if update else parse(text, kind)
    except Invalid as exc:
        return chat.result(str(exc))
    return save(chat, recipe)


def save(chat, recipe, note=""):
    job = chat.s.materials.prepare(recipe)
    report = chat.s.materials.render(job["job_id"])
    k, n = recipe["kind"], recipe["resolution"]
    chat.s.m.add_verified("Materiał PBR "+k, "Sprawdzony lokalny generator: cztery mapy; rozdzielczość "+str(n)+".",
                          {"result": "success", "source": "Local material generator", "job_id": job["job_id"]})
    return chat.result(describe(recipe)+note, material_job=job["job_id"], report=report,
                       anchor={"kind": "material", "material": k, "size": n})
