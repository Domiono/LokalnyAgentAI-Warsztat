"""Recognize source creation, packaging, verification and installation as
distinct operations; text classification confers no authority to run code.

The DOCX reader is handled here; the typed native form has its own schema
preflight. Other unknown application purposes remain unsupported; no dispatch to a
language model or download is silently substituted for the requested artifact.
"""
import re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
KIND="docx_program069"
PLAN_KIND="app_intent069"
PLAN={"kind":PLAN_KIND,"app":"docx_text_viewer","phase":"information_only"}
UNSUPPORTED={"kind":PLAN_KIND,"app":"unsupported","phase":"information_only"}
# Conversational lead and actual actor/recipient recognition. Do not remove
# substantive punctuation or words: unknown/mixed intent never authorizes build.
LEAD=re.compile(r"^(?:(?:hej|bob|bobie|a|ale|to|teraz|prosze|no to|dobrze)[ ,]+){0,5}")
MODAL=re.compile(r"^(?:(?:czy )?(?:mozesz|moglbys|moglabys|potrafisz|umiesz|dasz rade|jestes w stanie|zechcesz) |czy da sie )")
PERSON=re.compile(r"^(?:mi |dla mnie |prosze )")
MAKE=r"(?:zrob|zrobic|stworz|stworzyc|utworz|utworzyc|napisz|napisac|przygotuj|przygotowac|zbuduj|zbudowac|wygeneruj|wygenerowac)"
APP=r"(?:program|programik|aplikacje|apke|aplikacje mobilna|mobilna aplikacje|prosty program|prosta aplikacje|prosta apke|aplikacje offline|czytnik)"
PLATFORM=r"(?:na androida|na androidzie|dla androida|pod androida|na android|na telefon z androidem|na smartfon z androidem|na urzadzenie z androidem)"
DOC=r"(?:(?:plik(?:ow|i|u)?|dokument(?:ow|y|u)?) (?:word )?\.?docx|\.?docx(?: word)?)"
READ=r"(?:odczytu(?: tekstu z)?|czytania(?: tekstu z)?|otwierania|przegladania|wyswietlania(?: tekstu z)?|odczytywania|czytac|otwierac|odczytywac|wyswietlac|odczytuje|czyta|otwiera|wyswietla(?: tekst z)?|pozwala czytac|bedzie czytal|bedzie odczytywal)"
PURPOSE=rf"(?:(?:do |ktory |ktora )?{READ} {DOC}|(?:czytnik|przegladarka) {DOC})"
APP_HEAD=re.compile(rf"^{MAKE} (?:mi |dla mnie )?(?:{APP}|(?:prosty )?czytnik)\b")
DOCX_CREATE=re.compile(rf"{MAKE} (?:mi |dla mnie )?(?:(?:{APP} {PURPOSE}|(?:prosty )?czytnik {DOC}) {PLATFORM}|{APP} {PLATFORM} {PURPOSE})(?: (?:lokalnie|offline|bez internetu))?")
DOCX_PACKAGE=re.compile(rf"{MAKE} (?:mi |dla mnie )?(?:apk|plik apk|instalator apk) (?:z|dla|do) (?:(?:{APP} ){PURPOSE}|(?:czytnika|czytnik) {DOC}|{PURPOSE})(?: {PLATFORM})?(?: (?:lokalnie|offline|bez internetu))?")
BUILD=re.compile(r"(?:przygotuj|przygotowac|zbuduj|zbudowac|skompiluj|skompilowac|wygeneruj|wygenerowac|zrob|zrobic|utworz|utworzyc|spakuj|spakowac) (?:mi |dla mnie )?(?:(?:gotow[ey] )?(?:plik )?apk|instalator apk)(?: (?:tej aplikacji|tego programu|z tego programu|z tej aplikacji|z tych zrodel|do tego programu|dla tej aplikacji|na androida|lokalnie))?")
APK_CAP=re.compile(r"(?:czy )?(?:apk (?:jest|bedzie) (?:gotow[ey]|mozliwe)|czy jest gotow[ey] apk|czy powstalo apk|czy to juz apk|czy to jest apk|czy masz apk|masz(?: juz)? apk)")
TEST=re.compile(r"(?:sprawdz|sprawdzic|przetestuj|przetestowac|zweryfikuj|zweryfikowac) (?:czy (?:to|ten program|ta aplikacja) dziala|(?:ten |ta )?(?:program|aplikacje|apke|apk|zrodla)|jego dzialanie|jej dzialanie)(?: (?:lokalnie|na androidzie))?")
TEST_Q=re.compile(r"(?:czy )?(?:ten program|ta aplikacja|to|apk) (?:juz )?(?:dziala|jest przetestowan[eya]|byl[ao]? testowan[eya])(?: na androidzie)?")
INSTALL=re.compile(r"(?:zainstaluj|zainstalowac|zainstalujesz|uruchom|uruchomic|uruchomisz|wgraj|wgrac) (?:mi |dla mnie )?(?:ten program|ta aplikacje|te aplikacje|apke|apk|instalator)(?: (?:na telefonie|na androidzie|u mnie))?")
USER_INSTALL=re.compile(r"(?:czy )?(?:moge|bede mogl|jak mam|jak moge) (?:zainstalowac|uruchomic|wgrac) (?:to|ten program|te aplikacje|ta aplikacje|apk)(?: na (?:telefonie|androidzie))?")
SOURCE_CAP=re.compile(r"(?:tworzyc|robic|pisac|przygotowywac|budowac|generowac|tworzyc nowe|przygotowac|zbudowac|stworzyc) (?:programy|aplikacje|apki|pliki apk|apk|instalatory apk)(?: (?:android|na androida|na androidzie|dla androida|pod androida|na telefon z androidem))?")
PLATFORM_CUE=re.compile(r"\b(?:android\w*|apk|apke na telefon)\b")
APK_CUE=re.compile(r"\bapk\b")
MIXED=re.compile(r"\b(?:wyslij\w*|przeslij\w*|udostepnij\w*|opublikuj\w*|wrzuc\w*|github\w*|nadpisz\w*|usun\w*|skasuj\w*|zainstaluj\w*|zainstalowac|wgraj\w*|wykonaj\w*|uruchom\w*|pobierz\w*)\b")
# "do odczytu pliku ..." is not an implicit authorization to open user files.
PATH=re.compile(r"[/\\]|\b[A-Za-z]:|\.[a-z0-9]{1,6}\b",re.I)
SOURCE=re.compile(r"(?:przygotuj|przygotowac|zrob|zrobic|daj|dostarczyc|zapisz|pobierz) (?:mi )?(?:kod zrodlowy|zrodla|pliki zrodlowe|projekt zrodlowy)(?: (?:tej aplikacji|tego programu))?")
MISSING="Najpierw ustalmy, o którą aplikację chodzi. Utworzenie źródeł, zbudowanie APK i zainstalowanie aplikacji to trzy różne czynności. Nie przygotowałem ani nie instalowałem jeszcze APK."
OTHER="Rozumiem, że chcesz nową aplikację na Androida. Nie mam potwierdzonego generatora gotowego APK dla tej funkcji. Mogę przygotować prosty czytnik tekstu DOCX, formularz danych z lokalnym zapisem, CSV i opcjonalnym obliczanym polem, kalkulator z Twoim wzorem lub minutnik i stoper z Twoimi czasami; do innej aplikacji potrzebuję dokładnego zakresu i odpowiedniego narzędzia. Niczego nie zbudowałem ani nie zainstalowałem."
HOLD="Rozdzielmy przygotowanie programu od innych działań. Nie uruchamiam instalacji, publikacji, pobierania narzędzi ani zmian istniejących plików przez to polecenie. Niczego teraz nie zbudowałem."
NO_INSTALL="Przygotowanie APK to nie to samo co zainstalowanie aplikacji. Nie instaluję jej automatycznie na Twoim urządzeniu."
def recognized_anchor(a):
 return isinstance(a,dict) and set(a)=={"kind","source_sha","archive_sha","build_state"} and a.get("kind")==KIND and a.get("build_state") in ("source_ready","apk_ready") and isinstance(a.get("source_sha"),str) and re.fullmatch(r"[a-f0-9]{64}",a["source_sha"]) is not None and isinstance(a.get("archive_sha"),str) and re.fullmatch(r"[a-f0-9]{64}",a["archive_sha"]) is not None
def classify(text,prior=None,*,verified_program=False):
 if not isinstance(text,str) or not text.strip() or len(text)>400:return None
 t=" ".join(fold(text).split()).rstrip(" .!?")
 t=LEAD.sub("",t,count=1)
 modal=MODAL.match(t);body=t[modal.end():] if modal else t
 personal=bool(PERSON.match(body));body=PERSON.sub("",body,count=1)
 # Recipient after the verb is also concrete polite execution.
 personal=personal or bool(re.match(rf"{MAKE} (?:mi|dla mnie)\b",body))
 active=recognized_anchor(prior) or verified_program is True
 planned=prior==PLAN
 unhandled=prior==UNSUPPORTED
 scope=active or planned
 contextual=scope or unhandled
 # Pure status or user self-install question is distinct from instruction.
 if contextual and (USER_INSTALL.fullmatch(body) or INSTALL.fullmatch(body)):
  return "install_info"
 if contextual and (TEST.fullmatch(body) or TEST_Q.fullmatch(body)):
  return "test"
 if APK_CAP.fullmatch(t):return "build_info" if scope else "other" if unhandled else "generic_info"
 if modal and SOURCE_CAP.fullmatch(body) and PLATFORM_CUE.search(body):
  return "build_info" if scope else "other" if unhandled else "generic_info"
 if modal and SOURCE_CAP.fullmatch(body) and APK_CUE.search(body):
  return "build_info" if scope else "other" if unhandled else "generic_info"
 if BUILD.fullmatch(body):
  if scope:return "build_info" if modal and not personal else "build" if active else "create_build"
  if unhandled:return "other"
  return "generic_info" if modal and not personal else "missing"
 if contextual and SOURCE.fullmatch(body):
  return "status" if active else "docx_info" if planned and modal and not personal else "create" if planned else "other"
 # Resolve only a unique adjacent-swapped format inside the complete existing
 # DOCX capability grammar. Keep the original user message and effect policy.
 from capability_literal073 import resolve
 app_body=resolve(body,(DOCX_CREATE,DOCX_PACKAGE),{"docx"})
 if DOCX_CREATE.fullmatch(app_body) or DOCX_PACKAGE.fullmatch(app_body):
  if sensitive(text) or scrub(text)!=text:return "hold"
  if modal and not personal:return "docx_info"
  return "create_build" if DOCX_PACKAGE.fullmatch(app_body) else "create"
 # Mixed package/control request: never silently perform a safe prefix.
 # A local project/file-specific request is different and must retain existing
 # Godot/archive/inspection routes. Unknown quoted/hypothetical text likewise.
 if (APP_HEAD.match(body) and PLATFORM_CUE.search(body) or re.match(rf"{MAKE} (?:mi |dla mnie )?(?:plik )?apk\b",body) and MIXED.search(body) or contextual and TEST.match(body)):
  if sensitive(text) or scrub(text)!=text or MIXED.search(body) or re.search(r"[,;]|\b(?:i|oraz|potem|nastepnie)\b",body):return "hold"
  if PATH.search(re.sub(r"\b\.?docx\b","docx",body)):return None
  return "other"
 return None

BAD_PRIOR="Nie potwierdziłem poprzednich źródeł lub artefaktu APK. Poproś o utworzenie programu ponownie; nie będę zgadywać ani instalować."
SOURCE_TEST="Ponownie potwierdziłem zapisany projekt źródłowy i jego zakres. To nie jest test uruchomienia aplikacji na Androidzie; nie zbudowałem ani nie zainstalowałem APK."
APK_TEST="Ponownie potwierdziłem zapisane źródła i artefakt podpisanego APK. To dowód przygotowania pakietu, nie test działania aplikacji na telefonie. Nie instalowałem jej."
SOURCE_INSTALL=NO_INSTALL+" Na razie dostępny jest projekt źródłowy, nie gotowy instalator."
APK_INSTALL=NO_INSTALL+" Dostępny jest potwierdzony APK do pobrania. Nie zweryfikowałem działania aplikacji na Twoim telefonie."
NO_ARTIFACT="Nie powstały jeszcze potwierdzone źródła ani APK; nie twierdzę, że aplikacja została przetestowana lub zainstalowana."
def safe_text(text):
 return "[Pominięto prywatny zakres aplikacji]" if sensitive(text) or scrub(text)!=text else text

def route(chat,text,prior):
 # A context reset is authoritative even if a legacy anchor was attached.
 if recognized_anchor(prior) or prior in (PLAN,UNSUPPORTED):
  last=chat.db.execute("SELECT context_reset FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
  if last and last[0]:prior=None
 command=classify(text,prior)
 if command is None:return None
 import docx_program069 as adapter
 active=recognized_anchor(prior)
 if command in ("create","create_build","build"):
  return adapter.handle(chat,safe_text(text),command,prior if active and command=="build" else None)
 if command in ("build_info","status") and active:
  return adapter.handle(chat,text,"status",prior)
 if command in ("docx_info","generic_info","build_info"):
  chat.add("user",safe_text(text))
  keep=PLAN if command=="docx_info" or prior==PLAN else None
  if command=="generic_info":
   return chat.result("Mogę przygotować prosty czytnik DOCX, własny formularz danych Android z lokalnym zapisem, CSV i opcjonalnym obliczanym polem, kalkulator z Twoim wzorem albo minutnik i stoper z Twoimi czasami. "+("Mam lokalny SDK/JDK; mogę spróbować kompilacji APK po poleceniu." if adapter.toolchain_status() else "Do kompilacji APK potrzebny jest lokalny SDK/JDK.")+" Instalacja jest osobna.")
  return chat.result("Dla prostego czytnika DOCX na Androida: "+adapter.capability(),anchor=keep)
 if command=="other":
  chat.add("user",safe_text(text));return chat.result(OTHER,anchor=UNSUPPORTED)
 if command=="missing":
  chat.add("user",safe_text(text));return chat.result(MISSING)
 # Keep only verified existing own output. No SDK/model/network/project action
 # for test/installation questions or mixed requests.
 raw=None
 if active:
  try:raw=adapter.verified_archive(chat,prior)
  except (ValueError,OSError,TypeError,KeyError):pass
 chat.add("user",safe_text(text))
 if active and not isinstance(raw,bytes):return chat.result(BAD_PRIOR)
 if command=="hold":answer=HOLD
 elif command=="test":answer=(APK_TEST if prior["build_state"]=="apk_ready" else SOURCE_TEST) if active else NO_ARTIFACT
 elif command=="install_info":answer=(APK_INSTALL if prior["build_state"]=="apk_ready" else SOURCE_INSTALL) if active else NO_ARTIFACT+" "+NO_INSTALL
 else:raise ValueError("unknown application action")
 if raw is not None:
  import base64
  return chat.result(answer,anchor=prior,model_archive=base64.b64encode(raw).decode("ascii"))
 return chat.result(answer,anchor=prior if prior in (PLAN,UNSUPPORTED) else None)
