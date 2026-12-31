import hashlib,os,random,struct,subprocess,sys,tempfile,time,unittest,zlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from material_jobs import png_bytes
from material_photo import decode_png_bytes
from photoimport_reference069 import old_decode

def chunk(t,data):return struct.pack(">I",len(data))+t+data+struct.pack(">I",zlib.crc32(t+data))
def fixture(rng,w,h,channels,filter_mode=0,split=0):
 ctype={1:0,2:4,3:2,4:6}[channels]
 # A real filtered scanline, all alpha opaque before encoding.
 pixels=bytearray(rng.randbytes(w*h*channels))
 if channels in (2,4):pixels[channels-1::channels]=b"\xff"*(w*h)
 values=bytearray()
 for y in range(h):
  row=pixels[y*w*channels:(y+1)*w*channels];values.append(filter_mode)
  if filter_mode==1:values.extend((x-(row[i-channels] if i>=channels else 0))%256 for i,x in enumerate(row))
  else:values.extend(row)
 compressed=zlib.compress(values,6);step=split or len(compressed)
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,ctype,0,0,0))+b"".join(chunk(b"IDAT",compressed[i:i+step]) for i in range(0,len(compressed),step))+chunk(b"IEND",b"")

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
 p=PMC();p.cb=ctypes.sizeof(p)
 ctypes.windll.kernel32.GetCurrentProcess.restype=wintypes.HANDLE
 fn=ctypes.windll.psapi.GetProcessMemoryInfo;fn.argtypes=[wintypes.HANDLE,ctypes.POINTER(PMC),wintypes.DWORD];fn.restype=wintypes.BOOL
 h=ctypes.windll.kernel32.GetCurrentProcess()
 assert fn(h,ctypes.byref(p),p.cb)
 return p.peak

class TestPhotoImport069(unittest.TestCase):
 def test_formats_split_crc_exact(self):
  for channels in (1,2,3,4):
   for f in (0,1):
    for split in (0,17,65536):
     raw=fixture(random.Random(69),64,64,channels,f,split)
     self.assertEqual(old_decode(raw),decode_png_bytes(raw))
     self.assertEqual(decode_png_bytes(raw+b"trailing")[-1],hashlib.sha256(raw+b"trailing").hexdigest())
  raw=fixture(random.Random(69),64,64,3,0,17)
  damaged=bytearray(raw);damaged[50]^=1
  for bad in (bytes(damaged),raw[:-4],raw[:33]+chunk(b"IDAT",zlib.compress(b"\x00"*100000))+chunk(b"IEND",b""),
              raw[:33]+chunk(b"IDAT",zlib.compress(b"\x00"*10))+chunk(b"IEND",b"")):
   for decoder in (old_decode,decode_png_bytes):
    with self.assertRaises(ValueError):decoder(bad)
 def test_full_maps_equal_previous(self):
  from unittest.mock import patch
  import material_photo
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);p=d/"in.png";raw=fixture(random.Random(69),128,128,3,1,17);p.write_bytes(raw)
   with patch.object(material_photo,"decode_png_bytes",old_decode):
    material_photo.generate_from_image(p,d/"old",256,.8,1.5)
   material_photo.generate_from_image(p,d/"new",256,.8,1.5)
   self.assertEqual(p.read_bytes(),raw)
   for name in ("basecolor.png","normal.png","roughness.png","height.png","report.json"):
    self.assertEqual((d/"old"/name).read_bytes(),(d/"new"/name).read_bytes())
 def test_actual_child_peak(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"large.png";p.write_bytes(png_bytes(2048,2048,random.Random(69).randbytes(2048*2048*3),3))
   results={}
   for which in ("old","new"):
    cmd=[sys.executable,str(Path(__file__).resolve()),"probe",which,str(p)]
    results[which]=json.loads(subprocess.check_output(cmd,timeout=120))
   print("PHOTOIMPORT069",json.dumps(results),flush=True)
   self.assertEqual(results["old"]["sha"],results["new"]["sha"])
   self.assertEqual(results["old"]["rgb"],results["new"]["rgb"])
   self.assertGreater(results["old"]["rss"]-results["new"]["rss"],8*1024*1024)
if __name__=="__main__":
 if len(sys.argv)>1 and sys.argv[1]=="probe":
  raw=Path(sys.argv[3]).read_bytes();started=time.monotonic()
  w,h,pix,sha=(old_decode if sys.argv[2]=="old" else decode_png_bytes)(raw)
  print(json.dumps(dict(sha=sha,rgb=hashlib.sha256(pix).hexdigest(),rss=rss(),seconds=time.monotonic()-started)))
 else:unittest.main()
