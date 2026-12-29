"""Export a separate local ZIP from the private last-edit record, without touching project files."""
import io,zipfile,hashlib,base64,re
from followup import folded
from undo050 import LIMIT

def requested(text):
    t=folded(text).rstrip(" .!?")
    return bool(re.fullmatch(r"(?:prosze )?(?:pobierz|zapisz|wyeksportuj|odzyskaj) (?:mi )?(?:kopie ostatniej poprawki|kopie ostatniej zmiany|kopie oryginalnego pliku|kopie odzyskiwania)",t))

def archive(path,raw,verified):
    if not isinstance(raw,bytes) or len(raw)>LIMIT:raise ValueError("Kopia przekracza dozwolony rozmiar.")
    if not isinstance(path,str) or not path or "\n" in path or "\r" in path or len(path)>512:raise ValueError("Nieprawidłowa nazwa pliku kopii.")
    sha=hashlib.sha256(raw).hexdigest()
    header=("Bob AI — kopia sprzed ostatniej zmiany\n"
            f"Plik w projekcie: {path}\n"
            f"SHA-256 oryginału: {sha}\n"
            f"Stan ostatniego zapisu: {'potwierdzony' if verified else 'niepotwierdzony'}\n"
            "Oryginał jest w pliku oryginal.txt. To oddzielna kopia, nie automatyczne cofnięcie.\n"
            "Sprawdź ją przed ręcznym przywróceniem projektu.\n")
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("oryginal.txt",raw)
        z.writestr("DO-ODZYSKANIA.txt",header.encode("utf-8"))
    data=buf.getvalue()
    if len(data)>100_000:raise ValueError("Kopia przekracza dozwolony rozmiar.")
    return data

def prepare(state):
    row=state.m.db.execute("SELECT project,path,original,state FROM last_local_edit WHERE id=1").fetchone()
    if not row or row[3] not in ("prepared","verified"):raise ValueError("Nie ma zachowanej kopii ostatniego zapisu.")
    project,path,raw,status=row
    if project!=state.undo.scope(state.w):raise ValueError("Kopia dotyczy innego projektu. Wybierz właściwy folder.")
    data=archive(path,raw,status=="verified")
    return path,{"name":"Bob-kopia-odzyskiwania.zip","data":base64.b64encode(data).decode("ascii")}
