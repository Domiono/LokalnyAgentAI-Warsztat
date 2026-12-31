"""Public synthetic code/text project; short-line heavy files and exact hits."""
import hashlib
def fixture():
 files={}
 for i in range(60):
  # About 1.6MiB total prefilter workload, fits Android 2MiB and 100 files.
  files[f"src/f{i:02}.txt"]=("line\n"*5000).encode()
 files["src/hit.txt"]=b"begin\r\nBOB_NEEDLE found\nthird\r\n"
 files["src/redacted.txt"]=b"token=BOB_NEEDLE\n"
 files["src/key.txt"]=b"-----BEGIN PRIVATE KEY-----\nBOB_NEEDLE\n"
 files["src/unicode.txt"]="Straße\r\nTEKST BOB_NEEDLE\nΟΣ\r\nstraße\n".encode()
 files["src/invalid.txt"]=b"BOB_NEEDLE\xff"
 files["src/BOB_NEEDLE-name.txt"]=b"another name\n"
 return files
