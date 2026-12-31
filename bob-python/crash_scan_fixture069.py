"""Synthetic software diagnostics, no private or real incident data."""
from pathlib import Path
import sys,hashlib
def build(new):
 rows=[]
 markers=("OutOfMemoryError","SIGSEGV","VK_ERROR_DEVICE_LOST","Parse Error","Failed loading resource","ANR in qa.app")
 for i in range(90000):
  if i%997==0:
   message=markers[(i//997+(1 if new else 0))%len(markers)]
  elif i%811==0:message="SIGSEGV SIGSEGV"
  elif i%719==0:message="fake_SIGSEGV_suffix" # boundary must not match
  else:message="trace %05d ready"%i
  # CRLF in a few lines, final newline omitted on second.
  rows.append(message+("\r\n" if i%17==0 else "\n"))
 raw="".join(rows)
 if new:raw=raw.rstrip("\r\n")
 else:raw="\ufeff"+raw
 body=raw.encode("utf-8")
 assert len(body)<2*1024*1024
 return body
def cases():
 mixed="\ufeffSIGSEGV\r\n\rGL_OUT_OF_MEMORY\nSIGSEGV_suffix\vParse Error\fVK_ERROR_DEVICE_LOST\x85ANR in qa.app\u2028SIGSEGV\u2029éSIGSEGV\n"
 return {"old.log":build(False),"new.log":build(True),"mixed.log":mixed.encode(),"empty.log":b"", "blank.log":b"\n\r\n","control.log":"SIGSEGV\x1cGL_OUT_OF_MEMORY\x1dANR in qa.app\x1eSIGSEGV".encode(),
 "key.log":b"-----BEGIN SYNTHETIC\nPRIVATE KEY-----\nSIGSEGV\n","binary.log":b"SIGSEGV\0x","badutf8.log":b"SIGSEGV\xff","many.log":b"\n"*100001,"large.log":b"x"*(2*1024*1024+1)}
if __name__=="__main__":
 d=Path(sys.argv[1]);d.mkdir(parents=True,exist_ok=True)
 for name,b in cases().items():(d/name).write_bytes(b);print(name,len(b),hashlib.sha256(b).hexdigest())
