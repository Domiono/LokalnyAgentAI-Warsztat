"""Follow-up height revision of the immediately previous verified parametric solid."""
import re,math,base64
from natural_chat import fold
BAD="Nie zmieniłem wysokości. Utwórz najpierw bryłę obrotową lub obrys w tej rozmowie; podaj wysokość 1–400 cm."
def anchor(kind,data,height=None):
 a={"kind":"local_chat_history","profile_solid063":kind,"points":data}
 if height is not None:a["height"]=height
 return a
def request(t,a):
 t=" ".join(fold(t).split()).rstrip(" .!?")
 m=re.fullmatch(r"(?:zmien|ustaw) wysokosc( tej bryly| bryly)? (?:na|do) ([0-9]{1,3}(?:[.,][0-9]{1,2})?)\s*cm",t)
 if not m:return None
 if m[1] is None and (not isinstance(a,dict) or a.get("profile_solid063") not in ("lathe","polygon")):return None
 return float(m[2].replace(",","."))/100
def revise(a,h):
 if not isinstance(a,dict) or a.get("kind")!="local_chat_history" or not .01<=h<=4:raise ValueError(BAD)
 kind=a.get("profile_solid063");points=a.get("points")
 if not isinstance(points,list) or not 2<=len(points)<=20 or any(not isinstance(p,(list,tuple)) or len(p)!=2 or any(type(v) not in (int,float) or not math.isfinite(v) for v in p) for p in points):raise ValueError(BAD)
 if kind=="lathe":
  import glb_lathe063 as m
  if set(a)!={"kind","profile_solid063","points"} or points[-1][0]<=0:raise ValueError(BAD)
  # Validate original profile as well before revision.
  if not 2<=len(points)<=12 or points[0][0]!=0 or any(not 0<=y<=4 or not .01<=r<=2 for y,r in points) or any(b[0]-x[0]<.001-1e-10 for x,b in zip(points,points[1:])):raise ValueError(BAD)
  new=[[y/points[-1][0]*h,r] for y,r in points]
  z,p,r=m.build(new);return z,p,r,anchor("lathe",new),m.answer(r)
 if kind=="polygon":
  import glb_polygon063 as m
  if set(a)!={"kind","profile_solid063","points","height"} or type(a["height"]) is not int or not 100<=a["height"]<=40000 or any(type(v) is not int for p in points for v in p):raise ValueError(BAD)
  height=round(h*10000);z,p,r=m.build((list(map(tuple,points)),height));return z,p,r,anchor("polygon",points,height),m.answer(r)
 raise ValueError(BAD)
def handle(chat,a,h):
 try:
  z,p,r,new,answer=revise(a,h)
  return chat.result("Zmieniłem tylko wysokość bryły; poprzedni model pozostaje w czacie. "+answer,anchor=new,photo_image=base64.b64encode(p).decode(),model_archive=base64.b64encode(z).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError):return chat.result(BAD)
