"""Read-only RAM scenarios plus an explicit release for the GUI's own managed engine."""
from decimal import Decimal
import re

from model_profiles import PROFILES, estimated_ram, available_windows_ram
from natural_chat import fold

GIB = 1024**3
GB = 1_000_000_000
OPTIONS = (
    ("Bielik 1,5B · rozmowa","bielik15"),
    ("Qwen3 4B · rozmowa","4"),
    ("Bielik 4,5B Q4 · rozmowa","bielik45q4"),
    ("Qwen3 4B · kodowanie","code4"),
    ("Qwen Coder 7B · kodowanie","7"),
)
RELEASED = ("Zatrzymałem lokalny model. Plik i rozmowa pozostały na miejscu. "
            "Uruchomię model ponownie, gdy będzie potrzebny.")
IDLE = "Lokalny model jest już wyłączony. Pliki i rozmowa pozostały na miejscu."


def request(text):
    if not isinstance(text,str) or len(text)>140:
        return None
    t = re.sub(r"\s+", " ", fold(text)).rstrip(" .?!")
    t = re.sub(r"^(?:bob,? |prosze )+", "", t)
    if t in ("zwolnij model z ram", "zwolnij model z ram-u", "zwolnij ram modelu",
             "wylacz lokalny model", "zatrzymaj model rozmowy"):
        return "release",None
    if t in ("porownaj modele", "porownaj modele pod katem ram", "jaki model sie zmiesci",
             "ktory model zmiesci sie w ram", "ile ram potrzeba na modele"):
        return "compare",None
    match = re.fullmatch(r"(?:(?:porownaj modele|co uruchomie|jaki model (?:sie zmiesci|wybrac)) "
                         r"(?:przy|z|na)|mam) ([0-9]{1,3}(?:[.,][0-9]{1,3})?) *(gb|gib)"
                         r"(?: wolnego)? ram(?:-?u)?(?:[, ?]+(?:co uruchomie|jaki model wybrac|co sie zmiesci))?",t)
    if not match:
        return None
    n = Decimal(match[1].replace(",","."))
    amount = int(n * (GB if match[2]=="gb" else GIB))
    return ("compare",amount) if amount else ("invalid",None)


def summary(amount, hypothetical, running=False):
    if amount is None or amount<=0:
        return "Nie odczytałem dostępnego RAM-u. Mogę policzyć przykład, np. „Co uruchomię przy 5 GB RAM?”."
    lines = [("Symulacja" if hypothetical else "Odczyt systemu") +
             f" · {amount/GB:.2f} GB ({amount/GIB:.2f} GiB) wolnego RAM-u."]
    if running and not hypothetical:
        lines.append("Silnik już pracuje. Porównuję pozostały RAM. Po zatrzymaniu odczyt będzie inny.")
    for label, key in OPTIONS:
        need = estimated_ram(PROFILES[key].size)
        gap = amount-need
        # Round conservatively: avoid displaying 0.00 for a tiny shortfall.
        status = "zapas" if gap>=0 else "brakuje"
        display = "<0.01" if 0<abs(gap)<GIB/100 else f"{abs(gap)/GIB:.2f}"
        lines.append(f"• {label} · ok. {need/GIB:.2f} GiB, {status} {display} GiB.")
    if amount < estimated_ram(PROFILES["code4"].size):
        lines.append("Do kontroli projektu bez dużego modelu wpisz „Sprawdź składnię projektu”.")
    lines.append("To szacunki dla jednego modelu. Nie pobrałem ani nie uruchomiłem modelu.")
    return "\n".join(lines)


def handle(model, req):
    from managed_engine import ManagedEngine
    action,amount = req
    owned = isinstance(model, ManagedEngine)
    if action=="invalid":
        return "Podaj dodatnią ilość wolnego RAM-u, np. 5 GB."
    if action=="compare":
        if amount is not None:
            return summary(amount,True)
        return summary(available_windows_ram(),False,owned and model.is_ready())
    if action!="release":
        raise ValueError("Nieznana operacja.")
    if not owned:
        if model is not None and getattr(model,"text_available",True):
            return "Nie zarządzam tym procesem modelu. Nie zatrzymałem zewnętrznego silnika."
        return IDLE
    if not model.is_ready():
        return IDLE
    if model.active != model.preferred:
        return "Trwa praca z modelem programistycznym. Nie przerwałem zadania."
    try:
        model.stop()
    except (OSError,ValueError):
        return "Nie potwierdziłem zatrzymania modelu. Sprawdź stan silnika."
    return RELEASED if not model.is_ready() else "Nie potwierdziłem zatrzymania modelu."
