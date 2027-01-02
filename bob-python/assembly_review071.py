"""Optional visual multi-solid review using existing geometry ownership and runtime.
Isolated prototype. Never dispatches a model, writes a project, or authorizes external operations.
"""
import copy,math
from decimal import Decimal
import geometry_chat_pilot as gp
import goal_contract068 as c
from geometry_form070 import compile_form,cm
from geometry_desktop_review070 import Review,LocalRuntime,need,Hold,sha
from revision_pilot070 import nearest
from scene_render066 import scene
from glb_preview060 import raster
from assembly_mesh071 import expect,export
def compile_assembly(form):
 need(gp.fields(form,"assembly contacts") and isinstance(form["assembly"],list) and 2<=len(form["assembly"])<=6 and isinstance(form["contacts"],list) and 1<=len(form["contacts"])<=15)
 rows=[];checks={};human=[]
 for p in form["assembly"]:
  need(gp.fields(p,"name origin_cm pivot_cm form"))
  approved,check,summary=compile_form(p["form"]);gp.valid(approved)
  name=p["name"];need(type(name)==str)
  origin=cm(p["origin_cm"],-500,500);pivot=cm(p["pivot_cm"],-500,500)
  rows.append({"id":name,"origin":origin,"pivot":pivot,"approved":approved})
  checks[name]=check
  human.append(f"Część {name}: położenie {p['origin_cm']} cm, punkt obrotu {p['pivot_cm']} cm względem części.\n"+summary)
 contacts=[]
 for e in form["contacts"]:
  need((gp.fields(e,"lower upper samples_cm") or gp.fields(e,"lower upper samples_cm axis")) and isinstance(e["samples_cm"],list) and 3<=len(e["samples_cm"])<=5)
  samples=[cm(q,-500,500) for q in e["samples_cm"]]
  spec={"lower":e["lower"],"upper":e["upper"],"samples":samples}
  if "axis" in e:
   need(type(e["axis"])==int and e["axis"] in (0,1));spec["axis"]=e["axis"]
   human.append(f"Styk boczny ({'XY'[e['axis']]}) {e['lower']} → {e['upper']}: punkty {e['samples_cm']} cm.")
  else:human.append(f"Styk {e['lower']} → {e['upper']}: punkty {e['samples_cm']} cm.")
  contacts.append(spec)
 plan={"schema":"bob.csg.assembly.proof.1","parts":rows,"contacts":contacts};expect(plan)
 need(c.bounded_json(form,60000) and c.bounded_json(plan,65536))
 human.append("Osobne edytowalne części, materiały i punkty obrotu. Sprawdzam rzeczywiste siatki, wskazane styki i brak nakładania obwiedni. To kontrola geometrii, nie wytrzymałości. Podgląd nie jest zdjęciem. Bez internetu i zapisu w projekcie.")
 return plan,checks,"\n\n".join(human)
class AssemblyReview(Review):
 def cancel(self):
  super().cancel();self._assembly_current=None
 def _offer(self,form,scope,explicit,reuse=None):
  need(self.enabled and explicit is True and isinstance(scope,str) and __import__('re').fullmatch(r"[a-f0-9]{64}",scope) is not None)
  need(c.bounded_json(form,60000));form=gp.json_exact(c.canonical(form).encode());plan,checks,summary=compile_assembly(form)
  # Compile and validate before touching a current valid review.
  until=self.deadline(self.epoch,30);self.cancel();self.scope=scope;self.until=until
  self.selection={"assembly":plan,"checks":checks,"form":form,"summary":summary,"reuse":reuse or {}}
  self.draft=self.seal("assembly-draft",c.digest([plan,checks,summary]))
  return self.draft,summary
 def offer(self,form,scope,explicit=False):
  if isinstance(form,dict) and "assembly" in form:return self._offer(form,scope,explicit)
  return super().offer(form,scope,explicit)
 def offer_revision(self,token,scope,name,material,pivot_cm,explicit=False):
  need(self.same(token,self.review) and self._assembly_current is not None)
  need(self.current(scope) and explicit is True and type(name)==str and (material is not None or pivot_cm is not None))
  snapshot=self._assembly_current;form=copy.deepcopy(snapshot["form"])
  matches=[p for p in form["assembly"] if p["name"]==name];need(len(matches)==1)
  chosen=matches[0]
  if material is not None:chosen["form"]["material"]=copy.deepcopy(material)
  if pivot_cm is not None:chosen["pivot_cm"]=copy.deepcopy(pivot_cm)
  need(form!=snapshot["form"])
  return self._offer(form,scope,True,snapshot["receipts"])
 def select(self,token,scope,*,explicit=False,confirmed_idle=lambda:False,cancelled=lambda:False):
  if not isinstance(self.selection,dict) or "assembly" not in self.selection:
   return super().select(token,scope,explicit=explicit,confirmed_idle=confirmed_idle,cancelled=cancelled)
  need(self.same(token,self.draft))
  epoch=self.epoch;selected=self.selection
  def active():
   return self.current(scope) and self.owned(epoch) and not cancelled() and self.owned(epoch)
  try:
   need(active() and explicit is True and self.same(token,self.draft))
   until=self.deadline(epoch,20);self.draft=None;self.until=until
   if isinstance(self.runtime,LocalRuntime):self.runtime.verify()
   need(confirmed_idle() is True and active())
   receipts={};reuse=selected["reuse"];ran=[]
   for part in selected["assembly"]["parts"]:
    need(active());name=part["id"];approved=part["approved"]
    key=c.digest(approved["geometry"])
    old=reuse.get(name)
    if old is not None and old[0]==key:receipt=old[1]
    else:receipt=self.runtime.run(approved,lambda:not active());ran.append(name)
    need(active())
    v,f,_=gp.verify_mesh(c.canonical(approved["geometry"]).encode(),receipt)
    for check in selected["checks"][name]:
     actual=nearest(v,f,check);expected=check["distance"]
     need(actual is None if expected is None else actual is not None and abs(actual-expected)<=.001)
    receipts[name]=(key,bytes(receipt))
   raw,proof=export(selected["assembly"],{n:v[1] for n,v in receipts.items()});triangles,metrics,_=scene(raw)
   preview=raster(triangles,"iso");need(active())
   until=self.deadline(epoch,60);self.artifact=bytes(raw);self.sha=sha(raw);self.selection=None;self.until=until
   self._assembly_current={"form":selected["form"],"receipts":receipts}
   self.review=self.seal("review",self.sha)
   proof.update({"triangles":len(triangles),"volume":sum(x["volume"] for x in proof["parts"].values()),"assembly":True,"computed_parts":ran})
   return self.review,self.sha,bytes(preview),proof
  except Exception:
   self.cancel_owned(epoch);raise Hold("Nie potwierdziłem modelu. Niczego nie zapisano.")
