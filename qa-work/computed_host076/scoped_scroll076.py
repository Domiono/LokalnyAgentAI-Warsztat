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
def select(root,pkg,owner):
 if owner!=pkg:raise Hold('foreground owner differs')
 candidates=[n for n in root.iter('node') if n.get('package')==pkg and n.get('class')=='android.widget.ScrollView' and n.get('enabled')=='true' and rect(n)]
 title=[n for n in root.iter('node') if n.get('package')==pkg and n.get('resource-id')=='android:id/alertTitle' and n.get('text')==TITLE and rect(n)]
 if len(title)>1:raise Hold('ambiguous modal title')
 if title:
  # Select only a scrollable viewport with actual visible accessible form controls.
  matches=[]
  for n in candidates:
   if n.get('scrollable')!='true':continue
   b=rect(n)
   if any(control(c,pkg) and b[0]<=rect(c)[0]<rect(c)[2]<=b[2] and b[1]<=rect(c)[1]<rect(c)[3]<=b[3] for c in n.iter('node')):matches.append(n)
  # If framework includes an outer nested scroll ancestor, choose only
  # its unique innermost matching descendant. Disjoint/ambiguous holds.
  leaves=[n for n in matches if not any(k is not n and any(d is k for d in n.iter('node')) for k in matches)]
  if len(leaves)!=1:raise Hold('no unique anchored form viewport')
  hit=leaves[0]
 else:
  if len(candidates)!=1:raise Hold('no unique non-form viewport')
  hit=candidates[0]
 x,y,X,Y=rect(hit)
 if X-x<80 or Y-y<120:raise Hold('viewport is too small')
 return (x,y,X,Y)
def gesture(b,direction):
 if direction not in (1,-1):raise Hold('invalid direction')
 x,y,X,Y=b;v=int(y+(Y-y)*.25);w=int(y+(Y-y)*.75)
 if w-v<50:raise Hold('gesture too small')
 return ((x+X)//2,w if direction==1 else v,(x+X)//2,v if direction==1 else w)
