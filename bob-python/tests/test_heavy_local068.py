"""Actual local worker paths with a real synthetic owned process; no model weights."""
import os,shutil,subprocess,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from managed_engine import ManagedEngine
import heavy_local068 as heavy,material_jobs,material_photo
class Heavy(unittest.TestCase):
 def fixture(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);root=Path(td.name);env=patch.dict(os.environ,{'HOME':td.name,'USERPROFILE':td.name});env.start();self.addCleanup(env.stop)
  exe=root/'engine';exe.write_bytes(b'fixture');model=root/'bielik-15b-chat.gguf';model.write_bytes(b'tiny')
  children=[];requests=[]
  def spawn(cmd,**kwargs):
   self.assertTrue(all(p.poll() is not None for p in children));p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(120)'],**kwargs);children.append(p);return p
  class Client:
   def write_text(self,messages,**kwargs):requests.append(messages);return 'QA rozmowa gotowa.'
  manager=ManagedEngine(exe,model,ram=lambda:5*1024**3,spawn=spawn,health=lambda p,k:True,client=lambda p:Client(),logdir=root);self.addCleanup(manager.stop)
  state=State(Workspace(root),Memory(str(root/'memory.sqlite')),manager);self.addCleanup(state.m.db.close);return root,state,manager,children,requests
 def test_actual_small_keeps_large_stops_then_same_profile_and_history(self):
  root,state,m,children,requests=self.fixture();original=state.chat.send('Napisz opis: pierwsza testowa scena.');self.assertIn('QA rozmowa',original['answer']);first=m.proc;observed=[];real=material_jobs.generate
  def measured(recipe,out):
   observed.append((recipe['resolution'],m.proc is None,first.poll() is not None));return real(recipe,out)
  with patch.object(material_jobs,'generate',side_effect=measured):
   small=state.chat.send('Zrób materiał PBR drewna 256');self.assertIn('256×256',small['answer']);self.assertIs(m.proc,first);self.assertIsNone(first.poll())
   invalid=state.chat.send('Zrób materiał PBR drewna 2048');self.assertIs(m.proc,first)
   start=time.monotonic();big=state.chat.send('Zrób materiał PBR drewna 1024');elapsed=time.monotonic()-start;self.assertIn('1024×1024',big['answer']);self.assertIsNone(m.proc);self.assertIsNotNone(first.poll());self.assertEqual(observed,[(256,False,False),(1024,True,True)])
  self.assertEqual(len(children),1);self.assertEqual(m.preferred.name,'bielik-15b-chat.gguf')
  self.assertIn('QA rozmowa',state.chat.send('Napisz opis: druga testowa scena.')['answer']);self.assertEqual(len(children),2);self.assertIsNotNone(first.poll());self.assertEqual(m.active,m.preferred)
  prior='\n'.join(x['content'] for x in state.chat.history());self.assertIn('pierwsza testowa scena',prior);self.assertIn('1024×1024',prior)
  print(f'Actual 1024 PBR generated in {elapsed:.3f}s with owned child reaped before maps; small 256 kept warm; original profile and history restored')
 def test_actual_large_png_decode_boundary_and_temporary_guard(self):
  root,state,m,children,_=self.fixture();m.ensure();first=m.proc
  # Deliberately separate current temporary profile; never terminate it.
  original=m.active;m.active=root/'temporary.gguf'
  with self.assertRaises(ValueError):heavy.release_owned(m)
  self.assertIsNone(first.poll());m.active=original
  p=root/'large.png';p.write_bytes(material_jobs.png_bytes(1024,1024,bytes([40,90,120])*1024*1024,3))
  source=p.read_bytes();real=material_photo.decode_png_bytes
  report=state.materials.from_photo(str(p),256,.8,1.5);self.assertEqual(report['source_dimensions'],[1024,1024]);self.assertEqual(p.read_bytes(),source);self.assertIsNone(m.proc);self.assertIsNotNone(first.poll())
  self.assertEqual(len(children),1);self.assertTrue(heavy.large_import(256,1024,1024));self.assertFalse(heavy.large_import(256,512,512));self.assertFalse(heavy.release_owned(object()))
 @unittest.skipUnless(shutil.which('blender'),'actual local Blender not installed on this runner')
 def test_actual_approved_scene_blender_launch_after_model_exit(self):
  from scene_render_fixture066 import FILES,Q
  import scene_render066
  root,state,m,children,_=self.fixture();m.ensure();owner=m.proc
  (root/'prop.glb').write_bytes(FILES['prop.glb']);pending=state.chat.send(Q);anchor=state.chat.last_anchor();self.assertEqual(anchor['kind'],'local_scene_render066')
  # Preparation and invalid approval never release the warm model.
  self.assertIs(m.proc,owner)
  with self.assertRaises(ValueError):state.action('chat_scene_render066',{'job_id':anchor['job_id'],'engine':shutil.which('blender'),'confirmation':False})
  self.assertIs(m.proc,owner)
  actual_run=subprocess.run;launched=[]
  def gate(*args,**kwargs):
   self.assertIsNone(m.proc);self.assertIsNotNone(owner.poll());launched.append(args[0]);return actual_run(*args,**kwargs)
  with patch.object(scene_render066.subprocess,'run',side_effect=gate):
   result=state.action('chat_scene_render066',{'job_id':anchor['job_id'],'engine':shutil.which('blender'),'confirmation':True})
  self.assertIn('Blender wyrenderował',result['answer']);self.assertEqual(len(launched),1);self.assertEqual((root/'prop.glb').read_bytes(),FILES['prop.glb']);self.assertIsNone(m.proc);print('Actual approved Blender Cycles scene launched only after owned text child exit; source preserved and actual render verified')
 def test_failed_release_prevents_heavy_compute(self):
  root,state,m,children,_=self.fixture();m.ensure();p=m.proc;job=state.materials.prepare(material_jobs.preset('brick',1024,42))
  with patch.object(m,'stop',side_effect=OSError('synthetic stop failure')),patch.object(material_jobs,'generate',side_effect=AssertionError('heavy dispatch without release')):
   with self.assertRaises(OSError):state.materials.render(job['job_id'])
  self.assertIsNone(p.poll());self.assertFalse((Path(job['directory'])/'output').exists())
if __name__=='__main__':unittest.main()
