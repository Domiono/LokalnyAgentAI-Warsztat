"""Public synthetic registration fixture, real read-only call shape."""
import base64,json,hashlib
from pathlib import Path
import docx_transfer069 as t
import docx_program069 as doc
# Simulated GitHub Contents API must return the Git blob bytes, not Git's
# platform-dependent working-tree newline conversion. Restore LF only in this
# fixture and insist on the original audited SHA. Production verifies raw bytes.
def workflow_fixture():
 raw=(Path(__file__).resolve().parents[1]/t.WORKFLOW).read_bytes()
 for candidate in (raw,raw.replace(b"\r\n",b"\n")):
  if hashlib.sha256(candidate).hexdigest()==t.WORKFLOW_SHA:return candidate
 raise AssertionError("Synthetic workflow fixture does not match pinned Git blob")
WORKFLOW_BYTES=workflow_fixture()
DEFAULT_SHA="a"*40;DEV_SHA="b"*40
P=doc.anchor(doc.source_archive(),"source_ready")
TRANSFER="Jak przenieść ten program na komputer?"
IMPORT="Wczytaj ZIP czytnika DOCX z telefonu"
IMPORT_BUILD="Zaimportuj projekt czytnika DOCX z Androida i przygotuj APK"
REMOTE="czy możesz przygotować apk przez GitHuba?"
APPROVE="Zatwierdzam kompilację apk w warsztacie"
STATUS="Sprawdź wynik kompilacji APK w warsztacie"
CASES=[
 (TRANSFER,P,"transfer"),("Skopiuj źródła do Windowsa",P,"transfer"),("Przenieś czytnik DOCX na PC",None,"missing"),
 (IMPORT,None,"import"),("Zaimportuj plik ZIP czytnika DOCX z poprzedniego telefonu",None,"import"),(IMPORT_BUILD,None,"import_build"),
 ("Wczytaj ZIP z telefonu",P,"import"),("Wczytaj ZIP z telefonu",None,None),
 (REMOTE,P,"remote"),("Zbuduj APK w warsztacie GitHub",P,"remote"),("Sprawdź czy warsztat może zbudować apk",P,"remote"),
 (APPROVE,P,"remote"),(STATUS,P,"no_run"),("Zbuduj APK przez GitHuba i zainstaluj",P,"hold"),
 ("Wczytaj ZIP czytnika DOCX z telefonu i wyślij",None,"hold"),("Wczytaj plik DOCX",None,None),
 ("Jak przenieść ten program na komputer",{"kind":"local_app064"},None),("Zbuduj APK przez GitHuba",None,None),
 ("Przeczytaj plik word.docx",P,None),("Nie wczytuj ZIP czytnika DOCX z telefonu",None,None),("Uruchom APK",P,None),("Sprawdź wynik kompilacji APK",P,None),("Zatwierdzam APK",P,None)
]
class FakeRepo:
 def __init__(self,mode="ready"):
  self.mode=mode;self.key=t.REPO if mode!="wrong" else "other/repo";self.private=mode=="private";self.base="main";self.calls=[]
 def _get(self,suffix):
  self.calls.append(("GET",suffix))
  if suffix=="":return {"full_name":"Domiono/LokalnyAgentAI-Warsztat","private":self.mode=="became_private","visibility":"public","archived":False,"disabled":False,"default_branch":"main"}
  if suffix=="/actions/workflows/bob-docx-workshop069.yml":
   if self.mode=="missing":raise OSError("HTTP 404")
   return {"id":8123,"path":t.WORKFLOW if self.mode!="wrong_workflow" else ".github/workflows/other.yml","name":t.WORKFLOW_NAME,"state":"active"}
  expected="/contents/"+t.WORKFLOW+"?ref="
  if suffix.startswith(expected):
   sha=suffix[len(expected):]
   raw=WORKFLOW_BYTES
   if self.mode=="changed_default" and sha==DEFAULT_SHA or self.mode=="changed_dev" and sha==DEV_SHA:raw+=b"\n# changed"
   if self.mode=="changed_crlf_default" and sha==DEFAULT_SHA:raw=raw.replace(b"\n",b"\r\n")
   return {"path":t.WORKFLOW,"type":"file","encoding":"base64","size":len(raw),"content":base64.b64encode(raw).decode()}
  raise AssertionError("Unexpected GET "+suffix)
 def head(self,branch):
  self.calls.append(("HEAD",branch))
  if branch=="main":return DEFAULT_SHA
  if branch==t.REF:return DEV_SHA
  raise AssertionError("Unexpected ref "+branch)
 def execute(self,*a):raise AssertionError("must not dispatch")
 def plan_dispatch(self,*a):raise AssertionError("must not place existing creative plan")
