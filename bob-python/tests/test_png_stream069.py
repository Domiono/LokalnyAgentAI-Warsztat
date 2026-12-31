import hashlib,json,os,random,subprocess,sys,tempfile,time,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from png_alpha056 import decode
from png_stream_reference069 import decode as old
from png_stream_fixture069 import cases
from material_jobs import png_bytes
def rss():
 if sys.platform.startswith("linux"):
  # Linux getrusage.ru_maxrss can retain the parent's pre-exec high
  # watermark. VmHWM tracks this child executable's actual mm peak RSS.
  for row in Path("/proc/self/status").read_text().splitlines():
   if row.startswith("VmHWM:"):
    _,value,unit=row.split()
    if unit!="kB" or int(value)<=0:raise RuntimeError("Invalid Linux VmHWM")
    return int(value)*1024
  raise RuntimeError("Linux VmHWM unavailable")
 if os.name!="nt":
  import resource
  return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024
 import ctypes
 from ctypes import wintypes
 class PMC(ctypes.Structure):
  _fields_=[("cb",wintypes.DWORD),("faults",wintypes.DWORD)]+[(s,ctypes.c_size_t) for s in ("peak","working","quota_peak_paged","quota_paged","quota_peak_nonpaged","quota_nonpaged","pagefile","peak_pagefile")]
 p=PMC();p.cb=ctypes.sizeof(p);ctypes.windll.kernel32.GetCurrentProcess.restype=wintypes.HANDLE
 fn=ctypes.windll.psapi.GetProcessMemoryInfo;fn.argtypes=[wintypes.HANDLE,ctypes.POINTER(PMC),wintypes.DWORD];fn.restype=wintypes.BOOL
 assert fn(ctypes.windll.kernel32.GetCurrentProcess(),ctypes.byref(p),p.cb)
 return p.peak
class TestPngStream069(unittest.TestCase):
 def test_all_filters_channels_boundaries(self):
  good,bad=cases()
  for name,(raw,expected) in good.items():
   with self.subTest(name=name):self.assertEqual(decode(raw),expected);self.assertEqual(old(raw),expected)
  for name,raw in bad.items():
   for fn in (old,decode):
    with self.subTest(name=name,fn=fn),self.assertRaises((ValueError,TypeError)):fn(raw)
 def test_actual_child_peak(self):
  # 1024² real opaque RGB source, maximum supported pixel area.
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/"large.png";p.write_bytes(png_bytes(1024,1024,random.Random(69).randbytes(1024*1024*3),3))
   results={}
   for which in ("old","new"):
    cmd=[sys.executable,str(Path(__file__).resolve()),"probe",which,str(p)]
    results[which]=json.loads(subprocess.check_output(cmd,timeout=120))
   print("PNG stream069",json.dumps(results),flush=True)
   self.assertEqual(results["old"]["evidence"],results["new"]["evidence"])
   self.assertGreater(results["old"]["rss"]-results["new"]["rss"],3*1024*1024)
if __name__=="__main__":
 if len(sys.argv)>1 and sys.argv[1]=="probe":
  raw=Path(sys.argv[3]).read_bytes();started=time.monotonic();w,h,c,pix,box,counts=(old if sys.argv[2]=="old" else decode)(raw)
  print(json.dumps(dict(evidence=[w,h,c,hashlib.sha256(pix).hexdigest(),box,counts,hashlib.sha256(raw).hexdigest()],rss=rss(),seconds=time.monotonic()-started)))
 else:unittest.main()
