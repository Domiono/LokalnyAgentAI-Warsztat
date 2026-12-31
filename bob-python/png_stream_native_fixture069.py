"""Write exact synthetic native test source/expected evidence."""
import hashlib,random,sys
from pathlib import Path
from material_jobs import png_bytes
from png_stream_fixture069 import cases
root=Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
good,bad=cases();rows=[]
for name,(raw,expected) in good.items():
 (root/name).write_bytes(raw);w,h,ch,pix,box,count=expected
 rows.append(name+"\t"+" ".join(map(str,(w,h,ch,hashlib.sha256(pix).hexdigest(),*box,*count))))
for name,raw in bad.items():(root/name).write_bytes(raw);rows.append(name+"\tINVALID")
(root/"expected.tsv").write_text("\n".join(rows)+"\n",encoding="utf-8")
(root/"large.png").write_bytes(png_bytes(1024,1024,random.Random(69).randbytes(1024*1024*3),3))
