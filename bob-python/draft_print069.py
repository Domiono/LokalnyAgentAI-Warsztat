"""One exact retained draft into a locally downloadable, inert printable HTML."""
import html,re
from natural_chat import fold
from text_workshop065 import source,retained,lookup,digest,version,repair_anchor,valid
from personal_memory import sensitive
from project_read import scrub
KEY="draft_print069";LIMIT=48000
HOLD="Nie potwierdziłem aktualnej wersji tekstu lub zakresu dokumentu. Najpierw przygotuj tekst w rozmowie. Nie zapisałem ani nie wysłałem żadnego pliku."
LEAD=re.compile(r"^(?:(?:a |to |teraz |prosze )?(?:przygotuj|zrob|utworz|zapisz|daj) (?:mi )?(?:ten tekst|ostatni tekst|z tego (?:tekstu )?dokument|dokument z (?:tego|ostatniego) tekstu|dokument)(?: jako dokument)? (?:do druku|do wydruku|w wersji do druku)|(?:a |to |teraz )?(?:przygotuj|przystosuj) (?:mi )?(?:tekst|go|to) do (?:druku|wydruku))")
TITLE=re.compile(r'(?iu)\s+z tyt(?:uł|ul)em (?:„([^”]{1,120})”|"([^"]{1,120})")\s*[.!?]?$')
HEAD='<!doctype html>\n<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'"><title>'
STYLE='</title><style>body{font:16px/1.6 system-ui,Arial,sans-serif;color:#17212a;background:#edf2f4;margin:0}main{max-width:760px;margin:32px auto;background:#fff;padding:36px 44px;border:1px solid #cdd8dd}h1{font-size:28px;line-height:1.2;margin:0 0 24px}.draft{white-space:pre-wrap;overflow-wrap:anywhere;tab-size:4;orphans:3;widows:3}@media(max-width:600px){main{margin:0;padding:24px 18px;border:0}}@media print{body{background:#fff;font-size:12pt}main{margin:0;padding:0;max-width:none;border:0}h1{break-after:avoid}}@page{size:A4;margin:18mm}</style></head><body><main>'
def request(text):
    if not isinstance(text,str) or len(text)>400:return None
    raw=text.strip();norm=" ".join(fold(raw).split());m=LEAD.match(norm)
    if not m:return None
    if sensitive(text) or scrub(text)!=text:return False
    title=TITLE.search(raw)
    if title:
        prefix=" ".join(fold(raw[:title.start()]).split())
        value=title[1] or title[2]
        return value if LEAD.fullmatch(prefix) and safe_title(value) else False
    return "" if LEAD.fullmatch(norm.rstrip(" .!?")) else False

def safe_title(title):
    return isinstance(title,str) and len(title)<=120 and (not title or title==title.strip() and valid(title)) and not any(ord(c)<32 or ord(c)==127 for c in title)
def render(body,title):
    if not valid(body) or not safe_title(title):raise ValueError(HOLD)
    body=body.replace("\r\n","\n").replace("\r","\n")
    data=HEAD+html.escape(title or "Dokument",quote=True)+STYLE+("<h1>"+html.escape(title,quote=True)+"</h1>" if title else "")+'<article class="draft">'+html.escape(body,quote=True)+'</article></main></body></html>\n'
    if len(data.encode("utf-8"))>LIMIT:raise ValueError(HOLD)
    return data
def authorized_origin(chat,a,m):
    import json
    rows=chat.db.execute("SELECT m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id DESC LIMIT 40").fetchall()
    for i,(role,text,reset,detail) in enumerate(rows):
        if reset:break
        if role!="user" or digest(text)!=m["request_sha"] or request(text)!=m["title"] or i+1>=len(rows):continue
        r,content,reset,detail=rows[i+1]
        if r!="assistant" or reset or not detail:continue
        try:previous=json.loads(detail)
        except (ValueError,TypeError):continue
        if not isinstance(previous,dict):continue
        if previous.get("kind")=="writing" and valid(content) and digest(content)==a.get("draft_digest065") and version(previous)==a.get("draft_version065"):return True
        if previous.get("kind")=="text_repair065" and previous.get("draft_digest065")==a.get("draft_digest065") and previous.get("draft_version065")==a.get("draft_version065"):return True
    return False
def captured(chat,a):
    try:
        if not isinstance(a,dict) or a.get("kind")!="text_repair065":return None
        m=a.get(KEY)
        if not isinstance(m,dict) or set(m)!={"title","request_sha","html_sha"} or not safe_title(m["title"]):return None
        if not authorized_origin(chat,a,m):return None
        old=lookup(retained(chat),a.get("draft_digest065"),a.get("draft_version065"))
        if old is None:return None
        data=render(old[0],m["title"])
        return data if digest(data)==m["html_sha"] else None
    except (ValueError,TypeError,KeyError,AttributeError,RecursionError):return None
def handle(chat,text,title,a):
    old=source(chat,a);chat.add("user",text if not sensitive(text) and scrub(text)==text else "[Pominięto prywatny zakres dokumentu]")
    if title is False or old is None:return chat.result(HOLD,anchor=repair_anchor(*old) if old else None)
    try:
        data=render(old[0],title);anchor={**repair_anchor(*old),KEY:{"title":title,"request_sha":digest(text),"html_sha":digest(data)}}
        if captured(chat,anchor)!=data:return chat.result(HOLD,anchor=repair_anchor(*old))
        return chat.result("Przygotowałem dokument HTML do druku z dokładnej wersji tekstu. Układ jest dostosowany do A4, treść bez zmian. Zapisz dokument poniżej i otwórz go w przeglądarce do wydruku. Niczego jeszcze nie zapisałem w wybranym folderze ani nie wysłałem.",anchor=anchor)
    except (ValueError,TypeError,KeyError,UnicodeError):return chat.result(HOLD,anchor=repair_anchor(*old))
