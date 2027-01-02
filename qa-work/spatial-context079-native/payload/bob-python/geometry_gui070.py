"""Private localhost host-only visual form actions. Runtime installation is private packaging seam."""
import base64,hashlib,hmac,os,subprocess
from pathlib import Path
import goal_contract068 as c
from geometry_desktop_review070 import LocalRuntime,need
from spatial_review075 import WorkshopSpatialReview075 as Review
ACTIONS=("pilot070_geometry_status","pilot070_geometry_enable","pilot070_geometry_disable","pilot070_geometry_prepare","pilot070_geometry_select","pilot070_geometry_discard","pilot070_geometry_export","pilot070_geometry_revise","pilot070_geometry_spatial_context","pilot070_geometry_spatial_prepare")
def scope(state):
 rows=state.chat.db.execute("SELECT id,role,content,context_reset FROM chat_messages ORDER BY id").fetchall()
 # HTTP browser epoch advances on ambiguous frame offer before any accepted history.
 # Bind complete accepted history; explicit chat clear separately retires geometry.
 return hashlib.sha256(c.canonical([state.chat.project_key(),[[r[0],r[1],hashlib.sha256(r[2].encode()).hexdigest(),r[3]] for r in rows]]).encode()).hexdigest()
def install_runtime(state,node_path,node_sha,script_path):
 # Only trusted local launcher may call; no HTTP fields point at executables.
 state._geometry070_runtime=LocalRuntime(node_path,node_sha,script_path)
def install_verified_windows_runtime(state,protected_runtime_dir,protected_geometry_script,*,packaged_root=None):
 # Local launcher integration once exact licensed files are provisioned.
 # Do not expose this entrypoint through State.action/HTTP.
 from node_windows_pin070 import verified_windows_runtime
 from geometry_package070 import verify_geometry_package,safe
 if packaged_root is not None:
  root,_=safe(packaged_root,True);geo,_=safe(root/"geometry",True)
  need(Path(protected_runtime_dir)==geo/"node-runtime" and Path(protected_geometry_script)==geo/"geometry.mjs")
 verify_geometry_package(protected_geometry_script)
 node,digest=verified_windows_runtime(protected_runtime_dir)
 rt=LocalRuntime(Path(protected_runtime_dir)/"node.exe",digest,protected_geometry_script,windows_runtime=protected_runtime_dir,packaged_root=packaged_root)
 rt.verify();state._geometry070_runtime=rt
def configure_packaged_windows_geometry(state,*,photo_only=False):
 # Called only by real launch hosts. No disk scan, executable or model start;
 # verify on first explicit geometry panel status/enable.
 if os.name!="nt":return False
 state._geometry070_packaged_root=Path(__file__).absolute().parent
 state._geometry070_photo_only=photo_only is True
 return True
def packaged_runtime(state):
 root=getattr(state,"_geometry070_packaged_root",None)
 rt=getattr(state,"_geometry070_runtime",None)
 if root is None:return rt # direct isolated legacy QA host seam only
 try:
  from geometry_package070 import packaged_layout
  if rt is not None:
   need(rt.packaged_root==root);rt.verify();return rt
  runtime,script=packaged_layout(root)
  install_verified_windows_runtime(state,runtime,script,packaged_root=root)
  return state._geometry070_runtime
 except (OSError,ValueError,TypeError,subprocess.SubprocessError):
  # Missing/tampered package affects only its own feature, not chat or peers.
  cancel(state);state._geometry070_review=None;state._geometry070_runtime=None
  return None
def idle(state):
 # Host test seam for synthetic no-model fixture only. Never set by API data.
 fixture=getattr(state,"_geometry070_fixture_idle",None)
 if fixture is not None:return fixture() is True
 from managed_engine import ManagedEngine
 from heavy_local068 import release_owned
 model=state.agent.model
 if getattr(state,"_geometry070_packaged_root",None) is not None and getattr(state,"_geometry070_photo_only",False) is True and getattr(model,"text_available",True) is False:
  from model_profiles import available_windows_ram
  free=available_windows_ram();return type(free) is int and free>=768*1024*1024
 if not isinstance(model,ManagedEngine):return False
 release_owned(model)
 return model.proc is None and model.active is None and type(free:=model.ram()) is int and free>=768*1024*1024
def cancel(state):
 import saved_spatial_gui076 as saved
 saved.cancel(state)
 p=getattr(state,"_geometry070_review",None)
 if p is not None:p.cancel()
def spatial_context(state):
 from unfulfilled_goal073 import verified_context,NEEDS,rows
 history=rows(state.chat);bound=verified_context(history,state.chat.project_key());s=scope(state)
 if bound is None or bound['state']!=NEEDS:
  return {"scope":s,"goal":"Ręcznie zdefiniowany zestaw części","manual":True,"context":"Nie mam potwierdzonego celu z rozmowy. Zestaw niezależny, parametry dobierasz ręcznie."}
 # This view token is not execution authority. No change to persistent saved-store scope.
 p=getattr(state,"_geometry070_review",None);need(p is not None and p.enabled)
 token=hmac.new(p.key,c.canonical(["spatial-context079",s,state.chat.browser_epoch068,state.chat.pilot_owner_epoch070,history,bound]).encode(),hashlib.sha256).hexdigest()
 label="Cel z rozmowy: „"+bound['goal']+"”."
 if bound['confirmed']:label+=" Potwierdzone nawiązania: "+"; ".join("„"+x+"”" for x in bound['confirmed'])+"."
 label+=" Parametry dobierasz ręcznie; nie zostały automatycznie odczytane ani zastosowane."
 return {"scope":token,"goal":bound['goal'],"manual":True,"context":label}
def action(state,name,data):
 if name=="pilot070_geometry_status":need(data=={})
 if name=="pilot070_geometry_enable":need(data=={"confirmation":True})
 rt=packaged_runtime(state) if name in ("pilot070_geometry_status","pilot070_geometry_enable") else getattr(state,"_geometry070_runtime",None)
 p=getattr(state,"_geometry070_review",None)
 if name=="pilot070_geometry_status":
  need(data=={});return {"available":rt is not None,"enabled":p is not None}
 if name=="pilot070_geometry_enable":
  need(data=={"confirmation":True} and rt is not None and p is None);state._geometry070_review=Review(rt,enabled=True);return {"enabled":True}
 if name=="pilot070_geometry_disable":
  need(data=={"confirmation":True});cancel(state);import saved_spatial_gui076 as saved;saved.close(state);state._geometry070_review=None;return {"enabled":False}
 import saved_spatial_gui076 as saved
 if name in tuple("pilot070_geometry_saved_"+n for n in ("status","manage_open","disable","erase_offer","erase_confirm")):
  saved.retire_stale(state);return saved.action(state,name,data,rt,p)
 need(p is not None and rt is not None)
 saved.retire_stale(state)
 if name in saved.ACTIONS:return saved.action(state,name,data,rt,p)
 q=saved.get(state);need(q is None or q.pending is None and q.preview is None)
 s=scope(state)
 if name=="pilot070_geometry_spatial_context":
  need(data=={});return spatial_context(state)
 if name=="pilot070_geometry_spatial_prepare":
  need(set(data)=={"scope","spec","confirmation"} and data["confirmation"] is True)
  bound=spatial_context(state);need(data["scope"]==bound["scope"]);t,summary=p.offer_spatial(bound["goal"],s,data["spec"],explicit=True,current=lambda:scope(state)==s and spatial_context(state)==bound and getattr(state,"_geometry070_review",None) is p);return {"token":t,"summary":bound["context"]+"\n"+summary,"saved":False}
 if name=="pilot070_geometry_prepare":
  need(set(data)=={"form"});t,summary=p.offer(data["form"],s,True);return {"token":t,"summary":summary,"saved":False}
 if name=="pilot070_geometry_revise":
  need(set(data)=={"token","name","material","pivot_cm","confirmation"} and data["confirmation"] is True)
  t,summary=p.offer_revision(data["token"],s,data["name"],data["material"],data["pivot_cm"],True);return {"token":t,"summary":summary,"saved":False}
 if name=="pilot070_geometry_select":
  need(set(data)=={"token","confirmation"} and data["confirmation"] is True)
  t,h,png,proof=p.select(data["token"],s,explicit=True,confirmed_idle=lambda:idle(state))
  return {"token":t,"sha":h,"preview64":base64.b64encode(png).decode(),"assembly":proof.get("assembly",False),"assembly_parts":[{"name":x["name"],"material":x["form"]["material"],"pivot_cm":x["pivot_cm"]} for x in p._assembly_current["form"]["assembly"]] if proof.get("assembly") else [],"summary":f"Rzeczywista siatka: {proof['triangles']} trójkątów, objętość {proof['volume']:.6g} m³. Podgląd geometrii, nie zdjęcie. Projekt bez zmian.","saved":False}
 if name=="pilot070_geometry_discard":
  need(set(data)=={"token","confirmation"});p.discard(data["token"],s,data["confirmation"]);return {"saved":False}
 if name=="pilot070_geometry_export":
  need(set(data)=={"token","sha","confirmation"} and data["confirmation"] is True)
  ticket=p.begin_export(data["token"],data["sha"],s,True);raw=p.consume_export(ticket,scope(state),True)
  return {"glb64":base64.b64encode(raw).decode(),"sha":hashlib.sha256(raw).hexdigest(),"filename":"Bob-model-3D.glb","project_written":False}
 raise ValueError("Nieznane działanie.")
