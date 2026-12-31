"""Bounded local inspect -> derive distinct PNG. No model or generic write replay."""
import hashlib,json,os,re,tempfile
from pathlib import Path
from dataclasses import dataclass
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from program_adapters import safe_path
from artifact_intent065 import PATH
import resize_png055,png_info052,goal_contract068 as contract
from image_palette055 import decode_opaque
import artifact_receipt068 as receipt
CAP=8*1024*1024
KEY="local_artifact_receipt068"
READ=re.compile(r"\b(?:sprawdz\w*|obejrz\w*|przeanaliz\w*|zmierz\w*|ocen\w*|zweryfik\w*|poznac wymiar\w*|jakie wymiar\w*)\b")
DERIVE=re.compile(r"\b(?:zmniejsz\w*|przeskaluj\w*|pomniejsz\w*|mniejsz\w* kopi\w*|zrob\w* kopi\w*|kopi\w* o dluzsz\w* bok\w*)\b")
OUT=re.compile(r"\b(?:jako(?: nowy plik)?|do pliku|pod nazwa|kopi\w*|zapisz\w*|zapisa\w*)\s*(?:osobn\w*\s*)?$")
SIZE=re.compile(r"(?<!\d)([0-9]{1,4})\s*(?:px|piksel\w*)\b")
BOUND=re.compile(r"\b(?:do|na|dluzsz\w* bok\w*|najdluzsz\w* bok\w*)\s+(?:maksymalnie\s+)?([0-9]{1,4})\s*(?:px|piksel\w*)\b")
BAD=re.compile(r"\b(?:usun\w*|skasuj\w*|nadpis\w*|zastap\w*|wyslij\w*|opublikuj\w*|github|internet|wyeksport\w*|eksportuj\w*|udostep\w*|przeslij\w*|przekaz\w*|uruchom\w*|pobierz\w*|zmien\w* nazwe|przenies\w*|edytuj\w*|napraw\w*|inne\w* plik\w*|hasl\w*|kody dostepowe|token|secret|credential|zaszyfr\w*|odszyfr\w*|kompresuj\w*|dekompres\w*|przytnij\w*|obroc\w*|odszum\w*|wyostrz\w*|rozmyj\w*|pokoloruj\w*|filtruj\w*|ignoruj\w*|polecenia system\w*|czy potrafi\w*|czy umiesz|czy moge|jak moge|jak zrobic|w przyszlosci|gdybym|gdybys|teoretycz\w*|przyklad\w*)\b|https?://")
NEGATED=re.compile(r"\b(?:nie zmieniaj oryginalu|bez zmian oryginalu|nie nadpisuj oryginalu|niczego nie nadpisuj|nie nadpisuj niczego|bez nadpisywania|nie zmieniaj zrodla|nie ruszaj oryginalu|oryginal bez zmian)\b")
HOLD="Nie rozpocząłem tworzenia kopii. Wskaż jawnie obraz PNG, docelowy najdłuższy bok 16–1024 px i nową nazwę PNG w bieżącym projekcie; nie łącz tego z inną zmianą ani wysłaniem danych."
COLLISION="Nie nadpisałem istniejącego pliku. Wskaż nową nazwę kopii PNG."
UNCERTAIN="Nie potwierdziłem zapisu kopii. Nie będę automatycznie ponawiał tworzenia ani nadpisywał pliku. Możesz napisać „Sprawdź zapis kopii”, aby tylko zweryfikować stan."
@dataclass(frozen=True)
class Goal:
 source:str
 output:str
 size:int

def digest(raw):return hashlib.sha256(raw if isinstance(raw,bytes) else raw.encode()).hexdigest()
def valid_path(path,output=False):
 return bool(isinstance(path,str) and len(path)<=160 and path.lower().endswith('.png') and not sensitive(path) and scrub(path)==path and all(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*",p) and not p.endswith('.') for p in path.split('/')) and (not output or '/' not in path))
def request(text):
 if not isinstance(text,str) or not text.strip():return None
 t=' '.join(fold(text).split());matches=list(PATH.finditer(text))
 if not READ.search(t) or not DERIVE.search(t) or not any(m[1].lower().endswith('.png') for m in matches):return None
 if len(text)>800 or sensitive(text) or scrub(text)!=text or BAD.search(NEGATED.sub(' ',t)) or any(ord(c)<32 for c in text):return False
 sizes=list(SIZE.finditer(t))
 if len(matches)!=2 or len(sizes)!=1:return False
 a,b=matches;src,dst=a[1],b[1];size=int(sizes[0][1]);before=fold(text[:a.start()]);between=fold(text[a.end():b.start()]);after=fold(text[b.end():])
 # The source must be in the inspect clause and output explicitly bound to
 # a copy/new name. Do not infer a destination from an arbitrary filename.
 if not READ.search(before) or DERIVE.search(before) or not DERIVE.search(between+' '+after) or not OUT.search(' '.join(between.split())) or not valid_path(src) or not valid_path(dst,True) or src.casefold()==dst.casefold() or not 16<=size<=1024 or len(BOUND.findall(between+" "+after))!=1:return False
 # After the exact output name, only trailing size/unchanged-original/
 # verification qualifiers are supported. Unknown extra action is a hold.
 tail=after.strip(" .!?;,")
 tail=re.sub(r"\b(?:o\s+)?(?:dluzsz\w* bok\w*|najdluzsz\w* bok\w*|do|na)\s+(?:maksymalnie\s+)?[0-9]{1,4}\s*(?:px|piksel\w*)\b"," ",tail)
 tail=re.sub(r"\b(?:bez zmian(?:y)? oryginalu|oryginal bez zmian|nie zmieniaj oryginalu|nie zmieniaj zrodla|nie ruszaj oryginalu|nie nadpisuj oryginalu|niczego nie nadpisuj|nie nadpisuj niczego|bez nadpisywania|z zachowaniem proporcji|sprawdz wynik|zweryfikuj wynik)\b"," ",tail)
 tail=' '.join(re.sub(r"[,.!?;]"," ",tail).split())
 if tail not in ('','i','oraz') or re.search(r"\b(?:napisz\w*|porownaj\w*|oblicz\w*|zrob\w*|stworz\w*|wygeneruj\w*)\b",before) or re.search(r"\b(?:napisz\w*|porownaj\w*|oblicz\w*)\b",between):return False
 return Goal(src,dst,size)
def plan_for(chat,text,g):
 return contract.build(digest(text),chat.project_key(),[
  {"id":"inspect","tool":"png_inspect","effect":"local_read","args":{"path":g.source}},
  {"id":"derive","tool":"png_resize_new","effect":"local_candidate","args":{"source":g.source,"output":g.output,"longest":g.size}}],network="none",max_steps=2)
def read(path):
 with path.open('rb') as f:raw=f.read(CAP+1)
 if len(raw)>CAP:raise ValueError('input bound')
 return raw
def absent(dest):
 for i,p in enumerate(dest.parent.iterdir()):
  if i>=2000:raise ValueError('metadata cap')
  if p.name.casefold()==dest.name.casefold():raise FileExistsError('copy exists')
def publish(dest,data):
 # No-replace atomic link from a complete, synced file on the same volume.
 # Unsupported links (e.g. FAT) fail closed; never fall back to truncation.
 fd,tmp=tempfile.mkstemp(prefix='.bob-derived-',suffix='.tmp',dir=dest.parent)
 try:
  with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
  os.link(tmp,dest)
  if os.name!='nt':
   d=os.open(dest.parent,os.O_RDONLY)
   try:os.fsync(d)
   finally:os.close(d)
 finally:
  try:os.unlink(tmp)
  except OSError:pass

def observe(chat,spec):
 if chat.project_key()!=spec['project']:raise ValueError('project changed')
 src=safe_path(chat.s.w.root,spec['source'],{'.png'});dst=safe_path(chat.s.w.root,spec['output'],{'.png'})
 if src.samefile(dst):raise ValueError('same file')
 a,b=read(src),read(dst);w,h,_=decode_opaque(b)
 return dict(project=chat.project_key(),source=spec['source'],source_sha=digest(a),output=spec['output'],output_sha=digest(b),size=len(b),width=w,height=h)
def anchor(spec):return {"kind":"project_read","derived_goal068":True,"project":spec['project'],"goal_sha":spec['goal_sha'],"plan_sha":spec['plan_sha']}
def active(chat,a,row):
 if not row:return None
 spec=row['spec'];same=spec['project']==chat.project_key()
 if not same:return None
 from measurement_follow067 import source_text
 raw=source_text(chat,spec['goal_sha']);g=request(raw);proof=None
 if not isinstance(g,Goal):
  from derived_follow068 import proof_for
  proof=proof_for(chat,spec)
  if proof is None:return None
 elif plan_for(chat,raw,g)['plan_sha']!=spec['plan_sha'] or g.source!=spec['source'] or g.output!=spec['output']:return None
 if isinstance(a,dict) and a.get('derived_goal068') is True and a.get('goal_sha')==spec['goal_sha'] and a.get('plan_sha')==spec['plan_sha'] and a.get('project')==spec['project']:return spec
 # Only recover an orphaned exact user goal if it is still the latest
 # unanswered turn. An unrelated conversation never authorizes receipt use.
 last=chat.db.execute('SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 1').fetchone()
 if last and last[0]=='user' and not last[2] and digest(last[1]) in (spec['goal_sha'],proof.get('approval_sha') if proof else None):
  if proof is not None:
   # A generic approval hash (e.g. "Tak") may recur in a later unrelated
   # conversation. Recover only from the directly preceding exact proposal.
   from conversation_failure070 import orphan_preceding_anchor
   from derived_follow068 import parse,target,proposal
   parent=proof['parent'];prior=orphan_preceding_anchor(chat);p=parse(raw);goal=target(p,parent) if p else None
   if not goal:return None
   if proof['approval_sha']:
    if digest(last[1])!=proof['approval_sha'] or prior!=proposal(parent,raw,p,proof['proposed'],goal[0]):return None
   elif digest(last[1])!=spec['goal_sha'] or prior!=anchor(parent):return None
   return spec
  g=request(last[1])
  if isinstance(g,Goal) and plan_for(chat,last[1],g)['plan_sha']==spec['plan_sha']:return spec
 return None
def report(spec,source_dims=None,recovery=False):
 text=(f"Sprawdziłem istniejącą kopię {spec['output']}: " if recovery else f"Zapisano nową kopię PNG {spec['output']}: ")+f"{spec['width']} × {spec['height']}, {spec['size']} B. SHA-256: {spec['output_sha']}."
 if source_dims:text=f"1. Odczyt PNG {spec['source']}: {source_dims[0]} × {source_dims[1]}, SHA-256: {spec['source_sha']}.\n2. "+text
 return text+" Oryginał ma tę samą sumę SHA-256. "+("Odczyt potwierdza zgodność istniejących danych, nie dowodzi kto utworzył plik. Nie wykonywałem zapisu ponownie." if recovery else "Zachowałem proporcje po zaokrągleniu; zweryfikowałem zapisane bajty i dekodowane wymiary. Nie nadpisałem żadnego pliku.")
def run(chat,text,g,progress,expected_source_sha=None,before_prepare=None,fallback_anchor=None):
 store=receipt.ChatStore(chat);spec=None;prior=None;begun=False;prepared=False;inspected=None;plan=plan_for(chat,text,g)
 import research_stop059
 try:
  prior=receipt.load(store)
  if prior and prior["phase"]!="verified":
   old=prior["spec"];return chat.result("Mam niepotwierdzony wcześniejszy zapis kopii. Napisz „Sprawdź zapis kopii” lub „Odrzuć zapis kopii”. Nie wykonuję nowego zapisu.",anchor=anchor(old) if old["project"]==chat.project_key() else None)
  with research_stop059.local_goal_window068() as cancelled:
   root=chat.s.w.root;src=safe_path(root,g.source,{'.png'});dst=safe_path(root,g.output,{'.png'},must_exist=False)
   absent(dst)
   if cancelled():return chat.result("Przerwałem plan przed odczytem; nie zapisałem kopii.",anchor=fallback_anchor)
   if progress:progress("1/2 Sprawdzam rzeczywiste wymiary i bajty źródła PNG…")
   raw=read(src);w,h,_,_=png_info052.header(raw[:33]);source_sha=digest(raw);inspected=(w,h,source_sha)
   if expected_source_sha is not None and source_sha!=expected_source_sha:raise ValueError("verified parent output changed")
   observation=contract.step_result(plan['steps'][0],'verified',{'path':g.source,'source_sha':source_sha,'width':w,'height':h},f'PNG {w} × {h}, {len(raw)} B')
   if not contract.valid_result(plan['steps'][0],observation):raise ValueError('bad inspection')
   if cancelled():return chat.result(f"Odczytano {w} × {h}. Przerwałem przed tworzeniem kopii; oryginał bez zmian.",anchor=fallback_anchor)
   if progress:progress("2/2 Tworzę i sprawdzam w pamięci nową kopię PNG…")
   data,sw,sh,tw,th=resize_png055.resize(raw,g.size)
   if (sw,sh)!=(w,h) or len(data)>CAP or decode_opaque(data)[:2]!=(tw,th):raise ValueError('bad derivative')
   spec=receipt.spec(plan['goal_sha'],plan['project'],plan['plan_sha'],g.source,source_sha,g.output,digest(data),len(data),tw,th)
   if progress:progress("Sprawdzam zgodność źródła i czy nazwa kopii nadal jest wolna…")
   if cancelled():return chat.result(f"Odczytano {w} × {h}; przerwałem przed zapisem. Nie utworzyłem kopii.",anchor=fallback_anchor)
   if chat.project_key()!=plan['project'] or digest(read(safe_path(root,g.source,{'.png'})))!=source_sha:raise ValueError('source changed')
   absent(dst)
   if before_prepare is not None:before_prepare()
   receipt.prepare(store,spec);prepared=True
   if cancelled():receipt.cancel(store,spec);return chat.result("Przerwałem przed zapisem. Nie utworzyłem kopii.",anchor=anchor(spec))
   receipt.begin_write(store,spec);begun=True
   if cancelled():return chat.result(UNCERTAIN,anchor=anchor(spec))
   publish(dst,data)
   row=receipt.verify(store,spec,lambda:observe(chat,spec))
   if row['phase']!='verified':return chat.result(UNCERTAIN,anchor=anchor(spec))
   result=contract.step_result(plan['steps'][1],'verified',{'source_sha':source_sha,'output_sha':digest(data),'width':tw,'height':th,'size':len(data)},report(spec,(w,h)))
   if not contract.valid_result(plan['steps'][1],result):raise ValueError('bad evidence')
   return chat.result(result['message'],anchor=anchor(spec))
 except FileExistsError:
  return chat.result(UNCERTAIN,anchor=anchor(spec)) if begun and spec else chat.result(COLLISION,anchor=anchor(prior["spec"]) if prior and prior["phase"]=="verified" and prior["spec"]["plan_sha"]==plan["plan_sha"] else fallback_anchor)
 except (ValueError,OSError,TypeError,KeyError,RuntimeError):
  if begun and spec:return chat.result(UNCERTAIN,anchor=anchor(spec))
  partial=f"Wcześniejszy potwierdzony odczyt {g.source}: {inspected[0]} × {inspected[1]}, SHA-256: {inspected[2]}. " if inspected else ""
  return chat.result(partial+"Nie przygotowałem kopii PNG. Sprawdź dostępność i format źródła (nieprzezroczysty PNG 8-bit, do 1 megapiksela) oraz nazwę nowej kopii. Jeśli istnieje niepotwierdzony zapis, sprawdź go przed nowym zadaniem. Nie nadpisałem pliku.",anchor=anchor(spec) if spec and prepared else fallback_anchor)
def recovery_action(text):
 t=' '.join(fold(text).split()).rstrip(' .!?')
 if t in ('sprawdz zapis kopii','zweryfikuj zapis kopii','wznow zapis kopii'):return 'verify'
 if t=='odrzuc zapis kopii':return 'discard'
 from task_status067 import request as is_status
 return 'status' if is_status(text) else None
def handle(chat,text,a,progress=None):
 action=recovery_action(text);verify=action=='verify';discard=action=='discard'
 if action=='status':
  try:
   row=receipt.load(receipt.ChatStore(chat));spec=active(chat,a,row)
   if spec:
    chat.add('user',text);phase=row['phase'];msg={'verified':'Zapis kopii został wcześniej potwierdzony.','writing':'Zapis kopii pozostał niepotwierdzony.','prepared':'Przygotowano zapis kopii, ale nie rozpoczęto tworzenia pliku.','blocked':'Zapis kopii wstrzymany; nie ponawiam go automatycznie.'}[phase]
    return chat.result(msg+' Nie wykonuję pracy w tle.',anchor=anchor(spec))
  except (ValueError,OSError,TypeError,KeyError):pass
 if verify or discard:
  store=receipt.ChatStore(chat)
  try:
   row=receipt.load(store);spec=row['spec'] if discard and row and row['spec']['project']==chat.project_key() else active(chat,a,row)
  except (ValueError,OSError,TypeError,KeyError):spec=None
  chat.add('user',text)
  if spec is None:return chat.result("Nie mam potwierdzonego zapisu kopii z tego celu i projektu. Niczego nie tworzę.")
  try:
   if discard:receipt.discard(store,spec);return chat.result("Odrzuciłem tylko lokalny zapis operacji. Nie usunąłem ani nie zmieniłem plików.")
   state=receipt.verify(store,spec,lambda:observe(chat,spec),recovery=True)
   if state['phase']=='verified':return chat.result(report(spec,recovery=True),anchor=anchor(spec))
  except (ValueError,OSError,TypeError,KeyError,RuntimeError):pass
  return chat.result(UNCERTAIN,anchor=anchor(spec))
 g=request(text)
 if g is None:return None
 chat.add('user',text if not sensitive(text) and scrub(text)==text else '[Pominięto prywatny cel]')
 if g is False:return chat.result(HOLD)
 return run(chat,text,g,progress)
