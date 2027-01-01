"""Host-only transactional reviewed assembly revision: material selection + new components.
No language-model authority, arbitrary external GLB, file writes, remote work or project dispatch.
"""
import copy,re
import geometry_chat_pilot as gp
import goal_contract068 as c
from assembly_review071 import AssemblyReview,compile_assembly
from assembly_mesh071 import export
from geometry_desktop_review070 import need,Hold,sha
from glb_fit062 import parse
from world_pbr068 import vecs,refs

def exact(value,limit):
 need(c.bounded_json(value,limit))
 return gp.json_exact(c.canonical(value).encode())

def revise_form(original,request):
 """Only explicit existing names/materials and complete appended typed parts/contact samples."""
 form=exact(original,60000);request=exact(request,40000)
 need(gp.fields(request,"materials add_parts add_contacts") or gp.fields(request,"materials add_parts add_contacts replace_parts"))
 replacements=request.get("replace_parts",{})
 changes=request["materials"];added=request["add_parts"];contacts=request["add_contacts"]
 need(type(changes)==dict and len(changes)<=6 and type(added)==list and len(added)<=3 and type(contacts)==list and len(contacts)<=15)
 need(type(replacements)==dict and len(replacements)<=3 and not set(replacements)&set(changes))
 need(bool(changes or added or replacements) and bool(added)==bool(contacts))
 old_names={p["name"] for p in form["assembly"]};need(set(changes)<=old_names and set(replacements)<=old_names)
 new_names=set()
 for p in added:
  need(gp.fields(p,"name origin_cm pivot_cm form") and type(p["name"])==str and p["name"] not in old_names|new_names)
  new_names.add(p["name"])
 for e in contacts:
  need(gp.fields(e,"lower upper samples_cm") and type(e["lower"])==str and type(e["upper"])==str and bool({e["lower"],e["upper"]}&new_names))
 old_count=len(form["assembly"]);changed=[];replaced=[]
 for p in form["assembly"]:
  name=p["name"]
  if name in replacements:
   need(type(replacements[name])==dict and replacements[name]!=p["form"]);p["form"]=copy.deepcopy(replacements[name]);replaced.append(name)
  if name in changes:
   mat=changes[name];need(type(mat)==list and len(mat)==5 and all(type(x) in (float,int) and 0<=x<=100 for x in mat))
   if p["form"]["material"]!=mat:
    p["form"]["material"]=copy.deepcopy(mat);changed.append(name)
 need(bool(changed or added or replaced))
 form["assembly"].extend(copy.deepcopy(added));form["contacts"].extend(copy.deepcopy(contacts))
 plan,checks,summary=compile_assembly(form)
 need(len(form["assembly"])==old_count+len(added))
 return form,plan,checks,summary,changed,[p["name"] for p in added],replaced

def verify_retained(old_raw,new_raw,old_form,new_form,changed,added,replaced):
 """Independently verify every old part exact GLB vertex/index bytes and pose after recompute."""
 a,ab=parse(old_raw);b,bb=parse(new_raw);ab=ab[8:];bb=bb[8:]
 n=len(old_form["assembly"]);need(len(b["nodes"])==n+len(added))
 need(b["nodes"][:n]==a["nodes"] and b["meshes"][:n]==a["meshes"])
 if not replaced:
  need(bb[:len(ab)]==ab and b["accessors"][:len(a["accessors"])]==a["accessors"] and b["bufferViews"][:len(a["bufferViews"])]==a["bufferViews"])
 need(new_form["contacts"][:len(old_form["contacts"])]==old_form["contacts"])
 result={};out,_,_=compile_assembly(new_form)
 for i,(before,after) in enumerate(zip(old_form["assembly"],new_form["assembly"])):
  name=before["name"];need(after["name"]==name)
  orig=copy.deepcopy(before)
  if name in replaced:orig["form"]=after["form"]
  else:orig["form"]["material"]=after["form"]["material"]
  need(orig==after)
  oldmat=a["materials"][i];newmat=b["materials"][i]
  if name not in changed and name not in replaced:need(oldmat==newmat and before==after)
  else:
   m=out["parts"][i]["approved"]["geometry"]["material"]
   need(newmat=={"name":name+"_material","pbrMetallicRoughness":{"baseColorFactor":m["baseColor"]+[1],"metallicFactor":m["metallic"],"roughnessFactor":m["roughness"]}} and (name in replaced or newmat!=oldmat))
  p=a["meshes"][i]["primitives"][0];q=b["meshes"][i]["primitives"][0]
  av=vecs(a,ab,p["attributes"]["POSITION"],3);bv=vecs(b,bb,q["attributes"]["POSITION"],3)
  old_ix=refs(a,ab,p,len(av));new_ix=refs(b,bb,q,len(bv))
  if name not in replaced:need(av==bv and old_ix==new_ix)
  else:need(av!=bv or old_ix!=new_ix)
  result[name]={"vertices_before":len(av),"vertices_after":len(bv),"triangles_before":len(old_ix)//3,"triangles_after":len(new_ix)//3,"positions_indices_pose_exact":name not in replaced,"material_changed":oldmat!=newmat,"geometry_replaced":name in replaced}
 return {"old_glb_sha":sha(old_raw),"new_glb_sha":sha(new_raw),"old_bin_exact_prefix":bb[:len(ab)]==ab,"old_parts":result,"old_contacts_preserved":len(old_form["contacts"])}

class AssemblyEdit072:
 """Adapter owns a current verified AssemblyReview and independent pending candidate.
    Only explicit keep swaps current; failed/canceled/stale edit never revokes valid prior source.
    UI/host must route export exclusively through this adapter if ever integrated.
 """
 def __init__(self,current):
  need(type(current) is AssemblyReview and current.enabled and current._assembly_current is not None)
  self.current=current;self.pending=None;self._exporting=False
 @staticmethod
 def stamp(review):
  s=review._assembly_current;need(s is not None and review.review is not None and review.artifact is not None and review.sha==sha(review.artifact))
  f=exact(s["form"],60000);receipts=s["receipts"];need(type(receipts)==dict and set(receipts)=={p["name"] for p in f["assembly"]})
  need(all(type(v)==tuple and len(v)==2 and type(v[0])==str and type(v[1])==bytes for v in receipts.values()))
  hashes={n:(k,sha(b)) for n,(k,b) in receipts.items()}
  return (review.epoch,review.scope,review.review,review.sha,c.digest(f),c.digest(hashes))
 def owns(self,p,scope):
  try:
   base=p["base"]
   return self.pending is p and self.current is base and base.current(scope) and self.stamp(base)==p["stamp"] and self.pending is p and self.current is base
  except Exception:return False
 def propose(self,token,scope,request,*,explicit=False):
  base=self.current;prior=self.pending
  need(not self._exporting and explicit is True and base.same(token,base.review) and base.current(scope))
  stamp=self.stamp(base);source=base._assembly_current;old_form=exact(source["form"],60000);old_raw=bytes(base.artifact);receipts=dict(source["receipts"])
  old_plan,_,_=compile_assembly(old_form)
  reconstructed,_=export(old_plan,{n:b for n,(k,b) in receipts.items()});need(reconstructed==old_raw)
  need(all(k==c.digest(next(p for p in old_plan["parts"] if p["id"]==n)["approved"]["geometry"]) for n,(k,b) in receipts.items()))
  form,plan,checks,summary,changed,added,replaced=revise_form(old_form,request)
  child=AssemblyReview(base.runtime,enabled=True,clock=base.clock)
  draft,_=child._offer(form,scope,True,receipts)
  need(self.current is base and self.pending is prior and base.current(scope) and self.stamp(base)==stamp and self.current is base and self.pending is prior and not self._exporting)
  if prior is not None:prior["child"].cancel()
  self.pending={"base":base,"stamp":stamp,"old_raw":old_raw,"old_form":old_form,"old_receipts":receipts,"form":form,"changed":changed,"added":added,"replaced":replaced,"child":child,"draft":draft,"verified":None}
  return draft,{"summary":summary,"material_names":changed,"new_parts":added,"replaced_parts":replaced,"old_sha":stamp[3],"requires_explicit_select_and_keep":True}
 def select(self,draft,scope,*,explicit=False,confirmed_idle=lambda:False,cancelled=lambda:False):
  p=self.pending;need(p is not None and p["verified"] is None and p["child"].same(draft,p["draft"]))
  child=p["child"]
  def active():return self.owns(p,scope) and not cancelled() and self.owns(p,scope)
  try:
   need(explicit is True and active())
   token,new_sha,preview,proof=child.select(draft,scope,explicit=True,confirmed_idle=lambda:confirmed_idle() is True and active(),cancelled=lambda:not active())
   need(active() and child.sha==new_sha and child.artifact is not None and child.current(scope))
   retained=verify_retained(p["old_raw"],child.artifact,p["old_form"],p["form"],p["changed"],p["added"],p["replaced"])
   new_receipts=child._assembly_current["receipts"];unchanged=set(p["old_receipts"])-set(p["changed"])-set(p["replaced"])
   need(all(new_receipts[n]==p["old_receipts"][n] for n in unchanged))
   need(proof["computed_parts"]==[x["name"] for x in p["old_form"]["assembly"] if x["name"] in p["changed"]+p["replaced"]]+p["added"])
   need(active());p["verified"]=token;p["proof"]=dict(proof,**retained,unchanged_receipts=sorted(unchanged),requires_explicit_keep=True)
   return token,new_sha,preview,p["proof"]
  except Exception:
   # Only this candidate is discarded; prior current and any newer pending review are untouched.
   child.cancel()
   if self.pending is p:self.pending=None
   raise Hold("Nie potwierdziłem zmian. Poprzedni model bez zmian.")
 def keep(self,token,scope,*,explicit=False):
  p=self.pending;need(p is not None and p["child"].same(token,p["verified"]))
  need(explicit is True and self.owns(p,scope));child=p["child"];need(child.current(scope) and child.same(token,child.review) and child.sha==sha(child.artifact))
  need(self.owns(p,scope) and child.same(token,child.review) and child.sha==sha(child.artifact))
  # Both exact owners checked; old one-use authorization retired, not user file deletion.
  p["base"].cancel_owned(p["stamp"][0]);self.current=child;self.pending=None
  return token,child.sha
 def discard(self,token,scope,*,explicit=False):
  p=self.pending;need(p is not None and (p["child"].same(token,p["draft"]) or p["child"].same(token,p["verified"])))
  need(explicit is True and self.owns(p,scope));p["child"].cancel();self.pending=None
 def begin_export(self,token,expected,scope,*,explicit=False):
  need(self.pending is None and not self._exporting);base=self.current;self._exporting=True
  try:
   ticket=base.begin_export(token,expected,scope,explicit);need(self.current is base and self.pending is None);return ticket
  finally:self._exporting=False
 def consume_export(self,ticket,scope,*,explicit=False):
  need(self.pending is None and not self._exporting);base=self.current;self._exporting=True
  try:
   raw=base.consume_export(ticket,scope,explicit);need(self.current is base and self.pending is None);return raw
  finally:self._exporting=False
