"""Review-only workshop suggestions; known parser intent needs no model."""
import re
import creative_intent,artifact_intent065
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from intent_audit066 import route,LABELS,combined_risk
import task_router

def result(tool,task,reason,origin,destination):
    labels={**task_router.LABELS,"chat":"Rozmowa","research":"Publiczny research","image":"Obraz / ilustracja"}
    return {"tool":tool,"label":labels[tool],"prompt":task,"reason":reason,"evidence":origin,"destination":destination}

def known(task):
    if not isinstance(task,str) or not 2<=len(task)<=1200:raise ValueError("Wpisz zadanie 2–1200 znaków.")
    # No model or forwarding when input is clearly sensitive, mixed or ambiguous.
    if sensitive(task) or scrub(task)!=task:return result("unclear","","Zadanie może zawierać dane poufne. Nie przekazuję go modelowi ani do narzędzia.","hold","none")
    if combined_risk(task) or re.search(r"\b(?:i|oraz|nastepnie|potem)\s+(?:usun|zapisz|nadpisz|uruchom|wyslij|opublikuj|zainstaluj|pobierz|przenies|zmien)\b",fold(task)):
        return result("unclear",task,"Połączono różne działania. Rozdziel odczyt i zmianę na osobne polecenia.","hold","none")
    art=artifact_intent065.request(task)
    if art and art[2]:return result("unclear",task,"Rozmiar modelu jest niejednoznaczny. W rozmowie wybierz, czy chodzi o wymiary, czy metadane.","hold","none")
    kind,names=route(task)
    if kind=="F":return None
    if kind=="E":
        intent=creative_intent.explicit_creative(task)
        tool="image" if intent in ("image","image_real") else intent
        # Offline/no-publication constraints stay on the original chat path.
        dest="chat" if tool=="image" or creative_intent.local_only(task) or creative_intent.engine_choice(task)=="conflict" else tool
    else:
        tool={"A":"chat","B":"research","C":"analysis","D":"programming"}[kind]
        dest="chat"
    return result(tool,task,"Rozpoznano istniejącą regułę: "+", ".join(names)+". Otworzę wyłącznie formularz lub pole rozmowy; niczego nie wykonam.","verified_parser",dest)

def unavailable(task):
    return result("unclear",task,"Nie potwierdziłem typu zadania istniejącą regułą. Doprecyzuj oczekiwany wynik; model nie jest gotowy do sugestii.","hold","none")

def model_only(value,task):
    tool=value["tool"]
    if tool=="unclear":return result("unclear",task,"Model nie wskazał jednoznacznego typu. Doprecyzuj zadanie.","model_unverified","none")
    return result(tool,task,"To sugestia modelu bez potwierdzenia regułą. Mogę tylko wstawić opis do rozmowy, nie uruchamiam narzędzia.","model_unverified","chat")

def recommend(model,task):
    first=known(task)
    if first is not None:return first
    if (model is None or getattr(model,"text_available",True) is False or not callable(getattr(model,"is_ready",None)) or not model.is_ready()):
        return unavailable(task)
    from model_profiles import preview_mode
    if preview_mode():return unavailable(task)
    try:return model_only(task_router.route(model,task),task)
    except (ValueError,OSError,KeyError,AttributeError,TypeError):return unavailable(task)
