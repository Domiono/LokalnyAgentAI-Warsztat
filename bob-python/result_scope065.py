"""Report what the last tool result actually confirms, without asking the model."""
import re,hashlib,zipfile,struct
from natural_chat import fold
from local_app_preview064 import verified
from local_blender059 import current
from project_model_save064 import latest,extract
import source_links053,public_web
UNKNOWN="Nie mam potwierdzonego wykonania narzędzia dla ostatniej odpowiedzi. Sam tekst rozmowy nie dowodzi wykonania pracy."
APP_OK="Potwierdzone teraz: plik programu ma dokładnie wygenerowane wcześniej bajty. Nie uruchomiłem programu ani nie sprawdziłem jego działania na urządzeniu."
APP_BAD="Nie potwierdziłem teraz bajtów poprzedniego programu w bieżącym projekcie. Nie zakładam, że działa."
PATCH_GAP="Nie uruchomiłem projektu ani nie sprawdziłem działania na urządzeniu."
def request(text):
    return isinstance(text,str) and len(text)<=160 and " ".join(fold(text).split()).rstrip(" .!?") in (
        "czy to jest sprawdzone","czy to sprawdziles","czy to naprawde zrobiles","co dokladnie sprawdziles",
        "co faktycznie zostalo zrobione","pokaz zakres potwierdzenia","co jest potwierdzone a czego nie")
def evaluate(chat,a,archive):
    if not isinstance(a,dict):a={}
    kind=a.get("kind")
    if kind=="local_app064":
        try:verified(chat,a)
        except ValueError:return APP_BAD,None
        kept={**a};kept.pop("preview",None);return APP_OK,kept
    if kind=="patch":
        if a.get("project")!=chat.project_key():return "Nie potwierdziłem tej zmiany w bieżącym projekcie.",None
        try:
            path=a["path"];source=chat.s.w.read(path);sha=hashlib.sha256(source.encode()).hexdigest()
            p=chat.s.w.pending.get(a["proposal"])
            match=bool(p and p["path"]==path and p["old"]==a["old"] and hashlib.sha256(p["text"].encode()).hexdigest()==a["new"])
            if sha==a["new"]:return "Potwierdzone teraz: bieżący plik odpowiada wcześniej przygotowanej poprawce. "+PATCH_GAP,a
            if sha==a["old"] and match:return "Potwierdzone teraz: plik ma poprzednią treść, przygotowana poprawka czeka na zapis. "+PATCH_GAP,a
            return "Nie potwierdziłem zapisu tej poprawki. Plik albo dostępna propozycja różni się od poprzedniego wyniku. "+PATCH_GAP,None
        except (ValueError,OSError,KeyError,TypeError):return "Nie potwierdziłem pliku poprawki. "+PATCH_GAP,None
    if kind=="research":
        count=len(source_links053.verified(a))
        if count:return f"Zachowano fragmenty {count} odczytanych źródeł związanych z wynikiem. Nie sprawdzałem ich ponownie; sam zapis źródeł nie gwarantuje prawdziwości wszystkich wniosków.",a
        return "Nie potwierdziłem zachowanych odczytów stron dla tej odpowiedzi.",None
    if kind=="web":
        try:
            public_web.validate(a["url"]);ex=a.get("excerpts")
            if isinstance(ex,list) and any(isinstance(v,str) and v.strip() for v in ex[:128]):
                return "Zachowano fragmenty odczytanej strony. Nie odświeżałem jej; fragment nie potwierdza wszystkich informacji z witryny.",a
        except (ValueError,TypeError,KeyError,AttributeError):pass
        return "Nie potwierdziłem zachowanych fragmentów strony.",None
    if kind in ("grounded","search","history_search"):
        return "Ostatni wynik zawiera zapisane odniesienia do źródeł lub wyszukiwania. Nie potwierdziłem teraz ponownego odczytu ani aktualności.",a
    if kind in ("local_blender","local_blender_pbr","local_model") or archive:
        recipe=current(chat,a) if kind in ("local_blender","local_blender_pbr") else None
        keep=a if recipe else None
        if archive:
            try:raw,metrics=extract(archive)
            except (ValueError,OSError,TypeError,KeyError,IndexError,zipfile.BadZipFile,struct.error,RecursionError):pass
            else:
                return f"Potwierdzone teraz: archiwum poprzedniego wyniku zawiera lokalny GLB ({len(raw)} B, {metrics['triangles']} trójkątów) z poprawnie odczytaną strukturą przez narzędzie. Nie potwierdzam fotorealizmu, wyglądu ani działania modelu w grze.",keep
        if recipe:return "Potwierdzone teraz: zachowana recepta modelu przechodzi kontrolę formatu. Sama recepta nie dowodzi utworzenia modelu GLB ani renderu.",keep
        return ("Nie potwierdziłem archiwum GLB ani recepty modelu." if kind in ("local_blender","local_blender_pbr","local_model") else UNKNOWN),None
    if kind=="project_read":
        if a.get("project")!=chat.project_key():return "Wynik narzędzia dotyczył innego projektu. Nie potwierdziłem nowego odczytu w tym folderze.",None
        return "Zachowano wynik narzędzia projektu. Sam znacznik nie dowodzi sukcesu ani uruchomienia programu; zakres i ograniczenia są w poprzedniej odpowiedzi. Nie powtarzam odczytu bez polecenia.",a
    if kind=="everyday059":return "Ostatni wynik pochodził z lokalnej funkcji obliczeń lub kalendarza; nie korzystałem ze źródła internetowego. Nie przeliczam go ponownie bez polecenia.",a
    return UNKNOWN,None
def handle(chat,text,a):
    archive=latest(chat)
    answer,keep=evaluate(chat,a,archive)
    chat.add("user",text)
    return chat.result(answer,anchor=keep)
