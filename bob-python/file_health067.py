"""Choose bounded local checks by file format for ordinary user questions."""
import hashlib,re,os
from pathlib import Path
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from polite_read066 import normalize
from program_adapters import safe_path,clean_part
import artifact_intent065 as a
import file_locator056 as locator
import file_selection067 as selection
MAP={".csv":("csvstructure",),".json":("json",),".png":("png",),".wav":("wav",),".zip":("zip",),".glb":("glbmeta","glb")}
HOLD="Nie potwierdziłem jednego wskazanego pliku. Podaj dokładną nazwę lub ścieżkę w bieżącym projekcie."
BAD="Nie potwierdziłem podstawowego odczytu tego pliku. Nie oznacza to automatycznie uszkodzenia; sprawdź format i dostęp."
SCOPE="To podstawowe sprawdzenie struktury/metadanych, nie pełna kontrola poprawności ani test programu. Nie uruchamiam, nie rozpakowuję i nie zmieniam plików."
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def kinds(path):
    if not isinstance(path,str) or "." not in path:return None
    return MAP.get("."+path.rsplit(".",1)[-1].lower())
def explicit(text):
    if not isinstance(text,str) or len(text)>350 or sensitive(text) or scrub(text)!=text:return None
    normal,block=normalize(text)
    if block:return None
    found=list(a.PATH.finditer(normal))
    if len(found)!=1:return None
    m=found[0];path=m[1];ks=kinds(path)
    if not ks:return None
    q=" ".join(fold(normal[:m.start()]+" "+normal[m.end():]).strip(" ?!.").split())
    if a.BLOCK.search(q):return None
    if re.fullmatch(r"(?:sprawdz(?: mi)?(?: plik)?|sprawdz czy plik (?:jest poprawny|jest uszkodzony|dziala|jest prawidlowy)|czy plik (?:jest poprawny|jest uszkodzony|dziala|jest prawidlowy)|czy z plikiem wszystko (?:jest )?w porzadku|co (?:mozesz mi|mozesz|potrafisz) powiedziec o pliku|co mozesz powiedziec o|powiedz mi cos o pliku|przeanalizuj(?: mi)? plik)",q):
        return path,ks
    return None
def request(text,a0,project):
    chosen=selection.request(text)
    if isinstance(a0,dict) and a0.get("kind")=="project_read" and a0.get("file_health_choice067") is True and chosen is not None:return ("choice",chosen)
    p=explicit(text)
    if p:return ("path",p[0])
    # Mixed instructions with an otherwise recognizable file-health opening
    # are not allowed to fall through to a model or command execution route.
    if isinstance(text,str) and len(text)<=350:
        ms=list(a.PATH.finditer(text))
        if ms and kinds(ms[0][1]) and re.match(r"^(?:sprawdz(?: mi)? (?:plik )?|przeanalizuj(?: mi)? plik )$",fold(text[:ms[0].start()])+" ") and a.BLOCK.search(fold(text[ms[0].end():])):return ("hold",None)
    t=" ".join(fold(text).split()).rstrip(" .!?")
    if t in ("sprawdz ten plik","sprawdz znaleziony plik","czy ten plik jest poprawny","czy z tym plikiem wszystko w porzadku","przeanalizuj ten plik") and isinstance(a0,dict) and a0.get("kind")=="project_read" and a0.get("project")==project and kinds(a0.get("located_path")):
        return ("selected",a0["located_path"])
    return None
def inventory(chat,name):
    # Workspace.list_inventory intentionally excludes binary assets. Reuse
    # name-only locator output over a bounded metadata walk with the same
    # directory/entry/depth caps as SAF. Never open a file to find it.
    root=chat.s.w.root;paths=[];limited=False;dirs=entries=0;errors=[]
    for base,folders,names in os.walk(root,followlinks=False,onerror=errors.append):
        dirs+=1
        if dirs>250:limited=True;break
        depth=len(Path(base).relative_to(root).parts);kept=[]
        for folder in sorted(folders):
            if not clean_part(folder):continue
            try:safe_path(root,(Path(base)/folder).relative_to(root).as_posix(),must_exist=False)
            except (OSError,ValueError):continue
            if depth>=4:limited=True;continue
            kept.append(folder)
        folders[:]=kept
        for fn in sorted(names):
            entries+=1
            if entries>2000 or len(paths)>=100:limited=True;break
            if fn.lower()!=name.lower():continue
            rel=(Path(base)/fn).relative_to(root).as_posix()
            try:safe_path(root,rel);paths.append(rel)
            except (OSError,ValueError):continue
        if entries>2000 or len(paths)>=100:limited=True;break
    details=[];answer,one=locator.locate(paths,limited or bool(errors),name,details)
    return answer,one,details
def handle(chat,text,cmd,prior):
    import natural_read_plan066 as plan
    import measurement_follow067 as follow
    mode,value=cmd;source=digest(text) if mode=="path" else None
    chat.add("user",text if not sensitive(text) and scrub(text)==text else "[Pominięto prywatną kontrolę pliku]")
    if mode=="hold":return chat.result(HOLD)
    if mode=="choice":
        if not isinstance(prior,dict) or prior.get("project")!=chat.project_key():return chat.result(HOLD)
        name=prior.get("name");items=prior.get("choices");source=prior.get("source")
        origin=explicit(follow.source_text(chat,source))
        if not origin or origin[0]!=name or not isinstance(items,list) or not 1<=value<=len(items)<=10:return chat.result(HOLD,anchor=prior)
        try:
            _,_,current=inventory(chat,name)
            if current!=items:return chat.result(selection.STALE)
            path=items[value-1];safe_path(chat.s.w.root,path)
        except (ValueError,OSError,TypeError):return chat.result(HOLD)
    else:
        path=value
        try:safe_path(chat.s.w.root,path)
        except (ValueError,OSError):
            if mode!="path" or "/" in path:return chat.result(HOLD)
            try:
                answer,one,items=inventory(chat,path)
                if items:
                    return chat.result("Znalazłem kilka plików o tej nazwie. Wybierz numer; wtedy wykonam podstawowe sprawdzenie.\n"+answer,anchor={"kind":"project_read","file_health_choice067":True,"project":chat.project_key(),"name":path,"choices":items,"source":source})
                if not one:return chat.result(HOLD)
                path=one;safe_path(chat.s.w.root,path)
            except (ValueError,OSError,TypeError):return chat.result(HOLD)
    ks=kinds(path)
    if not ks:return chat.result(HOLD)
    ops=[(k,(path,)) for k in ks]
    report=plan.step_report(chat,("",ops,None))
    answer="Podstawowe sprawdzenie pliku "+path+":\n"+report+"\n"+SCOPE
    evidence={"kind":"project_read","project":chat.project_key()}
    if source and plan.old.FAIL not in report:evidence.update({"measurement_source067":source,"measurement_kinds067":list(ks),"measurement_choice067":""})
    return chat.result(answer,anchor=evidence)
