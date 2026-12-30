"""Model-free actual grouped numeric chart: positive and negative sums, zero axis."""
import re,base64,unicodedata
from decimal import Decimal
from csv_group055 import report,HEAD
from csv_stats054 import display
from program_adapters import safe_path
from material_jobs import png_bytes
from project_read import scrub
BAD="Nie przygotowałem wykresu. Wymagam jednoznacznego CSV UTF-8 (do 1000 rekordów), dwóch różnych kolumn, od 1 do 12 poprawnych grup i bez chronionych nagłówków."
SENSITIVE=re.compile(r"(?i)pass|haslo|hasło|token|secret|credential|private.key|api.key|pesel|pin|numer.karty")
# Small deterministic 5x7 pixel font, label abbreviations in picture; exact text in chat.
FONT={
"0":"0e11111315110e","1":"040c040404040e","2":"0e11010204081f","3":"1e010e0101110e","4":"02060a121f0202","5":"1f101e0101110e","6":"06101e1111110e","7":"1f010204080808","8":"0e11110e11110e","9":"0e11110f01020c",
"A":"0e11111f111111","B":"1e11111e11111e","C":"0e11101010110e","D":"1c12111111121c","E":"1f10101e10101f","F":"1f10101e101010","G":"0e11101711110e","H":"1111111f111111","I":"0e04040404040e","J":"0101010111110e","K":"11121418141211","L":"1010101010101f","M":"111b1515111111","N":"11191513111111","O":"0e11111111110e","P":"1e11111e101010","Q":"0e11111115120d","R":"1e11111e141211","S":"0f10100e01011e","T":"1f040404040404","U":"1111111111110e","V":"11111111110a04","W":"11111115151b11","X":"11110a040a1111","Y":"11110a04040404","Z":"1f01020408101f",
"-":"0000001f000000",",":"00000000040408",".":"00000000000004",":":"00040000040000","?":"0e110102040004"," ":"00000000000000"}
def request(text):
 m=re.fullmatch(rf"(?iu)(?:zrób|zrob|utwórz|utworz|pokaż|pokaz)\s+wykres\s+(?:sum\s+)?kolumn(?:ę|e|y)\s+({HEAD})\s+(?:według|wedlug)\s+kolumny\s+({HEAD})\s+w\s+pliku\s+([A-Za-z0-9_./-]{{1,160}}\.csv)[?!]?",text.strip())
 return (m[3],m[1].strip(),m[2].strip()) if m else None
def abbreviated(s,n):
 t="".join(c for c in unicodedata.normalize("NFKD",s.upper().replace("Ł","L")) if not unicodedata.combining(c))
 t="".join(c if c in FONT else "?" for c in t)
 return t if len(t)<=n else t[:n-1]+"."
def chart(groups,partial):
 pairs=sorted(groups.items(),key=lambda x:(-x[1][1],x[0]))
 nums=[v[1] for _,v in pairs];minimum=min(Decimal(0),*nums);maximum=max(Decimal(0),*nums)
 W=640;H=52+34*len(pairs);rgb=bytearray(bytes((22,28,34))*(W*H))
 def box(x,y,w,h,c):
  x=max(0,x);y=max(0,y);w=min(w,W-x);h=min(h,H-y)
  for row in range(y,y+h):
   i=(row*W+x)*3;rgb[i:i+w*3]=bytes(c)*w
 def text(s,x,y,scale=1,c=(229,236,240)):
  for k,ch in enumerate(s):
   for j,v in enumerate(bytes.fromhex(FONT.get(ch,FONT["?"]))):
    for i in range(5):
     if v&(1<<(4-i)):box(x+(k*6+i)*scale,y+j*scale,scale,scale,c)
 LEFT,RIGHT=158,488
 span=maximum-minimum
 def xp(v):return (LEFT+RIGHT)//2 if not span else LEFT+int(((v-minimum)*(RIGHT-LEFT)/span+Decimal(".5")).to_integral_value(rounding="ROUND_FLOOR"))
 zero=xp(Decimal(0))
 text("SUMY GRUP" if not partial else "SUMY GRUP - CZESCIOWY",12,10,2)
 text(abbreviated(display(minimum),20),zero-3 if not span else LEFT,29)
 if maximum!=minimum:text(abbreviated(display(maximum),20),max(LEFT,RIGHT-6*len(abbreviated(display(maximum),20))),29)
 if minimum<0<maximum:text("0",zero-3,29)
 box(zero,42,1,H-48,(140,151,160))
 for i,(name,(n,v)) in enumerate(pairs):
  y=43+i*34;end=xp(v)
  text(abbreviated(name,12),12,y+7,2)
  if end!=zero:box(min(end,zero),y+3,abs(end-zero),22,(53,191,169) if v>0 else (232,116,117))
  elif v:box(zero if v>0 else zero-1,y+3,1,22,(53,191,169) if v>0 else (232,116,117))
  else:box(zero,y+8,2,12,(173,182,188))
  label=abbreviated(display(v),22);text(label,500,y+(7 if len(label)<=11 else 10),2 if len(label)<=11 else 1)
  box(12,y+32,616,1,(47,57,65))
 return png_bytes(W,H,rgb,3),pairs
def build(raw,value,group):
 if SENSITIVE.search(value) or SENSITIVE.search(group) or scrub(value)!=value or scrub(group)!=group:raise ValueError(BAD)
 d={};answer=report(raw,value,group,d)
 if not 1<=len(d.get("groups",{}))<=12:raise ValueError(BAD)
 png,pairs=chart(d["groups"],d["partial"])
 return png,"Wykres słupkowy rzeczywistych sum. Wartości dodatnie po prawej od zera, ujemne po lewej. Etykiety na obrazie skrócone, pełne wartości poniżej.\n"+answer
def handle(chat,cmd):
 path,val,group=cmd
 try:
  p=safe_path(chat.s.w.root,path,{".csv"})
  with p.open("rb") as f:raw=f.read(80001)
  if len(raw)>80000:raise ValueError(BAD)
  png,answer=build(raw.decode("utf-8","strict"),val,group)
  return chat.result(answer,anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode())
 except (OSError,ValueError,TypeError):return chat.result(BAD)
