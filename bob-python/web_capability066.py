"""Public web capability is application state, not the language model's opinion."""
import re
from natural_chat import fold
import public_web,source_links053
BASE="Mogę odczytywać publiczne strony HTTPS i wyszukiwać informacje w internecie. Mam wbudowane wyszukiwanie ogólne oraz dostęp do publicznych wyników Wikipedii, GitHuba i Stack Overflow. Gdy wyszukiwarka lub strona nie odpowiada, mówię o tym wprost; nie oznacza to braku samej funkcji. Nie sprawdziłem teraz połączenia. Podaj temat, który chcesz sprawdzić."
CORRECT="Rozumiem, że kwestionujesz poprzednią odpowiedź o internecie. Sprawdzam rzeczywiste możliwości aplikacji, nie odpowiedź modelu. "
TOPIC="Co mam wyszukać w internecie? Podaj publiczny temat. Nie wysłałem jeszcze żadnego zapytania."
OK="We wcześniejszym wyniku zachowano rzeczywisty odczyt publicznej strony. Nie odświeżałem go teraz."
FAIL="We wcześniejszym wyniku nie mam potwierdzonego odczytu strony. To nie dowód, że funkcja internetu jest niedostępna."
LIST="Wcześniejszy wynik zawierał listę linków, ale sama lista nie potwierdza odczytu stron."
Q=re.compile(r"^(?:(?:bob|a|to|wiec|czy|naprawde|prosze)\s*[,]?\s+)*(?:(?:(?:samodzielnie|sam|w ogole|nie) )?(?:mozesz|potrafisz|umiesz|jestes w stanie|dasz rade)(?: (?:sam|samodzielnie|bezposrednio|mi))? (?:korzystac z (?:internetu|sieci|przegladarki(?: internetowej)?)|(?:wyszukiwac|szukac|znajdowac|poszukiwac)(?: informacji| odpowiedzi)? (?:w internecie|w sieci|online)|(?:przeszukiwac|przegladac|przeszukac|przejrzec) (?:internet|siec|strony(?: internetowe)?)|(?:otwierac|otworzyc|czytac|odczytywac) (?:(?:publiczne )?strony(?: internetowe)?|(?:publicznych )?stron(?: internetowych)?)|wejsc na strony(?: internetowe)?|sprawdzac informacje w internecie)|masz (?:dostep do (?:internetu|sieci)|(?:wlasna|swoja) przegladarke(?: internetowa)?)|jestes polaczony z internetem|korzystasz z internetu|dziala(?: ci| u ciebie)? (?:internet|wyszukiwarka|przegladarka))(?: teraz| w tej chwili)?$")
DISSENT=re.compile(r"^(?:(?:nie|ale|przeciez)[ ,]+)?(?:jestes w bledzie|mylisz sie|to nieprawda|to nie jest prawda|nie masz racji|to blad|zle odpowiedziales|nie o to chodzilo|sprawdz jeszcze raz czy masz taka funkcje)$")
NO_TOPIC=re.compile(r"^(?:prosze )?(?:przeszukaj|przejrzyj) (?:internet|siec)$")
def request(text):
 if not isinstance(text,str) or len(text)>200:return None
 t=" ".join(fold(text).split()).rstrip(" .!?")
 if Q.fullmatch(t) or public_web.web_help(text):return "help"
 if DISSENT.fullmatch(t):return "dissent"
 if NO_TOPIC.fullmatch(t):return "topic"
 return None
def relevant(chat,a):
 if isinstance(a,dict) and a.get("kind")=="web_capability066":return True
 # Legacy false or unanchored help answers: use the actual preceding user question.
 rows=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 2").fetchall()
 return bool(len(rows)==2 and rows[0][0]=="assistant" and rows[1][0]=="user" and not rows[0][2] and not rows[1][2] and request(rows[1][1])=="help")
def evidence(chat,a):
 if not isinstance(a,dict):a={}
 kind=a.get("kind")
 if kind=="web_capability066":
  state=a.get("web_evidence066","unknown")
  return state if state in ("ok","fail","list","unknown") else "unknown"
 if kind=="research":return "ok" if source_links053.verified(a) else "fail"
 if kind=="web":
  try:
   public_web.validate(a["url"]);ex=a.get("excerpts")
   if isinstance(ex,list) and any(isinstance(v,str) and v.strip() for v in ex[:128]):return "ok"
  except (ValueError,TypeError,KeyError,AttributeError):pass
  return "fail"
 if kind=="search":return "list" if a.get("links") else "fail"
 # Failed actual explicit read or search may have no anchor. Never infer success from output text.
 rows=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 2").fetchall()
 if len(rows)==2 and rows[0][0]=="assistant" and rows[1][0]=="user" and not rows[0][2] and not rows[1][2]:
  import web_search,research
  prior=rows[1][1]
  asked=public_web.wants_web(prior)=="read" or web_search.query_from_text(prior) is not None or research.explicit_read_query(prior) is not None
  if asked:return "fail"
 return "unknown"
def handle(chat,text,cmd,a):
 state=evidence(chat,a)
 chat.add("user",text)
 if cmd=="topic":return chat.result(TOPIC,anchor={"kind":"web_capability066","web_evidence066":state})
 return chat.result((CORRECT if cmd=="dissent" else "")+BASE+(" "+{"ok":OK,"fail":FAIL,"list":LIST}[state] if state!="unknown" else ""),anchor={"kind":"web_capability066","web_evidence066":state})
