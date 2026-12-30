"""Small synthetic asset-byte fixture: exact duplicates vs same-size different."""
from material_jobs import png_bytes
A=png_bytes(1,1,bytes([200,100,50]),3)
B=png_bytes(1,1,bytes([201,100,50]),3);assert len(A)==len(B) and A!=B
FILES={"textures/a.png":A,"textures/b.png":A,"textures/c.png":B,"textures/only.png":png_bytes(2,1,bytes([200,100,50,201,100,50]),3),"models/x.obj":b"v 0 0 0\n","models/y.obj":b"v 0 0 0\n","secret/ignored.png":A,"notes.txt":A}
EXCESS=len(A)+len(FILES["models/x.obj"])
