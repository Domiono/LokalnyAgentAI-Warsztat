import tempfile,time,statistics,unittest
from unittest.mock import patch
from agent import Workspace
from program_adapters import resource_status
from godot_refs_fixture069 import files
import godot_missing055 as fresh,godot_refs_reference069 as legacy
class Refs(unittest.TestCase):
 def test_actual_repeated_lookup_and_exact_report(self):
  fs=files()
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td)
   for n,b in fs.items():
    p=w.root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
   counts=[];results=[];times=[]
   for mod in (legacy,fresh):
    samples=[];calls=[]
    for _ in range(3):
     with patch.object(mod,"resource_status",wraps=resource_status) as actual:
      t=time.perf_counter();result=mod.run(w);samples.append(time.perf_counter()-t);calls.append(actual.call_count)
     results.append(result)
    counts.append(calls);times.append(statistics.median(samples))
   self.assertTrue(all(x==results[0] for x in results));self.assertEqual(counts,[[1920]*3,[8]*3])
   self.assertIn('Godot: 960 (z UID: 240)',results[0]);self.assertIn('sprawdzone odwołania: 2880; niepotwierdzone: 960',results[0]);self.assertNotIn('decoy.png',results[0]);self.assertNotIn('token_fixture.png',results[0])
   self.assertEqual(fs,{n:(w.root/n).read_bytes() for n in fs})
   print('actual local Godot repeated references 30 scenes',sum(len(b) for b in fs.values()),'bytes; lookup counts',counts,'median seconds',times,'exact full report')
 def test_actual_change_during_final_recheck_and_fresh_next_run(self):
  fs=files()
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td)
   for n,b in fs.items():
    p=w.root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
   target=w.root/'assets/maps/missing.png';hits=[]
   def changed(root,ref):
    if ref=='res://assets/maps/missing.png':
     hits.append(ref)
     if len(hits)==2:target.write_bytes(b'added during final pass')
    return resource_status(root,ref)
   with patch.object(fresh,"resource_status",side_effect=changed):self.assertEqual(fresh.run(w),fresh.STALE)
   self.assertEqual(len(hits),2);self.assertEqual(target.read_bytes(),b'added during final pass')
   self.assertEqual(fresh.run(w),legacy.run(w));self.assertIn('Godot: 480 (z UID: 0)',fresh.run(w))
   self.assertEqual(fs,{n:(w.root/n).read_bytes() for n in fs})
 def test_unique_path_is_also_freshly_rechecked(self):
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td);(w.root/'project.godot').write_bytes(b'config_version=5\n')
   (w.root/'only.tscn').write_bytes(b'[gd_scene]\n[ext_resource path="res://asset.png"]\n[node name="Test" type="Node"]\n')
   target=w.root/'asset.png';target.write_bytes(b'actual file')
   calls=[]
   def removed(root,ref):
    calls.append(ref)
    if len(calls)==2:target.unlink()
    return resource_status(root,ref)
   with patch.object(fresh,"resource_status",side_effect=removed):self.assertEqual(fresh.run(w),fresh.STALE)
   self.assertEqual(calls,['res://asset.png']*2);self.assertFalse(target.exists())
   self.assertEqual(fresh.run(w),legacy.run(w))
