"""Recognize a natural question about a single local artifact and disambiguate its measurement."""
import re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from program_adapters import safe_path
import json_keys052,csv_check053,glb_bounds059,glb_summary053,png_info052,wav_check055,zip_metadata056,file_hash055
PATH=re.compile(r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_./-]{1,160}\.[A-Za-z0-9]{1,8})(?![A-Za-z0-9_/-]|\.[A-Za-z0-9_])")
LABELS={"csvstructure":"strukturę CSV","json":"powtarzające się klucze JSON","glbmeta":"metadane GLB (m.in. trójkąty, materiały i animacje)","glb":"wymiary lokalnych siatek GLB","png":"nagłówek PNG i szacunek RGBA8","wav":"dane PCM, czas i próbki na granicy zakresu WAV","zip":"katalog centralny ZIP bez rozpakowania","hash":"sumę SHA-256"}
BAD="Nie potwierdziłem lokalnego pomiaru. Sprawdź nazwę i format pliku w bieżącym projekcie."
HOLD="Nie ma aktualnego wyboru pomiaru tego pliku w bieżącym projekcie."
LEAD=re.compile(r"^(?:(?:bob|prosze)[ ,]+)?(?:czy|ile|jak(?:a|i|ie)|jak duzo|chcialbym wiedziec|chcialabym wiedziec|sprawdz,? czy|powiedz,? ile)\b")
BLOCK=re.compile(r"(?:\b(?:usun\w*|skasuj|rozpakuj|wyslij|uruchom|zainstaluj|pobierz|zmien|napraw|popraw|edytuj|nadpisz|zapisz|konwertuj|internet|github|wykonaj|nie sprawdzaj)\b|https?://|www\.|[;:\n\r])")
def request(text):
    if not isinstance(text,str) or len(text)>300 or sensitive(text) or scrub(text)!=text:return None
    t=fold(text)
    if not LEAD.match(t) or BLOCK.search(t):return None
    found=list(PATH.finditer(text))
    if len(found)!=1:return None
    m=found[0];path=m[1];q=fold(text[:m.start()]+" "+text[m.end():]);ext=path.rsplit(".",1)[-1].lower()
    kinds=[]
    def cue(pattern):return bool(re.search(pattern,q))
    if cue(r"\b(?:sha-?256|sum[ae] kontroln\w*|skrot kryptograficzn\w*)\b"):kinds.append("hash")
    if ext=="csv" and cue(r"\b(?:kolumn\w*|wiersz\w*|rekord\w*|struktur\w*|separator\w*)\b") and not cue(r"\b(?:suma|sume|sredni\w*|policz|minimum|maksimum)\b"):kinds.append("csvstructure")
    if ext=="json" and cue(r"\b(?:powtarz\w*|duplik\w*|zdubl\w*|podwojn\w*)\b") and cue(r"\b(?:klucz\w*|pol[aeu])\b"):kinds.append("json")
    if ext=="glb":
        dims=cue(r"\b(?:wymiar\w*|wysokosc\w*|szerokosc\w*|glebokosc\w*|granic\w*)\b")
        metrics=cue(r"\b(?:trojkat\w*|wierzcholk\w*|material\w*|animac\w*|tekstur\w*|metadane|ile siatek)\b")
        if dims:kinds.append("glb")
        if metrics:kinds.append("glbmeta")
        if not dims and not metrics and cue(r"\b(?:rozmiar\w*|wielkosc\w*)\b"):return path,("glb","glbmeta"),True
    if ext=="png" and cue(r"\b(?:wymiar\w*|rozdzielczosc\w*|piksel\w*|pamiec\w*|rozmiar\w*)\b"):kinds.append("png")
    if ext=="wav" and cue(r"\b(?:przester\w*|probk\w*|zakres\w*|trwa|dlugosc\w*|kanal\w*|szczyt\w*|hz|glosnosc\w*)\b"):kinds.append("wav")
    if ext=="zip" and cue(r"\b(?:sciezk\w*|wpis\w*|katalog\w*|metadane|kompresj\w*)\b"):kinds.append("zip")
    return (path,tuple(kinds),False) if kinds else None
def choice(text,anchor,project):
    if not isinstance(anchor,dict) or anchor.get("kind")!="artifact_intent065":return None
    m=re.fullmatch(r"(?:wybieram |pomiar )?([1-2])[.!?]*"," ".join(fold(text).split()))
    if not m:return None
    # Reconstruct the one supported ambiguity instead of trusting arbitrary anchors.
    if anchor.get("project")!=project or not isinstance(anchor.get("path"),str) or not re.fullmatch(r"[A-Za-z0-9_./-]{1,160}\.glb",anchor["path"],re.I):
        return "",(),False
    return anchor["path"],(("glb","glbmeta")[int(m[1])-1],),False
def run(chat,text,cmd):
    path,kinds,ambiguous=cmd
    import measurement_follow067
    measurement=measurement_follow067.evidence(chat,text,cmd)
    chat.add("user",text)
    if not path or not kinds:return chat.result(HOLD)
    try:safe_path(chat.s.w.root,path)
    except (ValueError,OSError):return chat.result(BAD)
    if ambiguous:
        return chat.result("Rozmiar GLB może znaczyć różne rzeczy. Wybierz 1 — wymiary lokalnych siatek albo 2 — metadane pliku (w tym bajty i szacowane trójkąty).",anchor={"kind":"artifact_intent065","project":chat.project_key(),"path":path,**measurement})
    outputs=[]
    for kind in kinds:
        f={"csvstructure":csv_check053.run,"json":json_keys052.run,"glb":glb_bounds059.run,"glbmeta":glb_summary053.run,"png":png_info052.run,"wav":wav_check055.run,"zip":zip_metadata056.run,"hash":file_hash055.run}[kind]
        try:answer=f(chat.s.w,path,None) if kind=="hash" else f(chat.s.w,path)
        except (ValueError,OSError,TypeError,UnicodeError,OverflowError,RecursionError,AttributeError,IndexError,KeyError):answer=BAD
        outputs.append("Sprawdzam "+LABELS[kind]+":\n"+answer)
    return chat.result("\n".join(outputs),anchor={"kind":"project_read","project":chat.project_key(),**measurement})
