"""Private localhost host-only visual form actions. Runtime installation is private packaging seam."""
import base64,hashlib,hmac
import goal_contract068 as c
from geometry_desktop_review070 import Review,LocalRuntime,need
ACTIONS=("pilot070_geometry_status","pilot070_geometry_enable","pilot070_geometry_disable","pilot070_geometry_prepare","pilot070_geometry_select","pilot070_geometry_discard","pilot070_geometry_export")
def scope(state):
 rows=state.chat.db.execute("SELECT id,role,content,context_reset FROM chat_messages ORDER BY id").fetchall()
 # HTTP browser epoch advances on ambiguous frame offer before any accepted history.
 # Bind complete accepted history; explicit chat clear separately retires geometry.
 return hashlib.sha256(c.canonical([state.chat.project_key(),[[r[0],r[1],hashlib.sha256(r[2].encode()).hexdigest(),r[3]] for r in rows]]).encode()).hexdigest()
def install_runtime(state,node_path,node_sha,script_path):
 # Only trusted local launcher may call; no HTTP fields point at executables.
 state._geometry070_runtime=LocalRuntime(node_path,node_sha,script_path)
def install_verified_windows_runtime(state,protected_runtime_dir,protected_geometry_script):
 # Local launcher integration once exact licensed files are provisioned.
 # Do not expose this entrypoint through State.action/HTTP.
 from node_windows_pin070 import verified_windows_runtime
 node,digest=verified_windows_runtime(protected_runtime_dir)
 install_runtime(state,node,digest,protected_geometry_script)
def idle(state):
 # Host test seam for synthetic no-model fixture only. Never set by API data.
 fixture=getattr(state,"_geometry070_fixture_idle",None)
 if fixture is not None:return fixture() is True
 from managed_engine import ManagedEngine
 from heavy_local068 import release_owned
 model=state.agent.model
 if not isinstance(model,ManagedEngine):return False
 release_owned(model)
 return model.proc is None and model.active is None and type(free:=model.ram()) is int and free>=768*1024*1024
def cancel(state):
 p=getattr(state,"_geometry070_review",None)
 if p is not None:p.cancel()
def action(state,name,data):
 rt=getattr(state,"_geometry070_runtime",None);p=getattr(state,"_geometry070_review",None)
 if name=="pilot070_geometry_status":
  need(data=={});return {"available":rt is not None,"enabled":p is not None}
 if name=="pilot070_geometry_enable":
  need(data=={"confirmation":True} and rt is not None and p is None);state._geometry070_review=Review(rt,enabled=True);return {"enabled":True}
 if name=="pilot070_geometry_disable":
  need(data=={"confirmation":True});cancel(state);state._geometry070_review=None;return {"enabled":False}
 need(p is not None and rt is not None)
 s=scope(state)
 if name=="pilot070_geometry_prepare":
  need(set(data)=={"form"});t,summary=p.offer(data["form"],s,True);return {"token":t,"summary":summary,"saved":False}
 if name=="pilot070_geometry_select":
  need(set(data)=={"token","confirmation"} and data["confirmation"] is True)
  t,h,png,proof=p.select(data["token"],s,explicit=True,confirmed_idle=lambda:idle(state))
  return {"token":t,"sha":h,"preview64":base64.b64encode(png).decode(),"summary":f"Rzeczywista siatka: {proof['triangles']} trójkątów, objętość {proof['volume']:.6g} m³. Podgląd geometrii, nie zdjęcie. Projekt bez zmian.","saved":False}
 if name=="pilot070_geometry_discard":
  need(set(data)=={"token","confirmation"});p.discard(data["token"],s,data["confirmation"]);return {"saved":False}
 if name=="pilot070_geometry_export":
  need(set(data)=={"token","sha","confirmation"} and data["confirmation"] is True)
  ticket=p.begin_export(data["token"],data["sha"],s,True);raw=p.consume_export(ticket,scope(state),True)
  return {"glb64":base64.b64encode(raw).decode(),"sha":hashlib.sha256(raw).hexdigest(),"filename":"Bob-model-3D.glb","project_written":False}
 raise ValueError("Nieznane działanie.")
