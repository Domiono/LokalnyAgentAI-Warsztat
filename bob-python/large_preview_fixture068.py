"""Deterministic bounded large PNG with real high-detail synthetic rows."""
import random,io,zipfile
from material_jobs import png_bytes
def png(seed=42):
 rng=random.Random(seed);stride=2048*3
 # Distinct rows, each repeats four times: detail without exceeding 6MiB cap.
 raw=b"".join(rng.randbytes(stride)*4 for _ in range(512))
 result=png_bytes(2048,2048,raw,3)
 assert 1024*1024<len(result)<=6*1024*1024
 return result
def archive(seed):
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as z:z.writestr("synthetic.txt",str(seed).encode())
 return out.getvalue()
