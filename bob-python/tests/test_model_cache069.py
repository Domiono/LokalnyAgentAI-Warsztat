"""Real managed child + loopback readiness. Actual native model memory is separate host proof."""
import os,sys,time,tempfile,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
from managed_engine import ManagedEngine
from test_startup_deadline067 import CHILD
class Cache(unittest.TestCase):
 def test_owned_launch_limits_only_optional_archive(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ):
   root=Path(td);exe=root/"test-cpu";model=root/"bielik-15b-chat.gguf"
   exe.write_bytes(b"fixture");model.write_bytes(b"synthetic model")
   processes=[];commands=[];free=[512*1024**2]
   def spawn(cmd,**kw):
    self.assertTrue(all(p.poll() is not None for p in processes))
    safe={flag:cmd[cmd.index(flag)+1] for flag in ("--cache-ram","--parallel","-c","-t")}
    self.assertEqual(safe,{"--cache-ram":"0","--parallel":"1","-c":"4096","-t":"4"})
    self.assertEqual(cmd.count("--cache-ram"),1)
    self.assertNotIn("--no-cache-prompt",cmd);self.assertNotIn("--cache-reuse",cmd)
    self.assertNotIn("--cache-type-k",cmd);self.assertNotIn("--cache-type-v",cmd)
    marker=root/("ready-"+str(len(processes)))
    p=subprocess.Popen([sys.executable,"-c",CHILD,cmd[cmd.index("--port")+1],"ready",str(marker)],**kw)
    processes.append(p);commands.append(safe)
    until=time.monotonic()+5
    while not marker.is_file() and time.monotonic()<until:time.sleep(.02)
    self.assertTrue(marker.is_file());return p
   m=ManagedEngine(exe,model,ram=lambda:free[0],spawn=spawn,client=lambda p:object(),logdir=root,bounded_prompt_archive=True)
   try:
    with self.assertRaisesRegex(ValueError,"RAM-u"):m.ensure()
    self.assertEqual(commands,[])
    free[0]=5*1024**3;m.ensure();self.assertTrue(m.is_ready());self.assertEqual(len(commands),1)
    m.ensure();self.assertEqual(len(commands),1);self.assertTrue(m.preferred.samefile(model))
    m.ensure(force_restart=True);self.assertEqual(len(commands),2)
    self.assertEqual(model.read_bytes(),b"synthetic model")
    self.assertEqual((root/"ready-0.request").read_text(),"health")
    self.assertEqual((root/"ready-1.request").read_text(),"health")
    print("Actual spawned children; low-RAM guard no spawn, one active slot, optional cache=0, same context/batch/precision, exact profile")
   finally:m.stop()
   self.assertTrue(all(p.poll() is not None for p in processes))
 def test_known_direct_launch_and_custom_unchanged(self):
  import launch
  real_spawn=subprocess.Popen
  for name,bundled,expected in (("qwen-coder-3b.gguf",True,True),("my-model.gguf",True,False),("qwen-coder-3b.gguf",False,False)):
   with self.subTest(name=name,bundled=bundled),tempfile.TemporaryDirectory() as td,patch.dict(os.environ):
    root=Path(td);exe=root/"llama"/"llama-server.exe" if bundled else root/"external-engine.exe";exe.parent.mkdir(exist_ok=True);model=root/name;project=root/"project";project.mkdir()
    exe.write_bytes(b"fixture");model.write_bytes(b"synthetic model");procs=[];marker=root/"ready"
    def spawn(cmd,**kw):
     self.assertEqual("--cache-ram" in cmd,expected)
     if expected:self.assertEqual(cmd[cmd.index("--cache-ram")+1],"0")
     self.assertEqual(cmd[cmd.index("--parallel")+1],"1")
     self.assertNotIn("--no-cache-prompt",cmd);self.assertNotIn("--cache-type-k",cmd)
     p=real_spawn([sys.executable,"-c",CHILD,cmd[cmd.index("--port")+1],"ready",str(marker)],**kw);procs.append(p)
     end=time.monotonic()+5
     while not marker.is_file() and time.monotonic()<end:time.sleep(.02)
     self.assertTrue(marker.is_file());return p
    def gui_call(args,env):
     self.assertEqual(Path(args[1]).name,"gui.py")
     self.assertTrue(marker.is_file());self.assertEqual((root/"ready.request").read_text(),"health")
     return 17
    cwd=Path.cwd()
    try:
     os.chdir(root)
     with patch.object(launch,"__file__",str(root/"launch.py")),patch.object(sys,"argv",["launch.py","--gui","--engine",str(exe),"--model",str(model),"--project",str(project)]),patch.object(launch.subprocess,"Popen",side_effect=spawn),patch.object(launch.subprocess,"call",side_effect=gui_call):
      self.assertEqual(launch.main(),17)
    finally:os.chdir(cwd)
    self.assertEqual(len(procs),1);self.assertIsNotNone(procs[0].poll())
 def test_managed_entrypoint_policy(self):
  import launch,managed_engine,gui
  for bundled in (True,False):
   with self.subTest(bundled=bundled),tempfile.TemporaryDirectory() as td,patch.dict(os.environ):
    root=Path(td);exe=root/"llama"/"llama-server.exe" if bundled else root/"external-engine.exe";exe.parent.mkdir(exist_ok=True)
    model=root/"bielik-15b-chat.gguf";project=root/"project";project.mkdir();exe.write_bytes(b"fixture");model.write_bytes(b"synthetic model")
    seen=[]
    class Manager(ManagedEngine):
     def __init__(self,e,m,threads,**kw):
      seen.append(kw);super().__init__(e,m,threads,ram=lambda:512*1024**2,**kw)
    def serve(state):
     try:
      self.assertEqual(state.agent.model.bounded_prompt_archive,bundled);self.assertIsNone(state.agent.model.proc)
      self.assertIn("20 MPa",state.chat.send("Przelicz 200 bar na MPa")["answer"]);return 42
     finally:state.m.db.close()
    with patch.object(launch,"__file__",str(root/"launch.py")),patch.object(sys,"argv",["launch.py","--gui","--engine",str(exe),"--model",str(model),"--project",str(project)]),patch.object(Path,"home",return_value=root),patch.object(managed_engine,"ManagedEngine",Manager),patch.object(gui,"serve",side_effect=serve):
     self.assertEqual(launch.main(),42)
    self.assertEqual(seen,[{"bounded_prompt_archive":bundled}])
