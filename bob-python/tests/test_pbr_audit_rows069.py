import os,tempfile,time,tracemalloc,unittest
from pathlib import Path
from agent import Workspace
import pbr_project_audit062 as fresh,pbr_audit_reference069 as legacy
import png_alpha056 as png,png_audit_reference069 as old_png
from pbr_audit_rows_fixture069 import files
from png_stream_fixture069 import cases
class Audit(unittest.TestCase):
 def test_actual_four_maps_and_alpha_exact_peak(self):
  fs=files()
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td)
   for name,raw in fs.items():
    p=w.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
   results=[];peaks=[];times=[]
   for fn in (legacy.run,fresh.run):
    tracemalloc.start();t=time.perf_counter()
    try:results.append(fn(w,"material"));peaks.append(tracemalloc.get_traced_memory()[1]);times.append(time.perf_counter()-t)
    finally:tracemalloc.stop()
   self.assertEqual(*results);self.assertGreater(peaks[0],peaks[1]+4*1024*1024)
   self.assertIn("Wszystkie mapy mają te same wymiary.",results[0])
   self.assertEqual(legacy.run(w,"small"),fresh.run(w,"small"))
   for fn in (legacy.run,fresh.run):
    with self.assertRaises((ValueError,OSError)):fn(w,"broken")
   # Read-only alpha report uses the same validated row decoder; exact report
   # including all partial/empty pixels and bounding coordinates.
   alpha=fs["material/basecolor.png"]
   self.assertEqual(old_png.report(alpha),png.report(alpha))
   self.assertEqual(fs,{n:(w.root/n).read_bytes() for n in fs})
   print("PBR audit actual 4 PNGs bytes",sum(len(v) for n,v in fs.items() if n.startswith("material/")),"old/new traced peak",peaks,"elapsed",times,"exact report + alpha",flush=True)
 def test_all_default_decode_and_scan_parity(self):
  good,bad=cases()
  for name,(raw,expected) in good.items():
   with self.subTest(name=name):
    self.assertEqual(png.decode(raw),expected);self.assertEqual(old_png.decode(raw),expected)
    rows=[]
    meta=png.scan(raw,lambda y,w,h,ch,line:rows.append(bytes(line)))
    self.assertEqual(meta,expected[:3]+(None,)+expected[4:])
    self.assertEqual(b"".join(rows),expected[3])
    self.assertEqual(old_png.report(raw),png.report(raw))
  for name,raw in bad.items():
   for fn in (old_png.decode,png.decode,png.scan,png.report):
    with self.subTest(name=name,fn=fn),self.assertRaises((ValueError,TypeError)):fn(raw)
