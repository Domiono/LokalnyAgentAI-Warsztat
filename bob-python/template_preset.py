"""Narrow deterministic supported prop requests; never execute model-generated code."""
import re
from creative_intent import explicit_creative, fold, LOCAL_ONLY
from creative_templates import expand
KINDS=("bench","stool","table","crate","planter","bollard","streetlamp","fence","cabinet","chair")
NOUN=(r"lawk(?:a|e|i|o|ami)?",r"stol(?:ek|ka|ki|ku)",r"stol(?:u|em|y|ow)?",r"skrzyni(?:a|e|i)?",r"donic(?:a|e|y|zka|zke|zki)",r"slup(?:ek|ka|ki|ku)",r"latarni(?:a|e|i)?",r"ogrodzeni(?:e|a|u)",r"szafk(?:a|e|i)",r"krzesl(?:o|a|u|e|em|ami)?")
SIZES=((1.5,.52,.86),(.38,.38,.45),(1.2,.7,.75),(.6,.4,.35),(.45,.45,.5),(.18,.18,.9),(1.2,.4,3.8),(1.8,.12,1.1),(.8,.4,.85),(.46,.52,.85))
MAT=(r"drewn(?:o|a|ian\w*)",r"metal(?:u|owy|owa|owej|owe|owego|owa\w*)?",r"kamien(?:ia|ny|na|nej|ne|nego)?",r"tkanin(?:a|y|e)")
SURF=("wood","metal","stone","fabric")
COLORS=(r"czerwon\w*",r"niebiesk\w*",r"zielon\w*",r"czarn\w*",r"bial\w*",r"brazow\w*",r"szar\w*")
RGB=((.55,.055,.04),(.055,.15,.55),(.06,.40,.16),(.035,.035,.035),(.88,.88,.84),(.31,.16,.07),(.37,.38,.39))
OTHER=r"(?:to|a|no|ok|dobrze|prosze|teraz|czy|mozesz|moglbys|moglabys|mi|chce|abys|zeby|bys|zrob(?:ic|isz|il|ila)?|stworz(?:yc|ysz|yl|yla)?|wygeneruj(?:esz)?|wygenerowac|przygotuj|przygotowac|utworz|zbuduj|generuj|wymodeluj|render|renderu|wizualizacj[aei]|(?:foto)?realistyczn(?:y|a|e|ego|ej)|studyjn(?:y|a|e|ego|ej)|w|blenderze|blendera|do|model(?:u)?|3d|rekwizyt(?:u)?|prosty|prosta|proste|prostego|prostej|parkow\w*|kolor(?:ze|u)?|z|drewna|metalu|kamienia)"

# Require a complete, unit-bearing suffix. A pair of numbers might describe
# a texture rather than a physical object and must not silently set the height.
_NUMBER = r"([0-9]{1,5}(?:[.,][0-9]{1,3})?)"
_SINGLE = re.compile(_NUMBER + r"\s*(mm|cm|m)")
_TRIPLE = r"\s*[x×]\s*".join([_NUMBER] * 3) + r"\s*(mm|cm|m)"
_SIZE = re.compile(r"(?:\s+|,\s*)(?:(?:o\s+wymiarach|wymiary|rozmiar)\s*:?\s*)?"
                   + _TRIPLE + r"[.!?]?$")
SIZE_HELP = ("Podaj szerokość × głębokość × wysokość z jedną jednostką, np. "
             "„Zrób model 3D stołu 120 × 70 × 75 cm”. Obsługuję 0,12–12 m, "
             "0,12–5 m i 0,15–8 m. Wybierz jeden prosty rekwizyt.")


def needs_size_help(text):
    return bool(re.search(r"[0-9]\s*(?:mm|cm|m)?\s*[x×]\s*[0-9]|\bwymiar(?:y|ach)\b", fold(text)))


def _normalized(text):
    value = LOCAL_ONLY.sub(" ", fold(text)).strip()
    value = re.sub(r"[\s,;]+[.!?]?$", "", value).lstrip(" ,;")
    from creative_request066 import candidate
    return candidate(re.sub(r"^i\s+", "", value))


def size_note(text):
    match = _SIZE.search(_normalized(text))
    if not match:
        return "o standardowych wymiarach"
    labels = " × ".join(n.replace(".", ",") for n in match.groups()[:3])
    return f"o wymiarach {labels} {match[4]} (szerokość × głębokość × wysokość)"


def _metres(number, unit):
    return float(number.replace(",", ".")) / {"mm": 1000, "cm": 100, "m": 1}[unit]


def _checked_size(size):
    w, d, h = size
    return size if .12 <= w <= 12 and .12 <= d <= 5 and .15 <= h <= 8 else None


def _dimensions(match):
    if match:
        return _checked_size([_metres(n, match[4]) for n in match.groups()[:3]])
    return None


def resized(size, axis, text):
    if axis == 3:
        return _dimensions(re.fullmatch(_TRIPLE, text))
    match = _SINGLE.fullmatch(text)
    if not match:
        return None
    result = list(size)
    result[axis] = _metres(*match.groups())
    return _checked_size(result)


def parse(text):
    if not isinstance(text,str) or len(text)>220 or explicit_creative(text)!="model3d":return None
    t = _normalized(text)
    match = _SIZE.search(t)
    if match:
        t = t[:match.start()]
    t = re.sub(r"[,.?!]+", " ", t).strip()
    kind=set();mat=set();color=set()
    for word in t.split():
        known=bool(re.fullmatch(OTHER,word))
        for patterns,result in ((NOUN,kind),(MAT,mat),(COLORS,color)):
            for i,p in enumerate(patterns):
                if re.fullmatch(p,word):result.add(i);known=True
        if not known:return None
    if len(kind)!=1 or len(mat)>1 or len(color)>1:return None
    k=next(iter(kind));surface=SURF[next(iter(mat))] if mat else "stone" if k==4 else "metal" if k in (5,6) else "wood"
    rgb=RGB[next(iter(color))] if color else RGB[5] if surface=="wood" else RGB[6]
    size = _dimensions(match) if match else SIZES[k]
    if not size:
        return None
    w, d, h = size
    return expand({"kind":KINDS[k],"width":w,"depth":d,"height":h,"primary_color":list(rgb),"secondary_color":[.18,.19,.20],"surface":surface})
