"""Bounded Polish description of a flat top and two side supports, with scoped width revision."""
import base64,copy,re
from natural_chat import fold
from absolute_model064 import recipe,pack
from local_blender059 import prepare,current,revision
from sketch_parts060 import bounds
HOLD="Nie zmieniłem modelu. Najpierw utwórz i pokaż w tej rozmowie własny blat na dwóch płytach; nie wracam do przypadkowego wcześniejszego szkicu."
BAD="Nie utworzyłem szkicu. Rozumiem prosty blat na dwóch pionowych płytach: podaj szerokość i głębokość blatu, grubość, wysokość spodu oraz grubość i głębokość płyt, z kolorami. Nie zastępuję innych elementów szablonem."
N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)"
COLORS={"brazowy":"784c29","brazowe":"784c29","ciemny":"333333","ciemne":"333333","czarny":"171717","czarne":"171717","bialy":"e8e8e8","biale":"e8e8e8","szary":"808080","szare":"808080"}
C="("+"|".join(COLORS)+")"
TOP=re.compile(C+r" blat (?:o wymiarach )?"+N+r"\s*(?:na|x|×)\s*"+N+r" cm,? (?:gruby na|o grubosci|grubosc) "+N+r" cm")
HEIGHT=re.compile(r"(?:spod blatu|dol blatu) "+N+r" cm (?:od podlogi|nad podloga|od ziemi)")
SIDES=re.compile(r"(?:(?:zamiast nog )?(?:daj|ustaw) (?:po bokach )?|(?:pod blatem )?)(?:dwie|2) "+C+r" plyty(?: po bokach)?,? (?:kazda )?"+N+r" cm grubosci i "+N+r" cm glebokosci")
LEAD=re.compile(r"(?:zrob|stworz|zbuduj|wymodeluj|przygotuj) (?:mi )?(?:prosty |prosta )?(?:stolik|stol|biurko|lawke|blat na plytach)(?: 3d)?")
EDIT=re.compile(r"(?:poszerz (?:sam )?blat do|zmien szerokosc blatu na|ustaw szerokosc blatu na) "+N+r" cm(?:\. ?(?:reszte zostaw|reszta bez zmian))?")
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 m=EDIT.fullmatch(t)
 if m:return "edit",float(m[1].replace(",","."))
 # Split only sentence separators, not decimal dots.
 rows=re.split(r"\.(?=\s|$)\s*",t);head=rows[0]
 if not LEAD.fullmatch(head) or not any("blat" in x and " cm" in x for x in rows[1:]):return None
 parts={}
 for row in rows[1:]:
  match=next(((key,m) for key,p in (("top",TOP),("height",HEIGHT),("sides",SIDES)) if (m:=p.fullmatch(row))),None)
  if not match or match[0] in parts:return "bad",None
  parts[match[0]]=match[1].groups()
 if set(parts)!={"top","height","sides"}:return "bad",None
 return "new",parts
def build(spec):
 c,w,d,t=spec["top"];h,=spec["height"];s,p,q=spec["sides"]
 W,D,T,H,P,Q=(float(x.replace(",",".")) for x in (w,d,t,h,p,q))
 if not (20<=W<=300 and 20<=D<=200 and 1.5<=T<=20 and 15<=H<=150 and 1.5<=P<=20 and 10<=Q<=D and P<=W*.18):raise ValueError(BAD)
 x=W*.4
 rows=[("box","blat",w,d,t,"0","0",h,COLORS[c]),("box","lewy",p,q,h,str(-x),"0","0",COLORS[s]),("box","prawy",p,q,h,str(x),"0","0",COLORS[s])]
 r=recipe(rows);r["name"]="opis_blatu_na_plytach";return r
def edit(source,width):
 if not 20<=width<=300 or source.get("name")!="opis_blatu_na_plytach" or [p["name"] for p in source["parts"]]!=["blat","lewy","prawy"]:raise ValueError(HOLD)
 r=copy.deepcopy(source);a=r["parts"][0];a["size"][0]=width/100
 if source==r:raise ValueError("Blat ma już tę szerokość.")
 b=bounds(a)
 for p in r["parts"][1:]:
  q=bounds(p)
  if abs(b[2][0]-q[2][1])>1e-8 or any(q[i][0]<b[i][0]-1e-8 or q[i][1]>b[i][1]+1e-8 for i in (0,1)):raise ValueError("Nie zwężę blatu poza obrys wsporników. Reszta pozostała bez zmian.")
 return r
def handle(chat,cmd,a):
 mode,value=cmd
 if mode=="bad":return chat.result(BAD)
 try:
  if mode=="new":
   r=build(value);x=r["parts"][2]["position"][0]*100;description=f"Z opisu zbudowałem blat i dwie płyty. Płyty umieściłem symetrycznie, środki {x:.1f} cm od osi; kolory przybliżyłem według nazw. ";prev=None
  else:
   if not isinstance(a,dict) or not a.get("natural_model064"):return chat.result(HOLD)
   old=current(chat,a);prev=revision(a)
   if not old or not prev:return chat.result(HOLD)
   r=edit(old["recipe"],value);description=f"Zmieniłem tylko szerokość blatu na {value:g} cm. Obie płyty i materiały pozostały bez zmian. "
  r,png,archive,report=pack(r);anchor,_=prepare(chat,r)
  anchor["natural_model064"]=True
  if prev:anchor["previous_sketch"]=prev
  if not current(chat,anchor):return chat.result(HOLD)
  w,h,d=report["dimensions_m"]
  return chat.result(description+f"Wymiary modelu {w*100:.1f} × {d*100:.1f} × {h*100:.1f} cm. Uproszczony szkic, nie fotorealizm ani obliczenie nośności. Rzeczywisty GLB w ZIP.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError) as e:
  return chat.result(str(e) if str(e).startswith(("Nie zwężę","Blat ma już")) else (HOLD if mode=="edit" else BAD))
