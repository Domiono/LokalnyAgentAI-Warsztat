"""QA-only bounded viewport selector, not product behaviour or actual device proof."""
import re
PKG='pl.localagent.ai.bob'
TITLE='Pola i kroki rejestru (bez kodu)'
CONTROL=re.compile(r'^(?:Nazwa programu rejestru|Nazwa (?:pola wpisu|pola wyliczanego|parametru filtra|wyniku rejestru) \d+|Typ (?:pola wpisu|parametru filtra) \d+|Element wzoru \d+|Dodaj (?:pole wpisu|pole wyliczane|parametr filtra|krok rejestru|wynik rejestru)|Działanie rejestru \d+|Źródło (?:kroku|wyniku) rejestru \d+)$')
class Hold(ValueError):pass
def rect(n):
 b=re.fullmatch(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]',n.get('bounds',''))
 if not b:return None
 x,y,X,Y=map(int,b.groups());return (x,y,X,Y) if X>x and Y>y else None
def control(n,pkg):
 return n.get('package')==pkg and n.get('enabled')=='true' and n.get('class') in ('android.widget.EditText','android.widget.Button','android.widget.Spinner') and any(CONTROL.fullmatch(n.get(k,'')) for k in ('text','content-desc')) and rect(n)
def selection(root,pkg,owner):
 if owner!=pkg:raise Hold('foreground owner differs')
 def owned(n,rid,cls=None,visible=True):
  return n.get('package')==pkg and n.get('resource-id')==rid and n.get('enabled')=='true' and (cls is None or n.get('class')==cls) and (not visible or rect(n))
 def only(items,msg):
  if len(items)!=1:raise Hold(msg)
  return items[0]
 candidates=[n for n in root.iter('node') if n.get('package')==pkg and n.get('class')=='android.widget.ScrollView' and n.get('enabled')=='true' and rect(n)]
 title_like=[n for n in root.iter('node') if n.get('resource-id')=='android:id/alertTitle' and n.get('text')==TITLE]
 if title_like:
  # Real API35 form title remains in its dialog hierarchy with zero bounds after
  # IME shrink. Do not infer ownership from a hidden label alone.
  title=only(title_like,'ambiguous modal title')
  if not owned(title,'android:id/alertTitle','android.widget.TextView',False):raise Hold('foreign or disabled modal title')
  panel=only([n for n in root.iter('node') if owned(n,'android:id/parentPanel','android.widget.LinearLayout') and any(c is title for c in n.iter('node'))],'no unique current modal parent')
  top=only([n for n in panel.iter('node') if owned(n,'android:id/topPanel',visible=False) and any(c is title for c in n.iter('node'))],'title outside own modal top panel')
  custom=only([n for n in panel.iter('node') if owned(n,'android:id/customPanel','android.widget.FrameLayout') and not any(c is title for c in n.iter('node'))],'no unique visible form panel')
  actions=only([n for n in panel.iter('node') if owned(n,'android:id/buttonPanel')],'no exact visible modal actions')
  # Name and resource-id both bound to actual visible buttons in same modal.
  for rid,label in (('android:id/button1','pokaż plan'),('android:id/button2','anuluj')):
   only([n for n in actions.iter('node') if owned(n,rid,'android.widget.Button') and n.get('text','').casefold()==label],'modal action identity differs')
  if any(c is actions for c in custom.iter('node')) or any(c is custom for c in actions.iter('node')):raise Hold('form and button panels overlap structurally')
  matches=[]
  for n in candidates:
   if n.get('scrollable')!='true' or n.get('resource-id')=='android:id/buttonPanel' or not any(c is n for c in custom.iter('node')):continue
   b=rect(n);pb=rect(custom)
   if not (pb[0]<=b[0]<b[2]<=pb[2] and pb[1]<=b[1]<b[3]<=pb[3]):continue
   if any(control(c,pkg) and b[0]<=rect(c)[0]<rect(c)[2]<=b[2] and b[1]<=rect(c)[1]<rect(c)[3]<=b[3] for c in n.iter('node')):matches.append(n)
  leaves=[n for n in matches if not any(k is not n and any(d is k for d in n.iter('node')) for k in matches)]
  hit=only(leaves,'no unique anchored form viewport');mode='form'
 else:
  # A form with missing identity must not silently become a generic viewport.
  if any(control(n,pkg) for n in root.iter('node')):raise Hold('form controls without exact modal title')
  hit=only(candidates,'no unique non-form viewport');mode='nonform'
 x,y,X,Y=rect(hit)
 if X-x<80 or Y-y<120:raise Hold('viewport is too small')
 return (mode,(x,y,X,Y))
def select(root,pkg,owner):return selection(root,pkg,owner)[1]
def gesture(b,direction):
 if direction not in (1,-1):raise Hold('invalid direction')
 x,y,X,Y=b;v=int(y+(Y-y)*.25);w=int(y+(Y-y)*.75)
 if w-v<50:raise Hold('gesture too small')
 return ((x+X)//2,w if direction==1 else v,(x+X)//2,v if direction==1 else w)
