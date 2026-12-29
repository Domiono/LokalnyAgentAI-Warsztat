"""Conservative explicit creative-intent routing before generic error keywords."""
import re,unicodedata
def fold(s):
    return ''.join(c for c in unicodedata.normalize("NFKD",s.lower().replace("ł","l")) if not unicodedata.combining(c))
CREATE=re.compile(r"^(?:(?:to|a|no|ok|dobrze|prosze|teraz)[, ]+)*(?:(?:czy )?(?:mozesz|moglbys|moglabys)\s+(?:mi\s+)?|chce\s+(?:(?:abys|zeby|bys)\s+)?)?(?:zrob(?:ic|isz|il|ila)?|stworz(?:yc|ysz|yl|yla)?|wygeneruj(?:esz)?|wygenerowac|przygotuj|przygotowac|narysuj|namaluj|utworz|zbuduj|generuj)\b\s*")
MEDIA=re.compile(r"\b(?:zdjec\w*|fotografi\w*|fotk\w*|obraz\w*|portret\w*|ilustracj\w*|render\w*)\b")
MODEL=re.compile(r"\b(?:model\w*\s+3d|3d\s+model\w*|rekwizyt\w*)\b")
MATERIAL=re.compile(r"\b(?:tekstur\w*|material\w*\s+pbr|pbr)\b")
PROGRAM=re.compile(r"\b(?:kod|skrypt|program|programu|aplikacj\w*|funkcj\w*|plik\w*|modul\w*|narzedz\w*|generator\w*)\b|\.(?:py|gd|java)\b")
TYPO=re.compile(r"(?iu)\bb(?:łąd|lad|ląd)\s+kobiety\b")
def explicit_creative(text):
    t=fold(text.strip()); match=CREATE.match(t)
    if not match:return None
    tail=t[match.end():]
    if re.match(r"^(?:zeby|aby|tak\s+zeby|cos\s+(?:ze|z)|co\s+z)\b",tail):
        return "diagnosis" if re.search(r"\bnie\s+(?:znik\w*|przenik\w*|zacin\w*|dzial\w*|wyswietl\w*|drg\w*)\b",tail) else "photo_clarify" if MEDIA.search(tail) else None
    hits=[(m.start(),kind,m) for pattern,kind in ((MATERIAL,"material"),(MODEL,"model3d"),(MEDIA,"image_real")) if (m:=pattern.search(tail))]
    if not hits:return None
    _,kind,hit=min(hits,key=lambda h:h[0]);prefix=tail[:hit.start()]
    if len(prefix.split())>7 or PROGRAM.search(prefix):return None
    if kind=="image_real":
        if re.search(r"\b(?:blad|bledu|bledy|problem|awari\w*)\b",tail) and re.search(r"\b(?:program\w*|aplikacj\w*|ekran\w*|kod\w*|plik\w*)\b",tail):return "photo_clarify"
        return "image" if re.search(r"\b(?:szybki\w*|sd-turbo|szkic\w*)\b",tail) else kind
    return kind
def photo_prompt(text):
    changed=TYPO.sub("blondynki",text)
    return changed,changed!=text
def next_step_question(text):
    return bool(re.search(r"\b(?:co mam (?:zrobic|kliknac)|to znaczy|opisz dokladniej|co dalej|jak to zrobic|gdzie (?:kliknac|wpisac))\b",fold(text)))
